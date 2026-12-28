"""Rebuild the 1927 H90 geometry using only photographs and archived ruler coordinates."""

import csv
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict

import cv2

from spans102 import HERE, READERS, ROOT, benchmark, compare, ends, lm, prev

sys.path.insert(0, str(HERE.parent / "100-copy"))
import audit100 as copycheck  # noqa: E402

sys.path[:0] = [str(ROOT / "scripts/ms1927"), str(ROOT / "scripts"), str(ROOT / "src")]
import edge_audit as edge  # noqa: E402
import marks  # noqa: E402
import pages  # noqa: E402
from ink import darkness, ink_mask  # noqa: E402

H90, H91 = (ROOT / f"annotations/ms1927/unread_marks_h{k}" for k in (90, 91))
FORMULA = "formula taken out"
EMPTY = "mark where nothing stands"


def verify(folder):
    for file, digest in json.loads((folder / "PROVENANCE.json").read_text())[
        "files"
    ].items():
        if hashlib.sha256((folder / file).read_bytes()).hexdigest() != digest:
            raise ValueError("archive changed")


def wide(photo_side):
    """The old S image is the principal sheet even where extract now finds a second leaf."""
    name, side = photo_side.rsplit("_", 1)
    if not re.fullmatch("IMG_[0-9]+", name) or side not in {"L", "R", "S"}:
        raise ValueError("bad photo name")
    photo = ROOT / "photos/PB-Vorl1927" / f"{name}.jpeg"
    with tempfile.TemporaryDirectory() as temp:
        recs = pages.extract(photo, temp, single=(side == "S"))
        (rec,) = [r for r in recs if r.side == side]
        desc = dict(
            name=photo_side,
            quad=rec.quad,
            image=rec.out,
            side=side,
            crop=(rec.x0, rec.x1),
        )
        ext, _, pw = edge.extended(pages.load_rgb(photo), desc, marks.M)
        edge.with_old(ext, desc, pw, marks.M)
        return ext


def packet_rows():
    with (H90 / "places.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    names = {r["name"] for r in rows}
    if len(names) != len(rows) or len(rows) != 42:
        raise ValueError("expected all H90 sites")
    readers = [lm.read_answers(H90 / label / "answers.tsv", names) for label in READERS]
    if any(set(r) != names for r in readers):
        raise ValueError("reader packet incomplete")
    boxes = {}
    for part in (H90 / "rows.md").read_text().split("## ")[1:]:
        name = part.splitlines()[0]
        m = re.search(r"enlarged part shows x (\d+) to (\d+), y (\d+) to (\d+)", part)
        if not m or name in boxes:
            raise ValueError("bad ruler record")
        boxes[name] = tuple(map(int, m.groups()))
    if set(boxes) != names:
        raise ValueError("ruler coverage")
    for row in rows:
        key = row["name"]
        yield row, boxes[key], tuple(lm.place_of(r[key][2]) for r in readers)


def measure():
    by_photo = defaultdict(list)
    for row, box, spots in packet_rows():
        by_photo[row["photo side"]].append((row, box, spots))
    totals = defaultdict(Counter)
    actual = {}
    totals["rulers"]["photographic_pages"] = len(by_photo)
    for photo, entries in sorted(by_photo.items()):
        rgb = wide(photo)
        ink = ink_mask(darkness(rgb))
        _, labels, stats, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
        mask = labels, stats
        for row, (x, u, y, v), (a, b) in entries:
            if not (0 <= x < u <= ink.shape[1] and 0 <= y < v <= ink.shape[0]):
                raise ValueError("wrong geometry")
            k = {"asked": "real", EMPTY: "empty", FORMULA: "formula"}[row["kind"]]
            for box in (a, b):
                if box is None:
                    continue
                totals["rulers"][k + "_reports"] += 1
                totals["rulers"][k + "_inside"] += int(
                    x <= (box[0] + box[2]) / 2 <= u and y <= box[1] <= v
                )
            hits = compare(a, b, mask)
            totals[k].update(hits)
            if k == "real":
                actual[row["name"]] = hits
            if k == "formula" and a and b and all(z[0] != z[2] for z in (a, b)):
                for i, label in enumerate(("first", "last")):
                    totals["truncate_sonnet_" + label].update(
                        compare(a, ends(b)[i], mask)
                    )
                    totals["truncate_opus_" + label].update(
                        compare(ends(a)[i], b, mask)
                    )
    return totals, actual


def group(actual):
    verify(H91)
    prior = {
        m["name"]: m for m in json.loads((H90 / "outcome.json").read_text())["marks"]
    }
    current = {
        m["name"]: m for m in json.loads((H91 / "outcome.json").read_text())["marks"]
    }
    if set(actual) != set(prior) or set(actual) != set(current) or len(actual) != 28:
        raise ValueError("mark join failed")
    totals = defaultdict(Counter)
    prompts = copycheck.v.ink_prompts((H90 / "rows.md").read_text())
    for name, hits in actual.items():
        p, r = prior[name], current[name]
        same = None if hits["missing"] else bool(hits["current"])
        if (
            same != p["same_place"]
            or same != r["same_place"]
            or r["blind"] != p["decision"]
        ):
            raise ValueError("failed to reproduce H90 location test")
        totals["H90/" + p["decision"]].update(hits)
        totals["H91/" + r["decision"]].update(hits)
        if (
            r["decision"] == "the mark stays"
            and r["argument"]["opus"]["answer"] == "nothing"
        ):
            totals["open_nothing"].update(hits)
            roles = sorted(
                v if v in {"nothing", "cannot read"} else "typed"
                for v in (x["answer"].strip().lower() for x in p["answers"].values())
            )
            totals["open_nothing/" + "+".join(roles)].update(hits)
            if roles == ["typed", "typed"]:
                # Exploratory. A named sign may already be accounted for in a nearby formula.
                x, y = [copycheck.signs(p["answers"][key]["answer"]) for key in READERS]
                if not x or not y:
                    raise ValueError("expected two typed answers")
                visible = tuple(map(copycheck.signs, prompts[name]))
                totals["open_both_typed_signs"].update(
                    n=1,
                    identical=int(x == y),
                    unequal_nested=int(x != y and (lm.within(x, y) or lm.within(y, x))),
                    either_whole=int(x in visible or y in visible),
                    either_within=int(
                        any(copycheck.contained(z, visible) for z in (x, y))
                    ),
                    either_single=int(min(len(x), len(y)) == 1),
                )
    return totals


def h84():
    """Additional check of the exploratory rule on the earlier 1929/30 packet."""
    folder = ROOT / "annotations/gaps2930/unread_marks_h84"
    rows = json.loads((folder / "places.json").read_text())["places"]
    names = {r["name"] for r in rows}
    readers = [lm.read_answers(folder / k / "answers.tsv", names) for k in READERS]
    if len(names) != 18 or any(set(r) != names for r in readers):
        raise ValueError("incomplete H84")
    totals = defaultdict(Counter)
    for row in rows:
        name = row["name"]
        page = int(re.fullmatch(r"p(\d+)_l\d+", name)[1])
        if page not in prev.PAGES:
            raise ValueError("not a development page")
        a, b = [lm.place_of(r[name][2]) for r in readers]
        k = (
            "real"
            if row["kind"] == "asked"
            else "empty"
            if row["key"] == "nothing"
            else "formula"
        )
        if any(z is not None and z[1] != z[3] for z in (a, b)):
            totals[k].update(n=1, nonhorizontal=1)
            continue
        votes = compare(a, b, prev.ink(page))
        totals[k].update(votes)
        if k == "formula":
            exact = all(lm.norm(r[name][0]) == lm.norm(row["key"]) for r in readers)
            totals["formula_both_correct" if exact else "formula_other"].update(votes)
    return totals


def audit():
    cv2.setNumThreads(1)
    verify(H90)
    hand = benchmark()
    h90, actual = measure()
    return dict(hand=hand, photos=h90, by_decision=group(actual), earlier=h84())


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
