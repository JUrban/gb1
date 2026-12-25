"""Sensitivity to long omissions, real count deficits and artificial deletions."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from skips import KIT, check, words

sys.path.insert(0, str(KIT.parent / "13-choices"))
from compare import folds_data


def study(geom):
    rows = []
    for _, fold in folds_data():
        for t, l, _ in fold:
            p, i = t["key"]
            rows.append(
                (
                    p,
                    i,
                    t["first"],
                    l["strict"],
                    geom[str(p)][i][1],
                    len(words(t["ref"])),
                )
            )
    out = {"n": len(rows)}
    # Count-level test. Location inside the row has no effect, remove a suffix.
    for limit in [2, 3, 4, 5]:
        results = {}
        for drop in [0, 4, 8]:
            c = Counter(n=0, net=0, ink=0, either=0)
            for _, _, raw, s, groups, _ in rows:
                if drop:
                    target = words(s)
                    if len(target) < drop or "¤" in s or "„ „" in s:
                        continue
                    s = " ".join(target[:-drop])
                c["n"] += 1
                net = check(raw, s, None, limit)
                ink = check("", s, groups, limit)
                c["net"] += int(bool(net))
                c["ink"] += int(bool(ink))
                c["either"] += int(bool(net or ink))
                assert bool(check(raw, s, groups, limit)) == bool(net or ink)
            results[f"drop{drop}"] = dict(c)
        out[f"threshold{limit}"] = results
    out["observed_count_deficit"] = [
        {
            "key": [p, i],
            "ref": n,
            "net": len(words(raw)),
            "final": len(words(s)),
            "flag": bool(check(raw, s, g)),
        }
        for p, i, raw, s, g, n in rows
        if n - len(words(s)) >= 4
    ]
    out["alerts"] = [
        {"key": [p, i], "ref": n, **c}
        for p, i, raw, s, g, n in rows
        if (c := check(raw, s, g))
    ]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("geometry", type=Path)
    opt = ap.parse_args()
    print(json.dumps(study(json.loads(opt.geometry.read_text())), indent=2))
