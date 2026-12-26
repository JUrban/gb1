"""Does consulting the upstream decoder arbitrate disagreements? Counts only."""

import json
from collections import Counter, defaultdict

from panel68 import contests, load, sites, strata, vote

SIDES = {"a", "b"}


def compare(key, final, first):
    """Separate both wrong, only one correct, absent and unresolved."""
    out = Counter(n=1)
    for name, v in [("key", key), ("ink", final), ("optical", first)]:
        out[name + "_" + v] += 1
    if first in SIDES and final in SIDES:
        prefix = "agree" if first == final else "oppose"
        out[prefix] += 1
        if key in SIDES:
            if prefix == "agree":
                out["agree_right" if first == key else "agree_wrong"] += 1
            else:
                out["optical_wins" if first == key else "ink_wins"] += 1
        elif key == "other":
            out[prefix + "_third"] += 1
        else:
            out[prefix + "_unresolved"] += 1
    if key in SIDES or key == "other":
        out["ref_located"] += 1
        for name, v in [("ink", final), ("optical", first)]:
            if v in SIDES:
                out[name + "_located"] += 1
                out[name + "_right"] += int(v == key)
    return out


def summarize(rows, refs):
    tally = defaultdict(Counter)
    by_page = defaultdict(Counter)
    panel = contests(rows)
    for r, s in panel:
        key = vote(s, refs[r.address])
        count = compare(key, vote(s, r.final), vote(s, r.first))
        by_page[r.page].update(count)
        for group in strata(r, s):
            tally[group].update(count)
    margins = [d["ink_wins"] - d["optical_wins"] for d in by_page.values()]
    total = sum(margins)
    return {
        "groups": tally,
        "concentration": {
            "pages": len(by_page),
            "ink_ahead": sum(n > 0 for n in margins),
            "optical_ahead": sum(n < 0 for n in margins),
            "tied": margins.count(0),
            "leave_one_page_margin": [total - max(margins), total - min(margins)],
        },
    }


def reverse(rows, refs):
    """A is the final word, B is the reference when different. No pairwise reranking."""
    out = defaultdict(lambda: defaultdict(Counter))
    for r in rows:
        for s in sites(r.final, refs[r.address], agreements=True):
            first = vote(s, r.first)
            text = vote(s, r.text)
            status = "same" if s.pair[0] == s.pair[1] else "different"
            measures = Counter(n=1)
            measures["optical_" + first] += 1
            if first == "a":
                measures["echo_" + text] += 1
            for g in strata(r, s):
                out[g][status].update(measures)
            if text in SIDES or text == "other":
                out["unchanged_since_text" if text == "a" else "changed_since_text"][
                    status
                ].update(measures)
    return out


def analyze():
    rows, refs = load()
    return {"text_disputes": summarize(rows, refs), "final_vs_key": reverse(rows, refs)}


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
