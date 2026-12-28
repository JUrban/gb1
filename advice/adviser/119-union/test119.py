"""Enumeration, adversarial layouts, historical replay and independent set checks."""

import itertools
import json
from fractions import Fraction

import pytest

import gaps119 as g
import replay119 as r
import unions119 as u


def saved(name):
    return json.loads((g.HERE / f"{name}.json").read_bytes())


def test_all_small_deletions():
    for n in range(2, 9):
        for word in itertools.product("ab", repeat=n):
            for width in range(1, n):
                sources = {}
                for j in range(n - width + 1):
                    other = word[:j] + word[j + width :]
                    sources.setdefault(other, []).append(j)
                expected = []
                for short, places in sources.items():
                    valid = () if 0 in places or len(short) in places else tuple(places)
                    assert g.cuts(word, short) == valid
                    assert g.cuts(short, word) == ()
                    for j, piece in g.fragments(word, short).items():
                        assert short[:j] + piece + short[j:] == word
                    expected.extend([valid] * len(valid))
                assert sorted(g.alternatives(word, width)) == sorted(expected)


def synthetic(side=0):
    first = {(5, 1): tuple("abcxd")}
    second = {(5, 1): tuple("abd"), (6, 1): tuple("cx")}
    maps = (first, second)
    deletions = ({(6, 1)}, set())
    links = ({(6, 1): 5}, {(6, 1): 5})
    return g.Leaf(
        "27",
        "example",
        maps[::-1] if side else maps,
        deletions[::-1] if side else deletions,
        links,
        set(),
    )


@pytest.mark.parametrize("side", [0, 1])
def test_links_both_directions(side):
    leaf = synthetic(side)
    stats, rows = g.find([leaf])
    ((gp, donor, start),) = g.hints(iter(rows))
    assert (donor, start) == ((6, 1), 2)
    assert stats["1927_other"]["internal"] == 1
    assert gp.longer_side == side
    assert not gp.sites(2) and not gp.sites(reverse=True)
    leaf.links[1].clear()
    assert not list(g.hints(rows))


def test_missing_deletion_duplicate_donor_or_multiple_borrowers():
    leaf = synthetic()
    leaf.deletes[0].clear()
    assert not list(g.hints(g.find([leaf])[1]))
    leaf = synthetic()
    leaf.marks[1][4, 2] = tuple("cx")
    assert not list(g.hints(g.find([leaf])[1]))
    leaf = synthetic()
    for marks in leaf.marks:
        marks[5, 2] = marks[5, 1]
    assert not list(g.hints(g.find([leaf])[1]))


def test_same_lost_fragment_two_different_sites():
    leaf = synthetic()
    leaf.marks[0][5, 1] = tuple("acxcxb")
    leaf.marks[1][5, 1] = tuple("acxb")
    _, gaps = g.find([leaf])
    assert len(gaps[0].sites()) == 2
    assert not list(g.hints(gaps))


def test_separate_end_and_intervening_change():
    assert not g.cuts("abcabc", "abc")
    assert not g.cuts("abcde", "ace")
    assert not g.cuts("abc", "abc")
    assert g.cuts("aXXb", "aXb") == (1, 2)
    assert g.normalize(r"$\mathfrak{C}a$", "plain") == g.normalize("$Ca$", "strict")
    assert g.normalize(r"$\mathfrak{C}a$", "strict") != g.normalize("$Ca$", "strict")
    assert g.normalize(r"$\mathfrak{Cx}$", "expanded") == ("FRC", "FRx")
    with pytest.raises(ValueError):
        g.normalize("$Ca$", "unknown")


def test_set_model_by_independent_enumeration():
    world = range(3)
    subsets = [frozenset(s) for k in range(4) for s in itertools.combinations(world, k)]
    proper = {s for s in subsets if 0 < len(s) < 3 and all(x - 1 in s for x in s if x)}

    def merge(family):
        return frozenset(x for x in world if any(x in q for q in family))

    changed = both = 0
    for k in range(len(subsets) + 1):
        for f in itertools.combinations(subsets, k):
            a = merge(f)
            b = merge(set(f) & proper)
            changed += int(a != b)
            both += int(a != b and a in proper and b in proper)
    assert (changed, both) == (244, 2)
    assert u.audit(3)["changed_both_cuts"] == both
    assert u.audit(3)["changed"] == changed
    with pytest.raises(ValueError):
        u.audit(5)


def test_interval_examples():
    for a, b in itertools.product(range(1, 26), repeat=2):
        one, hidden, exposed = u.rational(Fraction(a, b))
        assert one == hidden == (a < b)
        assert exposed == (a < 2 * b)
    with pytest.raises(ValueError):
        u.rational(Fraction(0))


def test_archive():
    data = g.report()
    assert data == saved("gaps")
    assert r.replay() == saved("replay")
    assert json.loads(json.dumps(u.report())) == saved("unions")
    for panels in data.values():
        for rec in panels.values():
            c = rec["panel"]
            assert c["disagree"] == sum(
                c[k]
                for k in ("internal", "end_possible", "equal_length", "other_unequal")
            )
            assert c["internal"] == rec["gaps"]
    hints = list(g.hints(g.find(g.corpus())[1]))
    ((gap, source, pos),) = hints
    assert gap.leaf.name == r.LEAF and gap.target == (20, 1)
    assert (source, pos) == ((21, 1), 14)


def test_saved_probe_grid():
    result = saved("probe")
    for site, entry in result["positions"].items():
        for method in ("disk", "component"):
            grid = entry[method + "_grid"]
            assert sum(grid.values()) == 9
            if site.startswith("lower_"):
                assert grid == {"21": 9}
            if site.startswith("upper_"):
                assert grid == {"20": 9}
