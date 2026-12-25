"""Retrospective test for direct repetition of distinctive context words."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re

from next_pages import ARMS, TARGETS
from next_score import verify
from score import word_edits


def words(s):
    return set(re.findall(r"[a-zäöü]{3,}", s.lower().replace("ß", "ss")))


def introduced(first, reading, other, shown, control):
    """Count once per distinct spelling and row. Do not assign causal credit."""
    new = words(reading) - words(first)
    distinctive = new & (words(shown) - words(control))
    unique = distinctive - words(other)
    return dict(new=len(new), in_shown=len(new & words(shown)), in_control=len(new & words(control)),
                specific=len(distinctive), specific_to_one_output=len(unique))


def report(root, raw, answers):
    results = {}
    for arm, other in (ARMS, ARMS[::-1]):
        total, worse = Counter(), Counter()
        for p in TARGETS:
            def block(a):
                return (root / a / f"passes/text/continuations/p{p:03d}.txt").read_text(encoding="utf-8")
            shown, control = block(arm), block(other)
            for row in raw[p]:
                ref = row.get("text") or ""
                if not ref.strip() or row.get("approx"):
                    continue
                key, first = (p, row["line"]), row.get("lm_text") or ""
                reading, alt = (answers[a].get(key, {}).get("strict", first) for a in (arm, other))
                counts = introduced(first, reading, alt, shown, control)
                delta = word_edits(ref, reading)["total"] - word_edits(ref, alt)["total"]
                counts.update(rows=1, with_new=int(counts["new"] > 0),
                              with_specific=int(counts["specific"] > 0),
                              with_unique=int(counts["specific_to_one_output"] > 0))
                total.update(counts)
                if delta > 0:
                    versus_first = word_edits(ref, reading)["total"] - word_edits(ref, first)["total"]
                    worse.update(unchanged=int(reading == first), also_hurts_first=int(versus_first > 0),
                                 helps_first=int(versus_first < 0), net_vs_first=versus_first)
                    worse.update(counts)
                    worse.update(excess=delta, excess_on_unique_rows=delta * counts["with_unique"])
        results[arm] = dict(all_rows=total, worse_than_other=worse)
    return results


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    rows, answers, _ = verify(args.out, args.data)
    print(json.dumps(report(args.out, rows, answers), indent=2))
