"""Audit H113 against the two published versions of the third-typing table."""

import json
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
GAP = ROOT / "annotations/gaps2930"
ANS = GAP / "answers"
sys.path.insert(0, str(ROOT / "scripts/ms1927"))
import formula_check as fc
import gaps2930 as gaps

OLD = "a393754dcaca05719766b8d7cc99287b30821f30"
NOW = "f99f1a4918582d2645168df08533ebce853aa4ff"


def snapshot(rev, path):
    source = f"{rev}:{path.relative_to(ROOT)}"
    return json.loads(subprocess.check_output(["git", "show", source], cwd=ROOT))


@dataclass(frozen=True)
class Case:
    page: int
    row: int
    text: str
    cert: int
    hit: bool

    @property
    def address(self):
        return self.page, self.row


def table(rev):
    data = snapshot(rev, ANS / "third/third_readings.json")
    all_cases, low = [], []
    for name, rows in data["pages"].items():
        p = int(name[1:])
        if p in gaps.TEST:
            continue
        for k, entries in rows.items():
            for x in entries:
                a, b, c = x["text"], x["second"], x["third"]
                hit = x["same_as"] == "collator"
                if hit != bool(c and fc.symbols(a) == fc.symbols(c)):
                    raise ValueError((p, k, "third match changed"))
                case = Case(p, int(k), a, x["cert"], hit)
                all_cases.append(case)
                if case.cert < 80 and b:
                    if fc.same_formula(a, b) != (fc.symbols(a) == fc.symbols(b)):
                        raise ValueError((p, k, "agreement definition matters"))
                    if fc.same_formula(a, b):
                        low.append(case)
    return all_cases, low


def marked(text, formula):
    """For identical copies infer status only if all have the same mark state."""
    count = text.count(formula)
    wrapped = text.count(f"[{formula}?]")
    if not count or wrapped not in (0, count):
        raise ValueError("absent or mixed copies")
    return bool(wrapped)


def classify(cases):
    pages = {
        p: snapshot(NOW, GAP / f"p{p:03}.json")["rows"] for p in {x.page for x in cases}
    }
    for x in cases:
        row = pages[x.page][f"{x.row:02}"]
        yield x, row["doubtful_formulas"] > 0, marked(row["text"], x.text)


def rate(xs):
    return f"{sum(x.hit for x in xs)}/{len(xs)}"


def audit():
    original, before = table(OLD)
    current, after = table(NOW)
    print("Version | all third matches | low agreements | remaining entries")
    for rev, full, group in [(OLD, original, before), (NOW, current, after)]:
        other = list((Counter(full) - Counter(group)).elements())
        print(rev[:8], rate(full), rate(group), rate(other))

    for label, changes in [
        ("lost", Counter(before) - Counter(after)),
        ("added", Counter(after) - Counter(before)),
    ]:
        print(label, sorted(x.address for x in changes.elements()))

    rows = list(classify(after))
    print(
        "Current group, rows and pages",
        len({x.address for x in after}),
        len({x.page for x in after}),
    )
    print("Row marked | formula marked | third matches")
    for state in [(True, True), (True, False), (False, False)]:
        group = [x for x, r, f in rows if (r, f) == state]
        print(*state, rate(group))
    print(
        "Matches on marked rows", sorted(x.address for x, r, _ in rows if r and x.hit)
    )
    print(
        "Misses on unmarked rows",
        sorted(x.address for x, r, _ in rows if not r and not x.hit),
    )


if __name__ == "__main__":
    audit()
