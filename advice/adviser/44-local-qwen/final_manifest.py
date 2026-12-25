"""Audit only published page indices. Do not open the edition text or manuscripts."""
from collections import Counter
import json
import sys
from manifest_check import FOLDER, ROOT, git, records

sys.path.insert(0, str(ROOT / "scripts/ms1927"))
from indicators import confidence_words, line

STAGES = ("fee23b9", "3d86dcb", "e02dce7", "b01f506", "ae485aa", "ff9f04e")


def audit():
    initial, final = records(STAGES[0]), records(STAGES[-1])
    assert len(initial) == len(final) == 92
    done = set()
    growth = []
    for revision in STAGES:
        rows = records(revision)
        assert list(rows) == list(initial)
        now = {p for p, r in rows.items() if "collated" in r}
        assert done <= now
        for p, row in rows.items():
            assert {k: v for k, v in row.items() if k not in ("collated", "words")} == {
                k: v for k, v in initial[p].items() if k != "words"}
            assert initial[p]["words"] == confidence_words(row)
            assert line("page", row) == line("page", initial[p])
        done = now
        growth.append(dict(revision=revision, collated=len(now),
                           revised_later=sum(rows[p] != final[p] for p in now)))
    assert done == set(initial)
    files = set(git("ls-tree", "--name-only", f"{STAGES[-1]}:{FOLDER}").decode().splitlines())
    assert {r["file"] for r in final.values()} == {f for f in files if f.startswith("p") and f.endswith(".md")}
    numbers = [x["number"] for x in final.values() if x["number"] is not None]
    assert len(numbers) == len(set(numbers))
    totals = {}
    for run in ("N20", "N79", "all"):
        data = [x for x in final.values() if run == "all" or x["run"] == run]
        counts = Counter()
        for row in data:
            counters = row["collated"]
            assert all(type(v) is int and v >= 0 for v in counters.values())
            assert counters["formulas"] <= counters["applied"]
            assert 0 <= row["sum_p"] <= confidence_words(row)
            counts.update(counters)
            counts.update(pages=1, confidence_words=confidence_words(row), rendered=row["words"],
                          changed=int(row["words"] != confidence_words(row)),
                          invalid_if_mixed=int(row["sum_p"] > row["words"]))
        totals[run] = counts
    return dict(stages=growth, unique_numbers=len(numbers), totals=totals)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
