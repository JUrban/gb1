"""Audit frequency bins via the public transcript and the worker's own token alignment."""

import json
import sys
from collections import Counter
from pathlib import Path

from audit import core, edits, letters, load, name


def frequencies(repo, rows, cfg):
    from alignfmt import line_text
    from alignfmt import load as al
    from correct import pairs
    from htr.charset import fix_typos, normalize
    from texparse import parse

    blocks = {
        p: b for b in parse(str(repo / "PB-MathLog27-30.tex")) for p in b["pages"]
    }
    res = {}
    for k in range(3):
        counts = Counter(
            w.strip(".,:;!?()„“")
            for p in blocks
            if p not in cfg["folds"][k]["pages"] + cfg["test_pages_excluded"]
            for a in (al(p) or {}).values()
            if isinstance(a["spec"], list)
            for w in fix_typos(normalize(line_text(blocks[p], a["spec"]))).split()
        )
        for r in rows:
            if r["fold"] != k:
                continue
            ref = list(map(core, r["ref"].split()))
            for i, w in enumerate(ref):
                if not w:
                    continue
                bucket = (
                    "never" if counts[w] == 0 else "1-9" if counts[w] < 10 else "10+"
                )
                for fold in (str(k), "all"):
                    t = res.setdefault(fold, {}).setdefault(bucket, Counter())
                    t["n"] += 1
                    for col in ["first", "strict", "best"]:
                        words = list(map(core, r[col].split()))
                        j = dict(pairs(ref, words)).get(i)
                        t[col] += int(j is not None and words[j] == w)
                    t["absent"] += int(
                        all(
                            w not in letters(r[col])
                            for col in ["first", "strict", "best"]
                        )
                    )
    return res


def repeat(rows):
    # Oracle flag: the row numbers were read from annotations/align/p009.txt after scoring.
    p = {r["line"]: r for r in rows if r["page"] == 9}
    out = {}
    for target, source in [(6, 5), (7, 5), (11, 10), (12, 10), (13, 10)]:
        r = p[target].copy()
        r["pointer"] = p[source]["best"]
        out[name(r["key"])] = {
            "source": source,
            "original": r["best"],
            "proposal": r["pointer"],
            "before": edits(r, "best"),
            "after": edits(r, "pointer"),
        }
    return out


if __name__ == "__main__":
    repo = Path(sys.argv[1])
    rows, cfg = load(repo)
    print(
        json.dumps(
            {"frequency": frequencies(repo, rows, cfg), "ditto": repeat(rows)},
            ensure_ascii=False,
            indent=2,
        )
    )
