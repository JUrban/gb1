"""Measure reachable corrections with nearest and distant prior notes. Evaluation only."""

import json
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "13-choices"))
from choices import distance
from compare import ROOT, folds_data, load, score


def sheet(rows):
    words = set()
    right = Counter()
    wrong = defaultdict(Counter)
    for first, ref in rows:
        words.update(ref)
        for tag, i, j, k, l in SequenceMatcher(
            None, first, ref, autojunk=False
        ).get_opcodes():
            if tag == "equal":
                right.update(first[i:j])
            elif tag == "replace" and j - i == l - k:
                for x, y in zip(first[i:j], ref[k:l], strict=True):
                    wrong[x][y] += 1
    ranked = sorted(
        (
            (sum(c.values()), x)
            for x, c in wrong.items()
            if len(x) >= 2
            and sum(c.values()) >= 2
            and 3 * sum(c.values()) >= right[x] + sum(c.values())
        ),
        reverse=True,
    )
    threshold = {x: dict(wrong[x].most_common(6)) for n, x in ranked[:60]}
    return threshold, dict(wrong), words


def best(hyp, ref, options):
    """Minimum word edit cost, allowing the same options independently at each occurrence."""
    col = list(range(len(ref) + 1))
    for pos, x in enumerate(hyp, 1):
        choices = options if isinstance(options, set) else options.get(x, ())
        now = [pos]
        for j, y in enumerate(ref, 1):
            now.append(
                min(
                    col[j] + 1,
                    now[-1] + 1,
                    col[j - 1] + int(x != y and y not in choices),
                )
            )
        col = now
    return col[-1]


def tally(hyp, ref, bank):
    s, p, _v = bank
    base = distance(hyp, ref)
    gains = [base - best(hyp, ref, b) for b in bank]
    assert 0 <= gains[0] <= gains[1] <= gains[2] <= base
    out = Counter(
        rows=1,
        tokens=len(ref),
        errors=base,
        sec1=gains[0],
        pairs=gains[1],
        vocab=gains[2],
    )
    for name, b in (("sec1", s), ("pairs", p)):
        out[name + "_slots"] = sum(x in b for x in hyp)
        out[name + "_options"] = sum(len(b.get(x, ())) for x in hyp)
        if out[name + "_slots"]:
            new = [max(b[x], key=b[x].get) if x in b else x for x in hyp]
            net = base - distance(new, ref)
            out[name + "_blind_saved"] = net
    return out


def banks(rows, key, blocks):
    page = key[0]
    chunk = blocks[page]
    other = [k for k in rows if k[0] != page]
    nearby = [k for k in other if blocks[k[0]] == chunk]
    far = [k for k in other if blocks[k[0]] != chunk]
    same = [k for k in rows if k != key and k[0] == page]
    return {
        "other_pages": other,
        "near_pages": nearby,
        "far_pages": far,
        "other_rows_same_page": same,
        "local_rows": sorted(same + nearby),
    }


def run():
    blocks = {
        page: i
        for i, chunk in enumerate(load(ROOT / "config/folds.json")["chunks"])
        for page in chunk
    }
    result = {}
    for f, records in folds_data():
        rows = {
            tuple(t["key"]): [
                score.words(t[field]) for field in ("first", "ref", "strict")
            ]
            for t, _, _ in records
        }
        assert len(rows) == len(records)
        cache = {}
        stats = defaultdict(Counter)
        for k, (h, r, after) in sorted(rows.items()):
            for name, ids in banks(rows, k, blocks).items():
                assert k not in ids
                ids = tuple(ids)
                if ids not in cache:
                    cache[ids] = sheet((rows[i][0], rows[i][1]) for i in ids)
                for stage, hyp in [("first", h), ("strict", after)]:
                    a = stats[stage + "/" + name]
                    a.update(tally(hyp, r, cache[ids]))
                    a["source_rows_sum"] += len(ids)
                    a["source_types_sum"] += len(cache[ids][2])
        result[f] = dict(stats)
    sums = {k: Counter() for k in result[0]}
    for f, stats in result.items():
        for k, c in stats.items():
            sums[k].update(c)
            assert c["rows"] > 0
    for k, c in sums.items():
        assert (c["tokens"], c["rows"], c["errors"]) == (
            2852,
            540,
            720 if k.startswith("first") else 425,
        )
    return {"total": sums, "folds": result}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
