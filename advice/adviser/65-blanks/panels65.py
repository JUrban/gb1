"""Development-only evaluation. Read frozen machine passages. Emit counts only."""

import argparse
import json
import os
import re
import sys
from collections import Counter
from itertools import pairwise
from pathlib import Path

from ceiling65 import minimum, probe

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(ROOT / "src"),
    str(ROOT / "scripts"),
    str(HERE.parent / "62-neighbours"),
    str(HERE.parent / "57-probes"),
    str(HERE.parent / "56-reread"),
]
from probe_paths import audit
from scholar_loop import CORE
from score1927 import pieces, words

WIDTHS = ((1, 1), (0, 1), (1, 2), (0, 2))


def positions(hyp, seen=0):
    phase = {}
    for j, word in enumerate(hyp):
        if len(CORE(word)) >= 3:
            seen += 1
            phase[j] = seen % 4
    return phase, seen


def measure(ref, hyp, phase, excerpt):
    opts = {"excerpt": excerpt, "cuts": 2 if excerpt else 0, "gap": 15}
    cost, required, repairable = probe(ref, hyp, **opts)
    if excerpt:
        assert pieces(ref, hyp, 2, 15)[0] == cost
    else:
        import editdistance

        assert editdistance.eval(ref, hyp) == cost
    assert minimum(ref, hyp, set(), **opts) == cost
    out = Counter(
        scored=1,
        ref=len(ref),
        hyp=len(hyp),
        errors=cost,
        probe_negative=len(hyp) - required.bit_count(),
        can_improve=repairable.bit_count(),
    )
    for offset in ["all", 0, 1, 2, 3]:
        sites = {j for j, which in phase.items() if which == offset or offset == "all"}
        mask = sum(1 << j for j in sites)
        good = (required & mask).bit_count()
        bad = len(sites) - good
        repair = (repairable & mask).bit_count()
        gains = {}
        for lo, hi in WIDTHS:
            gains[f"gain_{lo}{hi}"] = (
                cost - minimum(ref, hyp, sites, lo, hi, **opts) if sites else 0
            )
        assert 0 <= gains["gain_11"] <= min(gains["gain_01"], gains["gain_12"])
        assert max(gains["gain_01"], gains["gain_12"]) <= gains["gain_02"] <= cost
        nums = dict(
            required=good,
            negative=bad,
            repairable=repair,
            unrepairable=bad - repair,
            **gains,
        )
        out.update({f"{offset}/{k}": v for k, v in nums.items()})
    return out


def summary(counts):
    totals = {k: v for k, v in counts.items() if "/" not in k}
    for offset in ["all", "0", "1", "2", "3"]:
        d = {
            k.split("/")[1]: v for k, v in counts.items() if k.startswith(offset + "/")
        }
        totals[offset] = d
    for key in ("required", "negative", "repairable", "unrepairable"):
        assert totals["all"][key] == sum(totals[str(i)][key] for i in range(4))
    return totals


def public_1927():
    """Mask on normalized machine words only. Page 5 continues block 4."""
    pages = {}
    for p in range(1, 10):
        file = ROOT / f"edition/ms1927/earlier_pages/p{p:03d}.md"
        line = file.read_text().strip().splitlines()[-1]
        line = re.sub(r"~~.*?~~|\$[^$]*\$", " ¤ ", line)
        assert "$" not in line and "~~" not in line
        h = words(line)
        assert h
        pages[p] = h, positions(h)[0]
    return pages


def key_1927(*, worker=False):
    """The proxy stops at marker 10. The H37 evaluator includes block 10."""
    if os.environ.get("GB_NO_1927"):
        raise RuntimeError("Use a separate evaluation process to score 1927.")
    from lmtext import toks_to_text
    from ref1927 import MARK
    from texparse import tokenize_block

    boundary = 12 if worker else 10
    with (ROOT / "PB-MathLog27-30.tex").open() as stream:
        for line in stream:
            if line.strip().startswith(r"\section*{Mathematische Logik 1927?}"):
                break
        lines = []
        for line in stream:
            lines.append(line)
            if any(int(m[1]) >= boundary for m in MARK.finditer("".join(lines[-4:]))):
                break
    body = "".join(lines)
    starts = [
        (1, 0, 0),
        *((int(m[1]), m.start(), m.end()) for m in MARK.finditer(body)),
    ]
    assert [p for p, _, _ in starts] == [1, 2, 3, 4, 6, 7, 8, 9, 10] + (
        [12] if worker else []
    )
    blocks = {}
    for (p, _, start), (n, stop, _) in pairwise(starts):
        keep = [
            toks_to_text([t for t in tokenize_block(para) if not t.get("cancelled")])
            for para in re.split(r"\\[nN]par\b", body[start:stop])
        ]
        blocks[p] = (n, words("\n".join(keep)))
    return blocks


def notebook():
    pages = public_1927()
    keys = key_1927()
    out = {}
    for label, excerpt in [("excerpt", True), ("global", False)]:
        total = Counter()
        detail = {}
        for p, (n, ref) in keys.items():
            hyp = []
            phase = {}
            for page in range(p, n):
                text, offsets = pages[page]
                phase.update({len(hyp) + j: v for j, v in offsets.items()})
                hyp.extend(text)
            counts = measure(ref, hyp, phase, excerpt)
            if excerpt:
                cost, roles = audit(ref, hyp)
                assert cost == counts["errors"]
                _, req, rep = probe(ref, hyp, True, 2)
                for j in phase:
                    assert bool(req & (1 << j)) == (roles[j] == {"match"})
                    if not (req | rep) & (1 << j):
                        counts["excluded_roles_" + "_".join(sorted(roles[j]))] += 1
            total.update(counts)
            detail[str(p)] = summary(counts)["all"] | {"errors": counts["errors"]}
        out[label] = {"summary": summary(total), "by_block": detail}
    return out


def archived():
    from recovered import words as lexical
    from source62 import load

    blocks = Counter()
    by_fold = {f: Counter() for f in range(3)}
    seen = Counter()
    for row in sorted(load(), key=lambda r: (r.page, r.line)):
        assert row.page not in {25, 45, 64, 85, 91, 113}
        hyp = lexical(row.final)
        phase, seen[row.page] = positions(hyp, seen[row.page])
        counts = measure(lexical(row.ref), hyp, phase, False)
        blocks.update(counts)
        by_fold[row.fold].update(counts)
    assert (blocks["scored"], blocks["hyp"], blocks["probe_negative"]) == (
        540,
        2795,
        246,
    )
    return {
        "summary": summary(blocks),
        "by_fold": {f: summary(x) for f, x in by_fold.items()},
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("panel", choices=["1927", "2930"])
    run = notebook if ap.parse_args().panel == "1927" else archived
    print(json.dumps(run(), sort_keys=True, indent=2))
