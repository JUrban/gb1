"""Support for the disputed passage using only the H92 and H93 reader displays."""

import json
import sys
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "111-arbiter"))
import predict111 as p  # noqa: E402
import transfer111 as h  # noqa: E402
from formulas import fit  # noqa: E402


def cuts(a, b):
    """All optimal half-open intervals of the longer sequence. Equal lengths stay intact."""
    if len(a) == len(b):
        return [(0, len(a))]
    x, y = sorted((a, b), key=len)
    d = fit(x, y)
    result = []
    for i in range(len(y) - len(x) + d + 1):
        prev = list(range(len(x) + 1))
        if prev[-1] == d:
            result.append((i, i))
        for j in range(i, min(i + len(x) + d, len(y))):
            row = [j - i + 1]
            for k, t in enumerate(x):
                row.append(min(prev[k + 1] + 1, row[-1] + 1, prev[k] + (t != y[j])))
            if row[-1] == d:
                result.append((i, j + 1))
            prev = row
    if not result:
        raise ValueError("no optimum")
    return result


def trim(pair, cut):
    a, b = pair
    i, j = cut
    return (a[i:j], b) if len(a) >= len(b) else (a, b[i:j])


@lru_cache(maxsize=4096)
def passages(seq):
    """Index one displayed formula, retaining the first position of each run."""
    out = {}
    for i in range(len(seq) - 2):
        for j in range(i + 3, len(seq) + 1):
            out.setdefault(seq[i:j], i)
    return out


def index(context):
    result = {}
    for k, seq in enumerate(context):
        for run, pos in passages(seq).items():
            result.setdefault(run, (k, pos))
    return result


def distinctive(pair):
    left, right = map(passages, pair)

    def ordered(x, y):
        return sorted(x.keys() - y.keys(), key=lambda r: (-len(r), x[r]))

    return ordered(left, right), ordered(right, left)


def support(runs, lookup):
    """All equally long best runs and one source occurrence per run."""
    found = []
    for r in runs:
        if found and len(r) < len(found[0][0]):
            break
        if r in lookup:
            found.append((r, *lookup[r]))
    return found


def choice(x, y):
    return "A" if x > y else "B" if y > x else "-"


def one_cut(runs, lookup):
    def best(side):
        return next((len(r) for r in side if r in lookup), 0)

    return tuple(map(best, runs))


def decide(options, lookup):
    scores = [one_cut(option, lookup) for option in options]
    votes = {choice(x, y) for x, y in scores}
    return (votes.pop() if len(votes) == 1 else "mixed"), scores


def vote(options, lookup):
    result, _ = decide(options, lookup)
    return "-" if result == "mixed" else result


def inspect(page, number):
    """Local use only. Evidence by cut and side, using zero-based display positions."""
    pair = page.pairs[number]
    lookup = index(page.context)
    for cut in cuts(*pair):
        x, y = distinctive(trim(pair, cut))
        yield cut, support(x, lookup), support(y, lookup)


def predict(pages):
    full = {page.page: index(page.context) for page in pages}
    rows = []
    for page in pages:
        remote = [full[q.page] for q in pages if abs(page.page - q.page) > 2]
        for number, at in page.gaps.items():
            pair = page.pairs[number]
            intervals = cuts(*pair)
            options = [distinctive(trim(pair, cut)) for cut in intervals]
            result, scores = decide(options, full[page.page])
            rows.append(
                dict(
                    number=number,
                    page=page.page,
                    cuts=len(options),
                    mixed=result == "mixed",
                    both=result if result != "mixed" else "-",
                    earlier=vote(options, index(page.context[:at])),
                    later=vote(options, index(page.context[at:])),
                    distant=[vote(options, other) for other in remote],
                    uncut=vote([distinctive(pair)], full[page.page]),
                    any_support=any(x or y for x, y in scores),
                    both_supported=any(x and y for x, y in scores),
                    strength=min(max(x, y) for x, y in scores),
                )
            )
    return rows


def pages92(n):
    return p.parse((p.H92 / f"opus_{n}/pages.md").read_text())


def pages93():
    data = (h.H93 / "pages.md").read_bytes()
    if sha256(data).hexdigest() != h.PAGE_HASH:
        raise ValueError("H93 display changed")
    return h.adapt(data.decode())


def predictions():
    data = {
        "H92": [r for n in [1, 2] for r in predict(pages92(n))],
        "H93": predict(pages93()),
    }
    for name, n in [("H92", 167), ("H93", 60)]:
        data[name].sort(key=lambda r: r["number"])
        if [r["number"] for r in data[name]] != list(range(1, n + 1)):
            raise ValueError("different question inventory")
    return data


if __name__ == "__main__":
    print(json.dumps(predictions(), separators=(",", ":"), sort_keys=True))
