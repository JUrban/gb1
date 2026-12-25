"""Find repeated argument patterns in the public manuscript, allowing consistent renaming."""

import argparse
import csv
import json
import re
from collections import defaultdict
from itertools import combinations
from pathlib import Path

# Only simple relation atoms. Retrieval ignores logical connectives; it cannot judge equivalence.
ATOM = re.compile(
    r"(?<![A-Za-z])([A-Z][a-z]{0,3}|[<>])\s*\(\s*([a-z0-9](?:\s*,\s*[a-z0-9]){0,2})\s*\)"
)


def atoms(t):
    t = re.sub(r"\\overline\{([A-Z])\}", r"\1", t)
    t = t.replace(r"\,", "").replace(r"\fr", "")
    return [
        (pred, "".join(c for c in args if c.isalnum()))
        for pred, args in ATOM.findall(t)
        if pred not in ("<", ">") or "," in args
    ]


def read(root, p):
    # Prefer the alignment note where it supplies atoms. Discard explicitly compared reference formulas.
    lines = defaultdict(list)
    for line in (root / "edition/pages" / f"p{p:03}.md").read_text().splitlines():
        m = re.match(r"^- \*\*l(\d+)!?\*\* (.+)", line)
        if m:
            i, t = m.groups()
            lines[int(i)] = atoms(" ".join(re.findall(r"\$([^$]*)\$", t)))
    f = root / "annotations/align" / f"p{p:03}.txt"
    if f.exists():
        for l in f.read_text().splitlines():
            m = re.match(r"^(\d+)!?\s+[^#]+#(.+)", l)
            if not m:
                continue
            i, t = m.groups()
            t = re.split(
                r"(?i)\b(?:which is not|transcription(?: has|:)|the tex source)\b", t
            )[0]
            vals = atoms(t)
            if vals:
                lines[int(i)] = vals
    return [(i, pred, args) for i in sorted(lines) for pred, args in lines[i]]


def shape(window):
    pred = {}
    vs = {}
    return tuple(
        (
            pred.setdefault(name, len(pred)),
            tuple(vs.setdefault(a, len(vs)) for a in args),
        )
        for _, name, args in window
    )


def index(root):
    skip = set(
        json.loads((root / "config/folds.json").read_text())["test_pages_excluded"]
    )
    ix = defaultdict(dict)
    for p in range(1, 126):
        if p in skip:
            continue
        row = read(root, p)
        for start in range(len(row)):
            for n in range(3, min(12, len(row) - start) + 1):
                w = row[start : start + n]
                if w[-1][0] - w[0][0] > 4:
                    break
                if not any(len(a) > 1 for _, _, a in w):
                    continue
                key = (p, w[0][0], w[-1][0])
                ix[shape(w)][key] = " ".join(
                    f"{r}({','.join(args)})" for _, r, args in w
                )
    return ix


def main(root, out):
    ix = index(root)
    rows = []
    for shape_id, hits in ix.items():
        freq = len({p for p, _, _ in hits})
        if freq < 2:
            continue
        for a, b in combinations(sorted(hits), 2):
            if a[0] == b[0]:
                continue
            rows.append((len(shape_id), freq, a, b, hits[a], hits[b]))
    used = set()
    with (out / "parallels.tsv").open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            ["atoms", "pages_with_pattern", "where1", "where2", "left", "right"]
        )
        for n, freq, a, b, x, y in sorted(
            rows, key=lambda r: (-r[0], r[1], r[2], r[3])
        ):
            if (a[0], b[0]) in used:
                continue
            used.add((a[0], b[0]))

            def place(z):
                return f"{z[0]}.{z[1]:02d}-{z[2]:02d}"

            writer.writerow([n, freq, place(a), place(b), x, y])
    print("Page pairs with a repeated argument pattern", len(used))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    main(args.repo, args.out)
