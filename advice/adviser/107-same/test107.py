"""Check point uncertainty, side selection, equal labels and sample accounting."""

import json
from itertools import product

import numpy as np
import pytest

import audit107 as a


def test_all_independent_shifts():
    x = np.arange(-4, 5)
    for i, j in product(range(-10, 11), repeat=2):
        u, v = x + i, x + j
        delta = [p - q for p, q in product(u, v)]
        assert a.vote(u, v) == int(min(delta) > 0) - int(max(delta) < 0)
        expected = [int(p > 0 > q) - int(q > 0 > p) for p, q in product(u, v)]
        assert a.vote(u, v, True) == (expected[0] if len(set(expected)) == 1 else 0)
    assert a.vote(x + 4 + a.EPS / 2, np.zeros(9)) == 0
    assert a.vote(x + 4 + a.EPS / 2, x - 5, True) == 0
    with pytest.raises(ValueError):
        a.vote(x, x * np.nan)


def test_all_sign_patterns_and_relabeling():
    # Three copies in one row. Changing the answers must leave all votes fixed.
    t = a.f.Letter("p", 1, 9, "z", True, False)
    sites = [t, t, t, t._replace(symbol="Z"), t._replace(row=8), t._replace(page=2)]
    scores = {"left": np.tile([1, -1, 2, 0, 0, 0], (9, 1)).T, "right": np.zeros((6, 9))}
    base = list(a.trials(sites, scores))
    assert [(c.i, c.j) for c in base] == [(0, 1), (0, 2), (1, 2)]
    assert [c.calls for c in base] == [(1, 0), (-1, 0), (-1, 0)]
    for left, right, p, q in product((False, True), repeat=4):
        sites[:2] = [t._replace(left=left, right=right), t._replace(left=p, right=q)]
        c, d, e = a.trials(sites, scores)
        assert [z.calls for z in (c, d, e)] == [z.calls for z in base]
        assert c.truth == (left - p, right - q)
        assert c.matched == (left + right + p + q == 3)
        assert a.summarize([c])["identical"]["n"] == int(left == p and right == q)
        if c.matched:
            assert c.changed == int(right != q)


def test_single_vote_vs_both_and_neither():
    x = a.Trial("p", (1, 2), 0, 1, (2, 1), (0, -1), (0, 0))
    cases = [x._replace(calls=v) for v in [(0, 0), (0, -1), (0, 1), (1, 0), (-1, -1)]]
    m = a.matched(cases)
    assert m["given_side"]["n"] == 3 and m["given_side"]["wins"] == 2
    assert m["false_on_shared"]["n"] == 2
    assert m["both"] == m["neither"] == 1
    c = m["exclusive"]
    assert c["n"] == 3 and c["wins"] == c["reversed"] == c["wrong_side"] == 1


def test_1927_inventory_against_original_pairs():
    records = a.old.c.read()
    scores = {s: np.zeros((len(records), 9)) for s in a.f.SIDES}
    items = list(a.trials(a.sites27(records), scores))
    assert len(items) == 83
    assert {(t.i, t.j, a.f.SIDES[t.changed]) for t in items if t.matched} == {
        (min(z.pair, z.single), max(z.pair, z.single), z.side)
        for z in a.old.c.comparisons(records)
    }
    with pytest.raises(ValueError):
        a.sites27([records[0]._replace(point=None)])


def test_saved_totals():
    for arms in json.loads((a.HERE / "counts.json").read_text()).values():
        for panel in arms.values():
            m = panel["matched"]["all"]
            e = m["exclusive"]
            assert e["n"] == e["wins"] + e["reversed"] + e["wrong_side"]
            assert e["n"] + m["both"] + m["neither"] == m["n"]
            assert np.sum(panel["matched_by_photo"], axis=0).tolist() == [
                m["n"],
                m["given_side"]["n"],
                m["false_on_shared"]["n"],
                e["n"],
                e["wins"],
            ]
            c = panel["sides"]["all"]
            assert sum(g["n"] for g in c.values()) == 2 * panel["all_pairs"]["n"]
            for k, g in c.items():
                for tag, x in g.items():
                    assert x == sum(panel["sides"][s][k][tag] for s in a.f.SIDES)
        for group, g in arms["rank"]["sides"]["all"].items():
            h = arms["straddle"]["sides"]["all"][group]
            assert g["n"] == h["n"] and h["votes"] <= g["votes"]
