"""Find the textbook passages in two locally supplied, pinned Gutenberg editions."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "75-parallels"))
import books75

DIRECT = {
    "limit": r"\bupper (?:limits?|bound(?:ary|aries|s)?)\b",
    "union": r"\bunion\b",
    "real": r"\breal numbers?\b",
}
CONCEPT = {
    "segment": r"\bsegments?\b",
    "class": r"\bclass of classes\b",
    "predicative": r"\bpredicative\b",
    "reduce": r"\breducibility\b",
}


def find(pages):
    hits = {k: set() for k in DIRECT | CONCEPT}
    size = 0
    for page, txt in pages:
        size += 1
        line = " ".join(txt.lower().split())
        for k, pattern in (DIRECT | CONCEPT).items():
            if re.search(pattern, line):
                hits[k].add(int(page.removeprefix("p.")))
    return {
        "pages": size,
        "counts": {k: len(v) for k, v in hits.items()},
        "direct_all": sorted(set.intersection(*(hits[k] for k in DIRECT))),
        "limit_segment": sorted(hits["limit"] & hits["segment"]),
        "class_segment": sorted(hits["class"] & hits["segment"]),
        "predicative_reduce": sorted(hits["predicative"] & hits["reduce"]),
    }


def report(folder):
    return {
        name: find(books75.sections(name, books75.read(folder, name)))
        for name in ("Principia", "Russell")
    }


if __name__ == "__main__":
    print(json.dumps(report(sys.argv[1]), indent=2, sort_keys=True))
