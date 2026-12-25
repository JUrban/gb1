"""Rebuild just the H6 capital sequence from six public German pages."""

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "44-local-qwen" / "h2"))
import marked_packet as packet
import texparse
from formulas import fnorm

LENGTHS = {17: 140, 23: 157, 30: 184, 41: 110, 63: 120, 65: 180}
STYLES = ("plain", "fraktur", "script")
GUIDES = [11, 18, 40, 54, 67, 90]


@dataclass(frozen=True)
class Letter:
    page: int
    row: int
    slot: int
    half: int
    base: str
    style: str

    @property
    def expr(self):
        return self.page, self.row, self.slot


def capitals(symbols):
    for symbol in symbols:
        if re.fullmatch("[A-Z]", symbol):
            yield symbol, "plain"
        elif re.fullmatch("(FR|SC)[A-Z]", symbol):
            yield symbol[-1], "fraktur" if symbol[:2] == "FR" else "script"


def guide():
    note = (ROOT / "config/notation/notation.md").read_text()
    items = re.findall(r"^\* \*\*N([0-9]+)\*\*: (.+)$", note, flags=re.MULTILINE)
    if [int(i) for i, _ in items] != list(range(1, 11)):
        raise ValueError("guide rows changed")
    data = []
    for i, text in items:
        formulas = re.findall(r"\$([^$]+)\$", text)
        if not formulas or len(formulas) * 2 != text.count("$"):
            raise ValueError("guide parsing failed")
        for slot, formula in enumerate(formulas, 1):
            data.extend(
                Letter(0, int(i), slot, 0, b, s) for b, s in capitals(fnorm(formula))
            )
    return data


def manifest():
    m = json.loads((ROOT / "config/h6/manifest.json").read_text())
    ids = sorted(m["formulas_per_row"])
    if (
        m["targets"] != list(LENGTHS)
        or sorted(packet.TARGETS) != list(LENGTHS)
        or m["guide_pool"] != GUIDES
        or set(GUIDES) & set(LENGTHS)
        or len(ids) != 46
        or sum(m["formulas_per_row"].values()) != 76
        or {str(h + 1): ids[h::2] for h in [0, 1]} != m["halves"]
    ):
        raise ValueError("H6 design changed")
    return m


def public(m):
    # All target capitals in the Markdown use either plain letters or a
    # one-letter fr macro. No cross-notebook source or target key is needed.
    macros = {"fr" + b: r"\mathfrak{" + b + "}" for b in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
    macros["seq"] = r"\rightarrow"
    result = {}
    for page, n in LENGTHS.items():
        md = (ROOT / f"transcription/de/p{page:03d}.md").read_text()
        md = re.sub(r"\{Ed\.: ([^}]+)\}", r"\\edl \1\\edr", md.replace("⟨…⟩", "TBC"))
        tokens = texparse.tokenize_block(md)
        if len(tokens) != n:
            raise ValueError(f"page {page} changed")
        for row, rec in sorted(packet.alignfmt.load(page).items()):
            ids = rec["spec"]
            if rec["approx"] or not isinstance(ids, list):
                continue
            if not all(0 <= j < n for j in ids):
                raise ValueError("token out of range")
            chosen = [tokens[j] for j in ids]
            for t in chosen:
                if t["k"] == "m":
                    cmds = set(re.findall(r"\\([A-Za-z]+)", t["t"]))
                    if cmds.difference(
                        macros,
                        {"vert", "overline", "underline", "sim", "dots", "lor", "frac"},
                    ):
                        raise ValueError("unknown formula command")
            _, exprs = packet.mask(chosen, macros)
            if exprs:
                result[page, row] = exprs
    counts = {f"p{p:03d}.{r:02d}": len(xs) for (p, r), xs in result.items()}
    if counts != m["formulas_per_row"]:
        raise ValueError("rows or formula counts differ")
    return result


def list_letters(m, answers):
    half = {rid: int(h) for h, ids in m["halves"].items() for rid in ids}
    out = []
    for (p, row), formulas in sorted(answers.items()):
        h = half[f"p{p:03d}.{row:02d}"]
        for slot, formula in enumerate(formulas, 1):
            out.extend(
                Letter(p, row, slot, h, b, s) for b, s in capitals(fnorm(formula))
            )
    return out


def load(data=None):
    m = manifest()
    public_rows = public(m)
    letters = list_letters(m, public_rows)
    if data is not None:
        _, raw = packet.projection(data)
        if list_letters(m, raw) != letters:
            raise ValueError("private capital sequences differ")
    return letters, guide()
