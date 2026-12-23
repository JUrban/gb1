"""Reading and writing line alignments (annotations/align/pNNN.txt).

One line of the file per segmented manuscript line:

    <line-id>[!] <spec> [# comment]

spec is one of
    a-b,c,d-e   transcription token indices (inclusive ranges) of the page's
                block (see scripts/show_page.py), in the order they are written
                on the line
    F           formula(s) only, not (or not fully) in the transcription
    U           shorthand present but NOT transcribed (inside a TBC gap)
    X           not text to be read: page number, archive stamp, rule, cancelled
                scribble without transcription, stray marks
A trailing "!" on the line id marks an approximate alignment (ink and tokens do
not correspond cleanly: interlinear corrections, partly cancelled text, ...).
Such lines are used for alignment bootstrapping but not for clean evaluation.
"""
from __future__ import annotations

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_P = None


def blocks():
    global _P
    if _P is None:
        _P = json.load(open(os.path.join(ROOT, "data/transcript/pages.json")))
    return _P


def block_of(page: int):
    for b in blocks():
        if page in b["pages"]:
            return b
    return None


def parse_spec(spec: str):
    spec = spec.strip()
    if spec in ("F", "U", "X"):
        return spec
    idx = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", part)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if b < a:
                raise ValueError(f"descending range {part}")
            idx += list(range(a, b + 1))
        else:
            idx.append(int(part))
    return idx


def load(page: int, subdir: str = "align"):
    """Alignment of a page from annotations/<subdir>/pNNN.txt (None if absent).
    Automatic alignments carry `score` (CTC log-likelihood ratio per character, <= 0)."""
    path = os.path.join(ROOT, f"annotations/{subdir}/p{page:03d}.txt")
    if not os.path.exists(path):
        return None
    out = {}
    for ln in open(path, encoding="utf-8"):
        body, _, comment = ln.partition("#")
        body = body.strip()
        if not body:
            continue
        lid, spec = body.split(None, 1)
        approx = lid.endswith("!")
        lid = int(lid.rstrip("!"))
        rec = dict(spec=parse_spec(spec), approx=approx)
        m = re.search(r"score/char\s+(-?\d+(?:\.\d+)?)", comment)
        if m:
            rec["score"] = float(m.group(1))
        elif comment.strip():
            rec["comment"] = comment.strip()
        out[lid] = rec
    return out


def token_text(t: dict) -> str:
    if t["k"] == "m":
        return "¤"
    return t["t"]


def line_text(block: dict, idx: list, formula="¤") -> str:
    """Target string of a line: words and punctuation, formulas as a placeholder."""
    parts = []
    for i in idx:
        t = block["tokens"][i]
        if t["k"] in ("gap", "note") or t.get("ed"):
            continue
        parts.append(formula if t["k"] == "m" else t["t"])
    s = " ".join(parts)
    s = re.sub(r"\s+([,.;:!?)“])", r"\1", s)
    s = re.sub(r"([(„])\s+", r"\1", s)
    s = re.sub(r"(¤\s*)+", "¤ ", s).strip()      # consecutive formula spans = one formula region
    return s
