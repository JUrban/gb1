"""Reconstruct the scope of H15's actual occurrence masks from the published comparisons."""

import json
import sys
from collections import Counter, defaultdict

from align52 import ROOT, analyse, h15
from audit52 import coverage, groups, inventory, published, qualify, rows

sys.path.insert(0, str(ROOT / "advice/adviser/44-local-qwen/h2"))
from repeated_letters import proposals


def markable(items, q):
    """Apply the packet's actual mask checks and round-trip every box to normalised symbols."""
    kept = {}
    for label, sites in q.items():
        _, u, v = label
        chosen = set()
        for k in sorted({s[0] for s in sites}):
            f = items[k]
            text = h15.typed(f.tex)
            selected = {t for t in sites if t[0] == k}
            pos = {i for _, i, _ in selected}
            w = h15.disputed(list(f.x), list(f.y), u, v)
            if w != {f.x[:i].count(u) for i in pos}:
                raise ValueError("different occurrence selector")
            masked, n = h15.swap(text, u, lambda _: h15.BOX, w)
            if n != f.x.count(u) or not w:
                continue
            if tuple(h15.fnorm(masked)) != tuple(
                h15.BOX if i in pos else a for i, a in enumerate(f.x)
            ):
                raise ValueError("mask round trip failed")
            chosen.update(selected)
        if chosen:
            kept[label] = chosen
    return kept


def overlaps(items, g, per=3):
    """Estimate shared question displays. Only rows and formulas present in the public tables."""
    if per < 1:
        raise ValueError("invalid group size")
    order = sorted(g, key=lambda q: (items[min(g[q])[0]].holder, q[1], q[2]))
    assignment = {q: n // per for n, q in enumerate(order)}
    appearances = defaultdict(set)
    for q in order:
        for row in rows(g[q], items):
            appearances[row].add(q)

    def count(same_judge):
        questions = set()
        common_rows = set()
        shared_formulas = set()
        exposed = set()
        panels = set()
        for row, labels in appearances.items():
            if len(labels) < 2:
                continue
            for label in labels:
                others = [
                    key
                    for key in labels
                    if key != label
                    and (not same_judge or assignment[key] == assignment[label])
                ]
                if not others:
                    continue
                common_rows.add(row)
                panels.add((label, row))
                questions.add(label)
                for k, i, _ in g[label]:
                    f = items[k]
                    if (f.page, f.row) != row:
                        continue
                    for key in others:
                        if any(k == n for n, _, _ in g[key]):
                            shared_formulas.add(k)
                        # cmd_packet blanks only that other question's positions.
                        if not any(k == n and i == m for n, m, _ in g[key]):
                            exposed.add((k, i))
        return {
            "questions": len(questions),
            "shared_rows": len(common_rows),
            "question_row_displays": len(panels),
            "same_formulas": len(shared_formulas),
            "first_side_sites_visible_elsewhere": len(exposed),
        }

    return {
        "judges": len(set(assignment.values())),
        "question_rows": sum(map(len, appearances.values())),
        "distinct_rows": len(appearances),
        "all": count(False),
        "same_folder": count(True),
    }


def other_evidence(items, g, minimum=3, distinct_rows=2):
    """Keep a site only if the question is corroborated away from this displayed row."""
    keep = {}
    for key, sites in g.items():
        counts = Counter((items[k].page, items[k].row) for k, _, _ in sites)
        chosen = {
            t
            for t in sites
            if len(counts) - 1 >= distinct_rows
            and len(sites) - counts[items[t[0]].page, items[t[0]].row] >= minimum
        }
        if chosen:
            keep[key] = chosen
    return keep


def omit_shared(items, g, per=3):
    """Sensitivity after H15's unanimity report. Treat shared rows as abstentions."""
    order = sorted(g, key=lambda q: (items[min(g[q])[0]].holder, q[1], q[2]))
    support = [
        {(i // per, *address) for address in rows(g[key], items)}
        for i, key in enumerate(order)
    ]
    counts = Counter(r for group in support for r in group)
    shared = {r for r, n in counts.items() if n > 1}
    keep = {}
    others = {}
    for i, (key, group) in enumerate(zip(order, support, strict=True)):
        other_sites = {
            t
            for t in g[key]
            if (i // per, items[t[0]].page, items[t[0]].row) not in shared
        }
        if other_sites:
            others[key] = other_sites
        if 5 * len(group - shared) >= 4 * len(group):
            keep[key] = g[key]
    return {
        "lost_questions": len(g) - len(keep),
        "remaining_whole_formulas": coverage(keep, items)[0]["complete"],
        "whole_formulas_outside_shared_rows_before_quorum": coverage(others, items)[0][
            "complete"
        ],
    }


def one_abstention(items, g):
    """One abstention per question and otherwise unanimous votes. No extrapolation to that row."""
    survive = {
        key: sites
        for key, sites in g.items()
        if 5 * (len(rows(sites, items)) - 1) >= 4 * len(rows(sites, items))
    }
    _, complete = coverage(survive, items)
    # Each surviving question loses one whole displayed row. Enumerate the worst
    # and best loss over all patterns, accounting for overlapping formulas.
    masks = {0}
    for sites in survive.values():
        byrow = defaultdict(int)
        for k, _, _ in sites:
            f = items[k]
            byrow[f.page, f.row] |= 1 << k if k in complete else 0
        masks = {a | b for a in masks for b in byrow.values()}
    outcomes = [len(complete) - m.bit_count() for m in masks]
    return {
        "questions_passing": len(survive),
        "complete_if_pooled": len(complete),
        "complete_without_abstentions": [min(outcomes), max(outcomes)],
    }


def local_criterion(items):
    """Use the other adviser's actual unordered single-pair criterion at fixed formula pairs."""
    g = defaultdict(set)
    for k, f in enumerate(items):
        test = proposals(f.x, f.y)
        if test:
            pair, _ = test
            g[f.page, pair].add(k)

    def counts(n):
        supported = {q: s for q, s in g.items() if len({items[k].row for k in s}) >= n}
        return {
            "questions": len(supported),
            "formulas": sum(map(len, supported.values())),
            "pages": len({q[0] for q in supported}),
        }

    return {"one_row": counts(1), "three_rows": counts(3)}


def run():
    items, _ = published()
    results = [analyse(t.x, t.y) for t in items]
    selected = qualify(groups(items, results, "forward"), items)
    packet = markable(items, selected)
    sites = {t for s in packet.values() for t in s}
    fixed = {(k, i, j) for k, a in enumerate(results) for i, j in a.forced}
    if len(packet) != 11 or len(sites) != 77:
        raise ValueError("unexpected H15 selection")

    def summary(g):
        return {"inventory": inventory(g, items), "coverage": coverage(g, items)[0]}

    return {
        "display_before": overlaps(items, selected),
        "packet": summary(packet),
        "unfixed_in_packet": len(sites - fixed),
        "overlap": overlaps(items, packet),
        "omit_shared": omit_shared(items, packet),
        "other_evidence": summary(other_evidence(items, packet)),
        "row_stress": one_abstention(items, packet),
        "unordered_single_pair": local_criterion(items),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
