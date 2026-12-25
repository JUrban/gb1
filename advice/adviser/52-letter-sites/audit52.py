"""Aggregate within-formula diagnostics. Never export readings, sites or page names."""

import json
import re
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass

from align52 import ROOT, analyse, h15


@dataclass(frozen=True)
class Item:
    page: int
    row: int
    x: tuple
    y: tuple
    tex: str = ""
    other: str = ""
    holder: str = ""


def table(lines):
    """Read only formula comparison cells from the second-reading table."""
    active = False
    seen = False
    for line in lines:
        s = line.rstrip("\n")
        if s == "| row | first reading (printed) | second reading |":
            if seen:
                raise ValueError("duplicate comparison header")
            seen = active = True
            continue
        if not active or s == "|---|---|---|":
            continue
        if s == "":
            active = False
            continue
        match = re.fullmatch(r"\| l(\d+) \| (.*?) \| (.*?) \|", s)
        if not match:
            raise ValueError("comparison table format changed")
        r, x, y = match.groups()
        if y == "no formula typed at this place":
            y = ""
        if not all(re.fullmatch(r"\$[^$]+\$", t) for t in (x, y) if t):
            raise ValueError("unexpected cell")
        a, b = [tuple(h15.fnorm(t.replace(r"\|", "|"))) for t in (x, y)]
        if len(a) < 4 or a == b:
            raise ValueError("unexpected comparison")
        yield int(r), a, b, x.replace(r"\|", "|"), y.replace(r"\|", "|")


def edition_file(name):
    """Use the comparison tables as published before any H15 decisions."""
    rev = "7b8422aed4ff6f6873475201492199f772ed7688"
    if not re.fullmatch(r"pages[.]json|p[0-9]{3}[.]md", name):
        raise ValueError("unexpected edition path")
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{rev}:edition/ms1927/{name}"], cwd=ROOT
    ).decode("utf-8")


def published():
    manifest = json.loads(edition_file("pages.json"))
    if len(manifest) != 92 or len({r["file"] for r in manifest}) != len(manifest):
        raise ValueError("different release")
    items = []
    counts = Counter()
    for page in manifest:
        summary = page.get("formulas_second")
        if summary is None:
            continue
        if page["file"] != f"p{page['page']:03}.md":
            raise ValueError("unexpected filename")
        lines = edition_file(page["file"]).splitlines()
        rows = [
            Item(page["page"], *entry, holder=page["name"]) for entry in table(lines)
        ]
        if (
            len(rows) != summary["doubtful"]
            or summary["same"] + len(rows) != summary["compared"]
        ):
            raise ValueError("published totals changed")
        items.extend(rows)
        counts.update(
            pages=1,
            compared=summary["compared"],
            same=summary["same"],
            doubtful=len(rows),
        )
    if counts != Counter(pages=54, compared=652, same=504, doubtful=148):
        raise ValueError("wrong population")
    return items, counts


def groups(items, results, mode):
    """Group by holder and directed pair. Keep formula and both symbol indices."""
    out = defaultdict(set)
    for k, (f, a) in enumerate(zip(items, results, strict=True)):
        for i, j in getattr(a, mode):
            out[f.page, f.x[i], f.y[j]].add((k, i, j))
    return out


def rows(q, items):
    return {(items[k].page, items[k].row) for k, _, _ in q}


def qualify(g, items, min_rows=1):
    return {
        label: sites
        for label, sites in g.items()
        if len(sites) >= 3 and len(rows(sites, items)) >= min_rows
    }


def address_set(g):
    return {k for sites in g.values() for k, _, _ in sites}


def inventory(g, items):
    return {
        "questions": len(g),
        "pages": len({q[0] for q in g}),
        "formulas": len(address_set(g)),
        "sites": sum(map(len, g.values())),
        "distinct_first": len({(k, i) for sites in g.values() for k, i, _ in sites}),
        "distinct_second": len({(k, j) for sites in g.values() for k, _, j in sites}),
        "by_displayed_rows": dict(
            sorted(Counter(len(rows(sites, items)) for sites in g.values()).items())
        ),
        "by_kind": dict(sorted(Counter(h15.kind(x, y) for _, x, y in g).items())),
    }


def coverage(g, items):
    """Can all differences be reconciled by letter substitutions exactly where selected?"""
    touched = defaultdict(dict)
    for label, sites in g.items():
        for k, i, j in sites:
            touched[k][i, j] = label
    totals = Counter(
        touched=len(touched),
        length=0,
        uncovered=0,
        complete_single=0,
        complete_multiple=0,
    )
    complete = set()
    for k, positions in touched.items():
        x, y = items[k].x, items[k].y
        if len(x) != len(y):
            totals["length"] += 1
            continue
        diff = {(i, i) for i, (a, b) in enumerate(zip(x, y, strict=True)) if a != b}
        if not diff or not diff.issubset(positions):
            totals["uncovered"] += 1
            continue
        labels = {positions[ij] for ij in diff}
        totals["complete_single" if len(labels) == 1 else "complete_multiple"] += 1
        complete.add(k)
    totals["complete"] = len(complete)
    return totals, complete


def masking(g, items, results):
    """Blank all copies of the disputed symbol on its own side in the touched formula only."""
    extras = [set(), set()]
    fixed = [set(), set()]
    formulas = set()
    questions = set()
    for key, sites in g.items():
        _, u, v = key
        for k in {t[0] for t in sites}:
            f = items[k]
            for side, (text, ch) in enumerate(((f.x, u), (f.y, v))):
                named = {t[side + 1] for t in sites if t[0] == k}
                other = {i for i, a in enumerate(text) if a == ch} - named
                if other:
                    questions.add(key)
                    formulas.add(k)
                    extras[side].update((k, i) for i in other)
                    agreed = {ij[side] for ij in results[k].fixed_matches}
                    fixed[side].update((k, i) for i in other & agreed)
    return {
        "questions_with_extra": len(questions),
        "formulas_with_extra": len(formulas),
        "extra_first_second": [len(s) for s in extras],
        "fixed_agreement_first_second": [len(s) for s in fixed],
        "formulas_with_fixed_agreement": len({k for s in fixed for k, _ in s}),
    }


def report(items):
    results = [analyse(f.x, f.y) for f in items]
    groups_all = {
        mode: groups(items, results, mode) for mode in ("forward", "reverse", "forced")
    }
    qs = {mode: qualify(g, items) for mode, g in groups_all.items()}
    qs["forced_three_rows"] = qualify(groups_all["forced"], items, 3)
    selected = qs["forward"]
    lo, hi = Counter(), Counter()
    for f, a in zip(items, results, strict=True):
        for (u, v), (low, high) in a.bounds.items():
            lo[f.page, u, v] += low
            hi[f.page, u, v] += high
    always = {k for k, v in lo.items() if v >= 3}
    possible = {k for k, v in hi.items() if v >= 3}
    site_sets = {
        name: {pos for sites in g.values() for pos in sites} for name, g in qs.items()
    }
    possibilities = {(k, i, j) for k, a in enumerate(results) for i, j in a.possible}
    stats = {
        "pairs": len(items),
        "absent_second": sum(not f.y for f in items),
        "several_optimal_paths": sum(a.paths > 1 for a in results),
        "reader_order_changes_positions": sum(a.forward != a.reverse for a in results),
        "forward_differs_from_forced": sum(a.forward != a.forced for a in results),
        "forward_sites_outside_all_optima": sum(
            len(a.forward - a.possible) for a in results
        ),
        "uncertain_threshold": len(possible - always),
        "always_three": len(always),
        "possible_three": len(possible),
        "selected_always_three": len(set(selected) & always),
        "selected_possible_three": len(set(selected) & possible),
        "selected_same_three_fixed": sum(
            len(v & groups_all["forced"].get(k, set())) >= 3
            for k, v in selected.items()
        ),
        "selected_sites_outside_all_optima": len(site_sets["forward"] - possibilities),
    }
    if not set(qs["forced"]) <= always <= possible:
        raise ValueError("bad bounds")
    summary = {}
    for name, g in qs.items():
        cov, _ = coverage(g, items)
        summary[name] = {
            "inventory": inventory(g, items),
            "coverage": cov,
            "versus_forward": {
                "question_losses": len(set(selected) - set(g)),
                "question_gains": len(set(g) - set(selected)),
                "formula_losses": len(address_set(selected) - address_set(g)),
                "formula_gains": len(address_set(g) - address_set(selected)),
                "site_losses": len(site_sets["forward"] - site_sets[name]),
                "site_gains": len(site_sets[name] - site_sets["forward"]),
            },
            "mask_all": masking(g, items, results),
        }
    return {"alignment": stats, "questions": summary}


def run():
    items, counts = published()
    data = report(items)
    ref = data["questions"]["forward"]["inventory"]
    if (ref["questions"], ref["pages"], ref["formulas"]) != (12, 9, 60):
        raise ValueError("failed to reproduce the H15 baseline")
    return {"published": counts, **data}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
