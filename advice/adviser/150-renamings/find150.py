"""Find repeat questions using only German words and anonymous formula slots."""

import json
import re
import sys
import warnings
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import scholar_loop as worker

RESERVED = {25, 45, 64, 85, 91, 113}
KNOWN = {63, 66, 118, 122, 123}
SLOT = "□"
TEXT = re.compile(r"\\(?:text\w*|rm|it|operatorname|mbox|hbox|mathrm)\b")
TOKEN = re.compile(r"\\[A-Za-z]+|\\.|[a-z]")
NARROW = re.compile(r"umbenenn|umbenan|umzubenenn")
BROAD = re.compile(r"einsetz|einzusetz|ersetz|ersätz|substitu|vertausch")
DECL = re.compile(r"(?<![A-Z])\((E?)□\)")
PREVIOUS = re.compile(r"(?<![A-Z])\(E?(?:□|[A-Z])\)$")
PREDICATE = re.compile(r"\(?((?:\\fr)?[A-Z]|\\mathfrak\{[A-Z]\})\(□\)")


def pages():
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    photos = {r["page"]: r["photo"] for r in manifest}
    if set(worker.TEST2930) != RESERVED:
        raise ValueError("check the split")
    banned = {photos[p] for p in RESERVED}
    allowed = {p: photos[p] for p in range(1, 126) if photos[p] not in banned}
    if len(allowed) != 113:
        raise ValueError("changed photos")
    return allowed


def rows(photos):
    allowed = pages()
    if not set(photos) <= set(allowed):
        raise ValueError("page out of scope")
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ResourceWarning)
        for page in sorted(photos):
            for row, layer, line, _ in worker.edition_rows(page)[0]:
                if layer not in ("T", "M"):
                    continue
                if line.count("$") % 2 or (page, row) in out:
                    raise ValueError("ambiguous row")
                out[page, row] = layer, line
    return out


def mask(raw):
    """Assign fresh slots to occurrences. Repeated names give no clue."""
    letters = []

    def repl(hit):
        token = hit[0]
        if token in (r"\seq", r"\to", r"\rightarrow"):
            return "→"
        if token.startswith("\\"):
            return token
        letters.append(token)
        return SLOT

    if SLOT in raw:
        raise ValueError("unexpected pre-existing mask")
    shape = re.sub(r"\s+", "", TOKEN.sub(repl, raw))
    return shape, "".join(letters)


def roles(shape):
    for m in DECL.finditer(shape):
        if PREVIOUS.search(shape[: m.start()]):
            continue
        app = PREDICATE.match(shape, m.end())
        if app:
            yield (m[1], app[1]), shape.count(SLOT, 0, m.start())


def cue(text):
    text = text.casefold()
    if NARROW.search(text):
        return "name"
    if BROAD.search(text):
        return "other"
    return "none"


@dataclass(frozen=True, order=True)
class Address:
    page: int
    row: int
    number: int

    def __str__(self):
        return f"{self.page}.{self.row:02}/{self.number}"


@dataclass(frozen=True)
class Formula:
    address: Address
    layer: str
    position: int
    shape: str
    pairs: tuple


def prepare(lines):
    """Positions are offsets in a page's non-math text. Ordinals include skipped spans."""
    words = {}
    text = {}
    formulas = []
    key = {}
    for (page, row), (layer, line) in sorted(lines.items()):
        parts = line.split("$")
        words[page, row] = " ".join(parts[::2])
        text[page] = text.get(page, "") + " " + parts[0]
        for number, raw in enumerate(parts[1::2], 1):
            if (
                not TEXT.search(raw)
                and not any(c in raw for c in "?⟨⟩")
                and not parts[2 * number].startswith("<sup>?</sup>")
            ):
                shape, names = mask(raw)
                if len(names) >= 2:
                    address = Address(page, row, number)
                    formulas.append(
                        Formula(
                            address, layer, len(text[page]), shape, tuple(roles(shape))
                        )
                    )
                    key[address] = names
            text[page] += " " + parts[2 * number]
    return formulas, text, words, key


@dataclass(frozen=True)
class Candidate:
    before: Formula
    after: Formula
    layer: str
    signal: str


def find(formulas, text, layers, mode):
    """Keep exactly one predecessor for each later occurrence, before seeing the key."""
    last = {}
    for b in formulas:
        if mode == "whole":
            signature = b.shape
        elif mode == "prefix":
            if not b.pairs:
                continue
            signature = b.pairs[0][0]
        else:
            raise ValueError(mode)
        page = b.address.page
        a = last.get((page, signature))
        last[page, signature] = b
        if a is None or b.address.row - a.address.row > 3:
            continue
        tags = {
            layers[page, j]
            for j in range(a.address.row, b.address.row + 1)
            if (page, j) in layers
        }
        label = next(iter(tags)) if len(tags) == 1 else "mixed"
        yield Candidate(a, b, label, cue(text[page][a.position : b.position]))
