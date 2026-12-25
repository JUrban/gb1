"""Classify a disputed article and check two continuations with locked word locations."""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from borrow46 import EXCLUDE, HERE, ROOT, check_design

ARTICLE = (3, 5, 1)
NOUN = (3, 5, 3)
AND = (4, 9, 1)
PAIRS = (108, 12, 1)
CONT = [(108, 13, 2), (108, 13, 4)]
CONTROL = ["der", "den"]


def address(key):
    return ".".join(map(str, key))


def candidates(cache):
    check_design()
    page_folds = {
        p: d["fold"]
        for d in json.loads((ROOT / "config/folds.json").read_text())["folds"]
        for p in d["pages"]
    }
    doubts = {
        (r["page"], r["line"], r["k"])
        for r in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    labels = {}
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = tuple(map(int, [r["page"], r["line"], r["word"]]))
            if (
                key[0] in EXCLUDE
                or key[0] not in page_folds
                or r["alignment"] != "hand"
                or key in doubts
            ):
                continue
            if r["written"] in [
                *CONTROL,
                "für",
                "und",
                "paare",
                "mathematik",
            ] or key in (PAIRS, NOUN):
                labels[key] = r["written"]
    with np.load(cache) as a:
        vectors = {
            tuple(k): x
            for k, x in zip(a["keys"].tolist(), a["x"], strict=True)
            if tuple(k) in labels
        }
    if not all(k in vectors for k in [ARTICLE, NOUN, AND, PAIRS, *CONT]):
        raise ValueError("missing query")
    for k, v in vectors.items():
        n = np.linalg.norm(v)
        if not np.isfinite(n) or n == 0:
            raise ValueError("bad vector")
        vectors[k] = v / n
    return labels, vectors, page_folds


def strongest(scores, n=3):
    result = []
    used = set()
    for s, k in sorted(scores, key=lambda pair: (-pair[0], pair[1])):
        if k[0] not in used:
            result.append((s, k))
            used.add(k[0])
            if len(result) == n:
                break
    if len(result) != n:
        raise ValueError("short control")
    return result


def run(cache):
    labels, vec, fold = candidates(cache)

    def similarities(query, name, other_fold=True):
        return [
            (float(vec[query] @ x), k)
            for k, x in vec.items()
            if labels[k] == name
            and k != ARTICLE
            and k[0] != query[0]
            and (not other_fold or fold[k[0]] != fold[query[0]])
        ]

    def top(q, n):
        selected = strongest(similarities(q, n))
        return {
            "mean": round(sum(s for s, k in selected) / 3, 6),
            "locators": [[address(k), round(s, 6)] for s, k in selected],
        }

    def comparison(q):
        scores = {n: top(q, n) for n in CONTROL}
        return scores["den"]["mean"] - scores["der"]["mean"]

    # Descriptive comparisons chosen after observing the article result.
    query_margin = comparison(ARTICLE)
    cross = {}
    for name in CONTROL:
        keys = [k for k in vec if labels[k] == name and k != ARTICLE]
        excess = [comparison(k) for k in keys]
        margins = [d * (1 if name == "den" else -1) for d in excess]
        cross[name] = {
            "queries": len(keys),
            "at_least_query_den_margin": sum(d >= query_margin for d in excess),
            "largest_den_margin": round(max(excess), 6),
            "largest_key": address(keys[excess.index(max(excess))]),
            "correct": sum(d > 0 for d in margins),
            "tied": sum(d == 0 for d in margins),
            "missing": sum(v == name and k not in vec for k, v in labels.items()),
        }
    rivals = sorted(similarities(PAIRS, "für", False), reverse=True)
    pairs = [float(vec[PAIRS] @ vec[k]) for k in CONT]
    return {
        "article": {n: top(ARTICLE, n) for n in CONTROL},
        "den_margin": round(query_margin, 6),
        "controls": cross,
        "noun_comparisons": [
            [address(k), round(s, 6)]
            for s, k in sorted(similarities(NOUN, "mathematik", False), reverse=True)
        ],
        "conjunction": top(AND, "und"),
        "pair": {
            "rivals": len(rivals),
            "best_rivals": [[address(k), round(s, 6)] for s, k in rivals[:2]],
            "witnesses": [
                {
                    "key": address(k),
                    "cosine": round(d, 6),
                    "rivals_at_least": sum(s >= d for s, u in rivals),
                }
                for k, d in zip(CONT, pairs, strict=True)
            ],
        },
    }


def photographs(dest, report):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("choose a private folder")
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    sys.path.insert(0, str(HERE.parent / "14-reread"))
    from geometry import from_original

    manifest = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
        if r["page"] not in EXCLUDE
    }
    pins = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    comparisons = [
        key
        for section in [*report["article"].values(), report["conjunction"]]
        for key, s in section["locators"]
    ]
    comparisons.extend(k for k, s in report["pair"]["best_rivals"])
    comparisons.extend(k for k, s in report["noun_comparisons"])
    comparisons.append(report["controls"]["der"]["largest_key"])
    want = {*comparisons, *(address(k) for k in [ARTICLE, NOUN, AND, PAIRS, *CONT])}
    boxes = {}
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            tag = ".".join(r[k] for k in ["page", "line", "word"])
            if tag in want:
                boxes[tag] = tuple(map(int, r["bbox"].split(",")))
    if set(boxes) != want:
        raise ValueError("missing comparison")
    for p in sorted({int(k.split(".")[0]) for k in boxes}):
        im = Image.fromarray(from_original(manifest[p]))
        for tag, (x, y, u, v) in boxes.items():
            if int(tag.split(".")[0]) == p:
                im.crop((max(0, x - 20), y, min(im.width, u + 20), v)).save(
                    dest / (tag + ".png")
                )
        for page, line, stop in [(3, 5, 5), (4, 9, 10), (108, 12, 13)]:
            if p == page:
                rows = pins[f"{p:03d}"]["rows"]
                im.crop(
                    (
                        0,
                        max(0, rows[line][1] - 25),
                        im.width,
                        min(im.height, rows[stop][3] + 25),
                    )
                ).save(dest / f"page{p}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("--private", type=Path)
    args = parser.parse_args()
    report = run(args.cache)
    if args.private:
        photographs(args.private, report)
    print(json.dumps(report, indent=2))
