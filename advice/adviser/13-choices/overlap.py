"""Reconstruct the vocabulary groups from the public indices. Counts only."""

import csv
import json
import re
from collections import Counter

from compare import ROOT, load, refs, score


def overlap():
    # src/htr/data.py, split A1. Check against private gallery/index.json if available.
    dev = {30, 53, 89, 118}
    test = set(load(ROOT / "config/folds.json")["test_pages_excluded"])
    disputed = {
        (d["page"], d["line"], d["k"])
        for d in load(ROOT / "config/label_doubts.json")["words"]
    }
    train = Counter()
    gallery = Counter()
    incl_dev = Counter()
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            p = int(r["page"])
            if p in test:
                continue
            w = re.sub("[^a-zäöü]", "", r["written"].lower())
            if not w:
                continue
            eligible = (
                r["alignment"] == "hand"
                and (p, int(r["line"]), int(r["word"])) not in disputed
            )
            if eligible:
                incl_dev[w] += 1
            if p not in dev:
                train[w] += 1
                if eligible:
                    gallery[w] += 1
    key = [w for b in refs.pages() if b["page"] <= 4 for w in score.words(b["text"])]

    def describe(g):
        return {
            "types": len(g),
            "crops": sum(min(4, n) for n in g.values()),
            "absent": sum(w not in g for w in key),
        }

    assert len(key) == 1108 and gallery.keys() <= train.keys()
    freq = Counter(
        "unseen" if train[w] == 0 else "rare" if train[w] < 10 else "frequent"
        for w in key
    )
    assert (freq["unseen"], freq["rare"], freq["frequent"]) == (264, 335, 509)
    assert describe(gallery) == {"types": 1166, "crops": 2269, "absent": 281}
    unseen = Counter(w for w in key if w not in train and w not in gallery)
    single = sum(v == 1 for v in unseen.values())
    # If the notebook's 178 tokens / 142 types describe E successes on these words.
    return {
        "no_test_or_dev": describe(gallery),
        "no_test_only": describe(incl_dev),
        "training_frequency": freq,
        "absent_both_tokens": unseen.total(),
        "absent_both_types": len(unseen),
        "once_in_reference": single,
        "if_E_hits_178_of_142_types_min_once_correct": max(
            single - (unseen.total() - 178), 142 - (len(unseen) - single)
        ),
        "training_only_tokens": sum(w in train and w not in gallery for w in key),
        "training_only_types": len({w for w in key if w in train and w not in gallery}),
    }


if __name__ == "__main__":
    print(json.dumps(overlap(), indent=2))
