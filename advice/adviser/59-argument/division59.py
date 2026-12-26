"""Does the worker's plain alignment count reversed halves as word division?"""

import json
import sys

from score59 import PAGES, ROOT, key, machine

sys.path.insert(0, str(ROOT / "scripts/ms1927"))
from difference_kinds import kinds, pairs


def ordered(r, h):
    path = pairs(r, h)
    used = set()
    for i, (a, b) in enumerate(path):
        if a is None or b is None or r[a] == h[b]:
            continue
        for j in (i - 1, i + 1):
            if j in used or j < 0 or j >= len(path):
                continue
            x, y = path[j]
            if x is not None and y is not None:
                continue
            s = path[min(i, j) : max(i, j) + 1]
            if "".join(r[u] for u, _ in s if u is not None) == "".join(
                h[v] for _, v in s if v is not None
            ):
                used.add(j)
                break
    return len(used)


def comparison(r, h):
    return [kinds(r, h)[0]["division"], ordered(r, h)]


def report():
    refs = key()
    return {
        "rendered": {p: comparison(refs[p], machine(p)) for p in PAGES},
        "constructed": {
            s: comparison(["der", "hausbau", "hier"], ["der", *s.split(), "hier"])
            for s in ("haus bau", "bau haus")
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
