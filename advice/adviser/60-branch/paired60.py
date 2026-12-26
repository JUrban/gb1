"""Which choices changed when a reader could use both types of evidence?"""

import json
from collections import Counter
from pathlib import Path

from cloze60 import cloze
from sheet60 import PAIR


def read(stem):
    records = json.loads(Path(__file__).with_name(stem + ".json").read_text())
    assert set(records) == {*PAIR, "other"}
    assert sorted(i for ids in records.values() for i in ids) == list(range(1, 68))
    return {i: k for k, ids in records.items() for i in ids}


def point(choice, word):
    return int(choice == word) - int(choice not in ("other", word))


def report():
    previous = read("context")
    after = read("combined")
    ink = read("components")
    changes = Counter()
    margins = Counter()
    joint = Counter()
    for i, (j, w, _) in enumerate(cloze(), 1):
        a = previous[i]
        b = after[i]
        if a != b:
            changes[f"{a} to {b} / {w}"] += 1
            margins[point(b, w) - point(a, w)] += 1
        if ink[j] == a and a in PAIR:
            joint["correct" if w == a else "wrong"] += 1
    return {
        "changes": changes,
        "change_in_correct_minus_wrong": margins,
        "same_explicit_choice_in_text_and_ink": joint,
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, ensure_ascii=False, indent=2))
