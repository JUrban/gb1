"""Counts only. Compare projected words on pre-matched components."""
from collections import Counter
import re
import unicodedata

from paired_content import EDITORIAL, METADATA, WORD, project
from paired_regions import require

OPEN = {"[": "]", "⟦": "⟧", "⟨": "⟩"}
CLOSE = set(OPEN.values())
BOUNDARY = "\x00"


def unmarked(text):
    """Return None on uncertain syntax. Leave a boundary at each editorial deletion."""
    text = unicodedata.normalize("NFC", text)
    if BOUNDARY in text or project(text, True).flags & {"math", "markup"}:
        return None
    stack, out = [], []
    math = False
    backslashes = 0
    for ch in text:
        if ch == "$" and backslashes % 2 == 0:
            math = not math
            if not stack:
                out.append(" ")
        elif not math:
            if ch in OPEN:
                stack.append(OPEN[ch])
                if len(stack) == 1:
                    out.append(BOUNDARY)
            elif ch in CLOSE:
                if not stack or stack.pop() != ch:
                    return None
            elif not stack:
                out.append(ch)
        backslashes = backslashes+1 if ch == "\\" else 0
    if math or stack:
        return None
    clean = " " + re.sub(r"…|\.{3,}", BOUNDARY, "".join(out)) + " "
    return tuple(m[0].casefold() for m in WORD.finditer(clean)
                 if clean[m.start()-1] != BOUNDARY and clean[m.end()] != BOUNDARY)


def retain(records):
    words, stats = [], Counter()
    for r in records:
        stats["regions"] += 1
        if r.role in METADATA | EDITORIAL:
            stats["excluded_role"] += 1
            continue
        subset = unmarked(r.text)
        if subset is None:
            stats["excluded_syntax"] += 1
            continue
        stats["with_words" if subset else "without_words"] += 1
        words.extend(subset)
    return tuple(words), stats


def prefix(a, b):
    rows = [[0]*(len(b)+1)]
    for x in a:
        row, up = [0], rows[-1]
        for j,y in enumerate(b):
            row.append(up[j]+1 if x==y else max(row[j],up[j+1]))
        rows.append(row)
    return rows


def common(a, b):
    """LCS length and pairs that occur in every maximum alignment.

    An exact pair (i,j) can occur iff the best prefix and suffix
    lengths on either side plus one reach the optimum. If it does,
    its rank in the match is fixed by that prefix length. Each rank
    has exactly one pair in every alignment. A sole candidate at
    that rank is therefore mandatory, and no other pair can be.
    """
    f = prefix(a,b)
    n = f[-1][-1]
    if not n:
        return 0, frozenset()
    g = prefix(a[::-1],b[::-1])
    ranks = [[] for _ in range(n)]
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            if x == y and f[i][j]+1+g[len(a)-i-1][len(b)-j-1] == n:
                ranks[f[i][j]].append((i,j))
    require(all(ranks), "Missing match rank")
    return n, frozenset(v[0] for v in ranks if len(v)==1)


def compare(words, first, strict):
    c = Counter(components=1, astra=len(words), empty=int(not words))
    fixed = {}
    for k,local in (("first",first),("strict",strict)):
        n,pairs = common(words,local)
        fixed[k] = {i for i,_ in pairs}
        c[k+"_words"] = len(local)
        c[k+"_matched"] = n
        c[k+"_mandatory"] = len(pairs)
        c[k+"_longer"] = int(len(local)>len(words))
        c[k+"_shorter"] = int(len(local)<len(words))
    c.update(gain=len(fixed["strict"]-fixed["first"]),
             loss=len(fixed["first"]-fixed["strict"]),
             shared=len(fixed["strict"] & fixed["first"]))
    delta = c["strict_matched"]-c["first_matched"]
    c["more" if delta>0 else "less" if delta<0 else "tied"] += 1
    return c
