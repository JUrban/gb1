"""Fix lists from recognizer order and surface forms only. Never read an answer or reference."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import lcm
from pathlib import Path

from forward2 import PAGES, choice, decode, design, prepared, require, save_new, sources
from correct import squeeze

ARMS = ("top", "cover", "spread")


def distinct(first, texts):
    result, known = [first], {squeeze(first)}
    for t in texts:
        key = squeeze(t)
        if key not in known:
            result.append(t.strip())
            known.add(key)
    return result


def pairs(words):
    counts = Counter()
    keys = set()
    for w in words:
        counts[w] += 1
        keys.add((w, counts[w]))
    return keys


def select(lines):
    """Use integer weights scaled by the LCM of the ranks. Return zero-based indices."""
    n = len(lines)
    require(n > 0, "Missing first")
    top = list(range(min(n, 9)))
    if n <= 9:
        return {k: list(top) for k in ARMS}
    spread = list(range(5))+[4 + (j*(n-5))//4 for j in range(1, 5)]
    scale = lcm(*range(1, n+1))
    seen = [pairs(row) for row in lines]
    weights = Counter()
    for rank, row in enumerate(seen, 1):
        for pair in row:
            weights[pair] += scale//rank
    selected = list(range(5))
    covered = set().union(*seen[:5])
    for _ in range(4):
        options = [i for i in range(5, n) if i not in selected]
        winner = max(options, key=lambda i: sum(weights[w] for w in seen[i]-covered))
        selected.append(winner)
        covered.update(seen[winner])
    return dict(top=top, cover=sorted(selected), spread=spread)


def repaired(first, candidates):
    return [choice.restore_spacing(first, s).split() for s in candidates]


def build(packet, data):
    hashes = decode((packet/"sources.json").read_bytes())
    require(set(hashes) == {str(p) for p in PAGES}, "Different roster")
    result = []
    for p, rows, h in sources(data):
        require(h == hashes[str(p)] and prepared(p, rows).encode() ==
                (packet/f"pages/p{p:03d}.txt").read_bytes(), "Different page projection")
        first, options, _ = design(packet, p)
        lookup = {r["line"]: r for r in rows}
        for label, base in first.items():
            i = int(label)
            candidates = distinct(base, (o["text"] for o in lookup[i].get("nbest") or []))
            require(candidates[:9] == list(options[label].values()), "Initial list mismatch")
            result.append(dict(page=p, line=i, indices=select(repaired(base, candidates))))
    require(len(result) == 334 and sum(len(r["indices"]["top"]) for r in result) == 3006, "Wrong targets")
    return dict(sources=hashes, rows=result)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "data", "out"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    save_new(a.out, build(a.packet, a.data))
    print("Selected", sha256(a.out.read_bytes()).hexdigest())
