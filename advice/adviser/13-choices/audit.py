"""Counts only. Run after the worker's first read, separately from any reader."""

import json
import sys
from collections import Counter

from compare import ROOT, load, refs, score


def reference_audit():
    mapping = load(ROOT / "annotations/ms1927/mapping.json")
    first = {p for p in mapping["pages"].values() if p is not None}
    repaired = first | set(mapping["recovered"].values())
    blocks = refs.pages()
    assert len(first) == 98 and repaired == set(range(1, 109))
    summary = {
        k: Counter()
        for k in ["all", "eligible", "found", "eye", "passes_to_10", "complete_to_10"]
    }
    for i, b in enumerate(blocks):
        p, text = b["page"], b["text"]
        end = blocks[i + 1]["page"] if i + 1 < len(blocks) else p + 2
        lines = [w for t in text.splitlines() for w in score.words(t)]
        assert lines == score.words(text) and len(lines) == b["letters"]
        old = score.words(text.replace("\n", ""))
        stats = {
            "blocks": 1,
            "before": len(old),
            "after": len(lines),
            "perfect_errors_before": score.infix(old, lines)[0],
            "perfect_errors_after": score.infix(score.words(text), lines)[0],
        }
        summary["all"].update(stats)
        assert (len(old) >= 30) == (len(lines) >= 30)
        if len(lines) < 30:
            continue
        summary["eligible"].update(stats)
        if p not in first:
            continue
        summary["found"].update(stats)
        if p <= 4:
            summary["eye"].update(stats)
        if p <= 10:
            summary["passes_to_10"].update(stats)
        if end <= 11:
            summary["complete_to_10"].update(stats)
    return summary


def reported():
    # Percentages from 00f7fee, notebook at 03:40. Identify unambiguous integer counts.
    sizes = {b["page"]: len(score.words(b["text"])) for b in refs.pages()}

    def recover(rates):
        res = []
        for i, v in enumerate(rates, 1):
            (k,) = [e for e in range(sizes[i] + 1) if round(100 * e / sizes[i], 1) == v]
            res.append(k)
        return res

    p = recover([26.0, 33.3, 44.0, 41.8])
    e = recover([17.3, 21.7, 33.1, 28.1])
    n = sum(sizes[i] for i in range(1, 5))
    assert (sum(p), sum(e), n) == (415, 286, 1108)
    gaps = 38
    return {
        "p": p,
        "e": e,
        "difference": [x - y for x, y in zip(p, e)],
        "max_one_per_gap": gaps,
        "minimum_errors_after_gap_only": sum(e) - gaps,
        "more_reductions_for_20_percent": sum(e) - gaps - n // 5,
    }


def gallery():
    sys.path.insert(0, str(ROOT / "advice/adviser/09-gallery"))
    from gallery_bounds import split_data

    _, corpus, indexed, banks = split_data(ROOT)
    unseen = {w: n for w, n in corpus.items() if w not in banks["G8"]}
    n = sum(unseen.values())
    assert n == 118
    # Matched subsets from the 03:27 notebook table. No identities inferred.
    g8_right, list_right = 88, 12

    def bound(m):
        return {
            "n": m,
            "min_g8_correct": max(0, m - (n - g8_right)),
            "max_list_correct": min(m, list_right),
            "min_net": m - (n - g8_right) - min(m, list_right),
        }

    return {
        "unseen": bound(n),
        "once_scored": bound(sum(v == 1 for v in unseen.values())),
        "once_indexed": bound(sum(indexed[w] == 1 for w in unseen)),
    }


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "reference": reference_audit(),
                "first_comparison": reported(),
                "word_list_comparison": gallery(),
            },
            indent=2,
        )
    )
