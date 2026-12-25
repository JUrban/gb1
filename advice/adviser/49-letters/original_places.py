"""Audit printed H15 substitutions against occurrence numbers in the original reading. Counts only."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
from formulas import fnorm


def expected(first, looks):
    places = defaultdict(list)
    result = fnorm(first)
    for i, x in enumerate(result):
        places[x].append(i)
    used = set()
    for look in looks:
        if look["judged"] not in ("collator", "second", None):
            raise ValueError("Invalid decision")
        u, = fnorm(look["collator"])
        v, = fnorm(look["second"])
        for n in look["places"]:
            if type(n) is not int or not 0 <= n < len(places[u]):
                raise ValueError("Invalid original address")
            index = places[u][n]
            if index in used:
                raise ValueError("Duplicate address")
            used.add(index)
            if look["judged"] == "second":
                result[index] = v
    return result


def audit(tokens):
    counts = Counter()
    for t in tokens:
        th = t.get("third")
        if not th:
            continue
        counts["reviewed"] += 1
        counts["settled"] += int(th["settles"])
        counts["multiple_questions"] += int(len(th["looks"]) > 1)
        try:
            wanted = expected(th.get("was") or t["text"], th["looks"])
        except (ValueError, KeyError, TypeError):
            counts["invalid_address"] += 1
            continue
        if fnorm(t["text"]) != wanted:
            counts["printed_difference"] += 1
            if th["settles"]:
                counts["settled_difference"] += 1
    return counts


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("lists", nargs="+", type=Path)
    totals = Counter()
    for folder in p.parse_args().lists:
        for path in sorted(folder.glob("*.json")):
            totals.update(audit(json.loads(path.read_bytes())["tokens"]))
    if not totals["reviewed"]:
        p.error("No third looks found")
    print(json.dumps(totals, sort_keys=True))
    sys.exit(int(bool(totals["invalid_address"] or totals["printed_difference"])))
