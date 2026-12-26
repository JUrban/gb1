#!/usr/bin/env python
"""What the differences between a collated reading of the notebook and the draft are made of (development blocks;
counts only unless -v).

    GB_NO_1927=1 python scripts/ms1927/difference_kinds.py RUN DIRS --blocks 1,2,3,4,6,7,8,9,10 [-v]

A plain minimum-edit alignment of the draft's words (without its cancelled words) and the reading's, block by
block.  A place where the two have different words is `division` when the longer word is the shorter one joined
with the unpaired word next to it (grössen reihe / grössenreihe): the same ink, divided otherwise, counted as
one place and its unpaired word taken out of the count of unpaired words."""
import argparse, collections, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE]
import collate as C, scholar_pages as SP   # noqa: E402
from correct import pairs                   # noqa: E402


def kinds(r, h, either=False):
    """Counter of the kinds, and the places as (kind, draft's word(s), reading's word(s)).  The unpaired word must
    stand on the side on which it is joined (the word before in front, the word after behind); `either` is the
    count as it was until 26 Dec 2026, which took both orders (the adviser's note 59-argument)."""
    pr = pairs(r, h); K = collections.Counter(); out = []; used = set()
    hit = [n for n, (i, j) in enumerate(pr) if i is not None and j is not None and r[i] == h[j]]
    lo, hi = (hit[0], hit[-1]) if hit else (0, -1)
    for n, (i, j) in enumerate(pr):
        if i is None or j is None or r[i] == h[j]:
            continue
        x, y = r[i], h[j]; kind = None
        for m in (n - 1, n + 1):                                  # the unpaired neighbour that completes the longer word
            if 0 <= m < len(pr) and m not in used:
                a, b = pr[m]; join = (lambda u, v: u + v) if m < n else (lambda u, v: v + u)       # the neighbour before is joined in front
                if either and (a is None and b is not None and (h[b] + y == x or y + h[b] == x) or b is None and a is not None and (r[a] + x == y or x + r[a] == y)) \
                        or a is None and b is not None and join(h[b], y) == x or b is None and a is not None and join(r[a], x) == y:
                    used.add(m); kind = "division"; break
        if kind is None:
            kind = "another form (same first four letters)" if x[:4] == y[:4] else "one word contains the other" if x in y or y in x else "another word"
        K[kind] += 1; out.append((kind, x, y))
    for n, (i, j) in enumerate(pr):
        if n in used:
            continue
        if j is None:
            K["word of the draft without partner"] += 1; out.append(("draft only", r[i], ""))
        elif i is None and lo <= n <= hi:
            K["word only the reading has"] += 1; out.append(("reading only", "", h[j]))
    return K, out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("dirs"); ap.add_argument("--blocks", required=True); ap.add_argument("--map", default=SP.M)
    ap.add_argument("--min", type=int, default=60); ap.add_argument("-v", action="store_true"); ap.add_argument("--either", action="store_true", help="the count as it was: the joined word in either order")
    a = ap.parse_args()
    C.setup(a.run, a.map, key=True); ED = C.all_edits(a.dirs.split(",")); T = collections.Counter()
    for b in [int(x) for x in a.blocks.split(",")]:
        e, N, A, _ = SP.block_state(b, ED, a.min)
        r = C.S.words(C.a.refnc[b]); h = [w for n in C.block_pages(b) for w in C.wordlist(A[n])]
        K, out = kinds(r, h, a.either); T.update(K); T["words of the draft"] += len(r); T["differences by the scorer"] += e
        if a.v:
            print(f"block {b}:", [(k, x, y) for k, x, y in out])
    for k, v in T.most_common():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
