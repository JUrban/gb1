"""If a reader could choose these words perfectly, how much could change?"""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

KITS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KITS / "13-choices"))
from compare import folds_data, oracle, score

PAIR = ("zu", "zunächst")
SIX = (*PAIR, "zb", "zur", "zum", "zwei")


def cost(ref, hyp, family=()):
    return oracle(
        ref,
        [[[s] for s in (family if w in family else (w,))] for w in hyp],
        infix=False,
    )


def changes(ref, hyp):
    old = cost(ref, hyp)
    out = Counter(errors=old)
    for tag, family in (("pair", PAIR), ("six", SIX)):
        gain = old - cost(ref, hyp, family)
        assert gain >= 0
        out[tag + "_saved"] = gain
        out[tag + "_better_rows"] = int(gain > 0)
        out[tag + "_sites"] = sum(w in family for w in hyp)
    for j, w in enumerate(hyp):
        if w not in PAIR:
            continue
        other = PAIR[1 - PAIR.index(w)]
        after = cost(ref, [*hyp[:j], other, *hyp[j + 1 :]])
        assert abs(after - old) <= 1
        out[w + "_" + ("better", "same", "worse")[after - old + 1]] += 1
    return out


def report():
    total = defaultdict(Counter)
    keys = set()
    n = 0
    refs = Counter()
    for _, rows in folds_data():
        for r, last, _ in rows:
            key = tuple(r["key"])
            if key[0] in (32, 33, 58, 59) or key == (22, 20):
                continue
            assert key not in keys
            keys.add(key)
            ref = score.words(r["ref"])
            refs.update(w for w in ref if w in SIX)
            n += len(ref)
            for name, text in (
                ("first", r["first"]),
                ("text", r["strict"]),
                ("image", last["strict"]),
            ):
                total[name].update(changes(ref, score.words(text)))
    assert (len(keys), n) == (532, 2796)
    for d in total.values():
        for w in PAIR:
            for kind in ("better", "same", "worse"):
                d.setdefault(w + "_" + kind, 0)
    return {"rows": len(keys), "words": n, "reference": refs, "phases": total}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, ensure_ascii=False, sort_keys=True))
