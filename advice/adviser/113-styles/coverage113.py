"""Count complete support for disputed letters without publishing sites or labels."""

import csv
import json
from collections import Counter, defaultdict

import networkx as nx

import examples113 as src


def matching(pool, mode):
    """Bucket occurrences by requirement, then optional restrictions on contrasts."""
    out = defaultdict(lambda: defaultdict(lambda: [set(), set()]))
    for e in pool:
        need = (e.base, e.role if mode in ("role", "twin") else None)
        group = {
            "any": (),
            "book": (e.book,),
            "leaf": (e.book, e.leaf),
            "role": (e.book,),
            "twin": (e.book, e.plain, e.pos),
        }[mode]
        out[need][group][int(e.fraktur)].add(e.address)
    return out


def both(buckets):
    return any(a and b and len(a | b) > 1 for a, b in buckets.values())


def requirements(t, mode):
    return {(c, r if mode in ("role", "twin") else None) for c, r in t.needs}


def profile(targets, pool):
    counts = Counter(
        questions=len(targets),
        leaves=len({t.leaf for t in targets}),
        distinct_bases=len({b for t in targets for b, _ in t.needs}),
    )
    simple = matching(pool, "any")
    for i, label in enumerate(["all_latin", "all_fraktur"]):
        counts[label] = sum(
            all(simple[k][()][i] for k in requirements(t, "any")) for t in targets
        )
    for mode in ("any", "book", "leaf", "role", "twin"):
        groups = matching(pool, mode)
        counts[mode] = sum(
            all(both(groups[k]) for k in requirements(t, mode)) for t in targets
        )
    return counts


def coverage(targets, xs, ys):
    eligible = [t for t in targets if not src.excluded(t.leaf)]
    local = Counter()
    other = Counter()
    for t in eligible:
        for which, totals in [(True, local), (False, other)]:
            data = profile([t], [e for e in xs if (e.leaf == t.leaf) == which])
            for k, v in data.items():
                if k not in ("leaves", "distinct_bases"):
                    totals[k] += v
    return dict(
        local_eligible=local,
        other_leaves_eligible=other,
        all27=profile(targets, xs),
        all29=profile(targets, ys),
        pooled=profile(targets, xs + ys),
        guide=profile(targets, src.guide()),
        excluded_leaf=profile([t for t in targets if src.excluded(t.leaf)], xs + ys),
        eligible_leaf=profile(eligible, xs + ys),
    )


def data():
    q, blocked = src.questions()
    a, xs = src.agreed("27", src.files27(), blocked)
    b, ys = src.agreed("29", src.files29(), blocked)
    return q, xs, ys, {"27": a, "29": b}


def capacity(targets, pool, mode):
    """Row-disjoint maximum over all required letters, matching within notebook."""
    needs = set().union(*(requirements(t, mode) for t in targets))
    groups = matching(pool, mode)
    graph = nx.Graph()
    one = two = 0
    for key in sorted(needs):
        local = nx.Graph()
        for latin, fraktur in groups[key].values():
            local.add_edges_from(
                (x, y) for x in sorted(latin) for y in sorted(fraktur) if x != y
            )
        if local.number_of_edges():
            one += 1
            two += int(len(nx.max_weight_matching(local, maxcardinality=True)) >= 2)
            graph.add_edges_from(local.edges())
    return dict(
        required=len(needs),
        can_pair=one,
        can_pair_twice=two,
        disjoint_pairs=len(nx.max_weight_matching(graph, maxcardinality=True)),
    )


def lower_summary(targets, pool):
    bases = {b for q in targets for b, _ in q.needs}
    hits = [e for e in pool if e.base in bases and e.fraktur]
    # Can a reader tell which style is expected just by looking at a subscript?
    simple = matching(pool, "book")
    possible = {c for c in bases if both(simple[c, None])}
    subset = [e for e in pool if e.base in possible]
    counts = Counter(
        ("fraktur" if e.fraktur else "latin") + "_" + e.role for e in subset
    )
    return dict(
        profile=profile(targets, pool),
        fraktur_rows=len({e.address for e in hits}),
        fraktur_leaves=len({(e.book, e.leaf) for e in hits}),
        matched_bases_by_role=counts,
    )


def review_candidates():
    """Private host only. Prefer identical contexts after maximizing the pair count."""
    targets, blocked = src.questions()
    needed = {(b, r) for t in targets for b, r in t.needs if b.islower()}
    mapping = json.loads((src.A / "ms1927/collation/edition_map.json").read_bytes())
    controls = {
        (int(t["page"]), int(t["row"]))
        for t in csv.DictReader(
            (src.p.H92.parent / "third_h94/places.tsv").read_text().splitlines(),
            delimiter="\t",
        )
        if t["kind"] == "control"
    }
    if len(controls) != 12:
        raise ValueError("control addresses changed")
    pool = [
        e
        for e in src.agreed("27", src.files27(), blocked, 60)[1]
        if (mapping[e.leaf], e.row) not in controls
    ]
    graph = nx.Graph()
    for x in pool:
        if x.fraktur or (x.base, x.role) not in needed:
            continue
        for y in pool:
            if (
                not y.fraktur
                or (x.base, x.role) != (y.base, y.role)
                or x.address == y.address
            ):
                continue
            same = (x.plain, x.pos) == (y.plain, y.pos)
            weight = 100 * int(same) + int(x.leaf[:-2] != y.leaf[:-2])
            if weight > graph.get_edge_data(x.address, y.address, {}).get("weight", -1):
                graph.add_edge(x.address, y.address, weight=weight, pair=(x, y))
    chosen = nx.max_weight_matching(graph, maxcardinality=True)
    return [graph[u][v]["pair"] for u, v in sorted(chosen)], pool


def review_summary(targets):
    pairs, pool = review_candidates()
    return dict(
        profile=profile(targets, pool),
        max_pairs=len(pairs),
        requirements_represented=len({(x.base, x.role) for x, y in pairs}),
        photos=len({e.leaf[:-2] for pair in pairs for e in pair}),
        across_photos=sum(x.leaf[:-2] != y.leaf[:-2] for x, y in pairs),
        identical=sum((x.plain, x.pos) == (y.plain, y.pos) for x, y in pairs),
        capacity={m: capacity(targets, pool, m) for m in ("role", "twin")},
    )


def audit():
    q, xs, ys, c = data()
    sub = {
        "lower": [t for t in q if all(b.islower() for b, r in t.needs)],
        "upper": [t for t in q if all(b.isupper() for b, r in t.needs)],
    }
    if sum(map(len, sub.values())) != len(q):
        raise ValueError("unexpected mixed case")
    _, blocked = src.questions()
    sensitivity = {}
    for minimum in (60, 0):
        a = src.agreed("27", src.files27(), blocked, minimum)[1]
        b = src.agreed("29", src.files29(), blocked, minimum)[1]
        sensitivity[str(minimum)] = lower_summary(sub["lower"], a + b)
    return dict(
        inventory=c,
        review=review_summary(sub["lower"]),
        coverage=coverage(q, xs, ys),
        by_case={
            k: dict(
                support=profile(group, xs + ys),
                guide=profile(group, src.guide()),
                capacity={
                    m: capacity(group, xs + ys, m) for m in ("book", "role", "twin")
                },
            )
            for k, group in sub.items()
        },
        lower=lower_summary(sub["lower"], xs + ys),
        lower_sensitivity=sensitivity,
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
