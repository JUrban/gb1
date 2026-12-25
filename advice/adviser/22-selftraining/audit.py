"""Audit X1/X1p AFTER both label files are frozen. No proposals or row lists."""

import argparse
import difflib
import json
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [
    str(ROOT / "src"),
    str(ROOT / "scripts"),
    str(ROOT / "advice/adviser/13-choices"),
]
import score1927 as scorer
from choices import distance
from htr.charset import normalize


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def group(path, pages, aligned):
    result = {}
    for s in path.read_text(encoding="utf-8").splitlines():
        it = json.loads(s)
        k = it["page"], int(it["line"])
        if k in result:
            raise ValueError("duplicate training row")
        if k[0] not in pages:
            raise ValueError("later or unmapped page")
        if aligned and int(it.get("block", 0)) not in (1, 2, 3, 4, 6, 7, 8, 9, 10):
            raise ValueError("unexpected or absent alignment block")
        if not normalize(it["text"]):
            raise ValueError("empty after training normalization")
        result[k] = it
    return result


def compare(a, b):
    if a["w"] != b["w"]:
        raise ValueError("different line widths")
    with Image.open(a["img"]) as x, Image.open(b["img"]) as y:
        if (
            x.size != y.size
            or x.width != a["w"]
            or ImageChops.difference(x.convert("L"), y.convert("L")).getbbox()
        ):
            raise ValueError("different line pixels")


def review(run, gold, chain, sub="readings_corrected"):
    pages = {
        n
        for n, p in load(ROOT / "annotations/ms1927/mapping.json")["pages"].items()
        if p and p <= 11
    }
    names = [p["name"] for p in load(run / "pages.json")][:11]
    if len(pages) != 11 or set(names) != pages:
        raise ValueError("first eleven entries differ from the 1927 map")
    a, b = group(gold, pages, True), group(chain, pages, False)
    rows = {}
    for n in names:
        for row in load(run / sub / (n + ".json"))["lines"]:
            key = n, int(row["line"])
            if key in rows:
                raise ValueError("duplicate corrected row")
            rows[key] = row
    metrics = {name: Counter() for name in ("shared", "aligned_only", "chain_only")}
    for k in sorted(a.keys() | b.keys()):
        g = a.get(k)
        h = b.get(k)
        label = "shared" if h and g else ("aligned_only" if g else "chain_only")
        c = metrics[label]
        c["rows"] += 1
        if g:
            c["aligned_tokens"] += len(g["text"].split())
        if not h:
            continue
        row = rows[k]
        edit = row.get("corrected") or {}
        if normalize(scorer.row_text(row)) != normalize(h["text"]):
            raise ValueError("pseudo-label differs from scorer's reading")
        if (run / "lines" / k[0] / f"l{k[1]:02d}.png").resolve() != Path(
            h["img"]
        ).resolve():
            raise ValueError("unexpected chain image path")
        c["expanded_ditto_rows"] += int(
            "as_written" in edit and edit["as_written"] != edit.get("text")
        )
        c["question_mark_rows"] += int("?" in h["text"])
        c["low_probability_rows"] += int(
            any(w.get("p", 1) < 0.5 for w in edit.get("words", []))
        )
        c["chain_tokens"] += len(h["text"].split())
        if not g:
            continue
        compare(g, h)
        x, y = g["text"].split(), h["text"].split()
        c["builder_disagreement"] += sum(
            max(j - i, l - k0)
            for tag, i, j, k0, l in difflib.SequenceMatcher(
                None, x, y, autojunk=False
            ).get_opcodes()
            if tag != "equal"
        )
        c["token_edits"] += distance(x, y)
        u, v = scorer.words(g["text"]), scorer.words(h["text"])
        c["aligned_words"] += len(u)
        c["word_edits"] += distance(u, v)
        c["equal_words_rows"] += int(u == v)
    return metrics


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for arg in ("run", "aligned", "chain"):
        ap.add_argument(arg, type=Path)
    ap.add_argument("--sub", default="readings_corrected")
    args = ap.parse_args()
    print(json.dumps(review(args.run, args.aligned, args.chain, args.sub), indent=2))
