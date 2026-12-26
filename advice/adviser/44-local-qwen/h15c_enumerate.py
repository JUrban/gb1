"""Small-panel cross-check by visiting every conditional assignment after replay."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
import sys
from unittest.mock import patch

import h15c_eval as study


def enumerate_scores(rows, arm):
    groups = defaultdict(list)
    for i,r in enumerate(rows):
        groups[r["stratum"]].append(i)
    choices = [r["choices"][arm] for r in rows]
    possible = []
    for group in groups.values():
        na = sum(rows[i]["truth"] == "A" for i in group)
        possible.append(list(combinations(group,na)))
    counts = Counter()
    for assignment in product(*possible):
        truth = ["B"]*len(rows)
        for indices in assignment:
            for i in indices:
                truth[i] = "A"
        counts[sum(x == y for x,y in zip(truth,choices,strict=True))] += 1
    return counts


def verify(packet,out,private):
    method = study.permutation
    checked = []
    def alternative(rows, arm):
        stats = method(rows,arm)
        counts = enumerate_scores(rows,arm)
        if counts != stats["distribution"]:
            raise ValueError("Histogram mismatch")
        checked.append((len(rows),arm,sum(counts.values())))
        return stats
    with patch.object(study,"permutation",alternative):
        result = study.evaluate(packet,out,private)
    if json.loads(json.dumps(result)) != json.loads((out/"counts.json").read_bytes()):
        raise ValueError("Score file changed")
    if len(checked) != 6:
        raise ValueError("Expected three two-condition panels")
    print("Verified",checked)


if __name__ == "__main__":
    verify(*map(Path,sys.argv[1:]))
