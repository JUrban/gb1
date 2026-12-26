"""In-memory adapter for the *primary* comparison. No paths or reader calls."""
from dataclasses import dataclass
from hashlib import sha256
import json
import struct

from paired_content import compare, Diplomatic, Local, ROLES
from paired_regions import Region, require


# Interpret a previously unknown disposition only after documenting its meaning.
ROLE_MAP = {
    **{k: k for k in sorted(ROLES)}, "text": "body",
    "archive": "nontext", "background": "nontext", "mark": "nontext",
    "annotation": "other_text", "aside": "other_text", "reference": "other_text",
    "marginal": "margin", "cancel": "cancellation", "cancelled": "cancellation",
    "insertion": "addition",
}


@dataclass(frozen=True)
class Bindings:
    image: str
    geometry: str
    diplomatic: str
    optical: str
    strict: str
    rows: int


def unique(items):
    result = dict(items)
    require(len(items) == len(result), "duplicate JSON key")
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def box(value, width, height):
    require(type(value) is list and len(value) == 4 and all(type(i) is int for i in value)
            and 0 <= value[0] < value[2] <= width and 0 <= value[1] < value[3] <= height,
            "invalid or out-of-bounds box")
    return tuple(value)


def page_counts(key, bindings, *, image, geometry, diplomatic, optical, strict):
    """Call after complete inventory and replay, using independently checked receipt hashes."""
    for name, data in (("image", image), ("geometry", geometry), ("diplomatic", diplomatic),
                       ("optical", optical), ("strict", strict)):
        require(sha256(data).hexdigest() == getattr(bindings, name), "changed page input")
    require(image[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" and len(image) >= 24, "bad PNG header")
    w, h = struct.unpack(">II", image[16:24])
    proposals = decode(geometry)
    require(type(proposals) is list and type(bindings.rows) is int and len(proposals) == bindings.rows > 0,
            "different proposal count")
    ids = []
    for item in proposals:
        box(item["bbox"], w, h)
        i = item["line"]
        require(type(i) is int and i >= 0 and (not ids or i > ids[-1]), "proposal order")
        ids.append(i)

    a, o, q = map(decode, (diplomatic, optical, strict))
    require(a["page"] == o["page"] == q["page"] == key, "wrong physical page")
    require(a["stage"] == "diplomatic" and a["model"] == "gpt-6.3-astra"
            and a["pipeline"] == "astra-independent-v1", "wrong diplomatic layer")
    require(a["image_sha256"] == bindings.image and a["geometry_sha256"] == bindings.geometry
            and a["image_size"] == [w, h] and all(type(i) is int for i in a["image_size"]),
            "wrong image or geometry")
    require(q["layer"] == "strict" and q["parent"] == bindings.optical, "wrong local layer")
    require(all(type(x["lines"]) is list for x in (a, o, q)), "expected ordered lines")
    regions, content, local = [], {}, {}
    for number, item in enumerate(a["lines"], 1):
        require(type(item["id"]) is int and number == item["id"] and type(item["rows"]) is list,
                "disordered regions")
        require(item["role"] in ROLE_MAP, "unknown diplomatic role")
        regions.append(Region(number, tuple(item["rows"]), box(item["bbox"], w, h)))
        content[number] = Diplomatic(item["text"], ROLE_MAP[item["role"]], item["confidence"])
    for i, first, final in zip(ids, o["lines"], q["lines"], strict=True):
        require(type(first["line"]) is type(final["line"]) is int and first["line"] == final["line"] == i,
                "local row order")
        local[i] = Local(first["lm_text"], final["text"], final["status"])
    return compare(ids, regions, content, local)
