"""Tiny exhaustive controls and replay of the precommitted readings."""

import json
from itertools import combinations, product

import pytest

import cards122 as c
import score122 as s


def query():
    return next(
        c.contests({(1, 4): (("vor", "baum", "hier"), ("vor", "bäume", "hier"))})
    )


def sample():
    # Page five is too close. Page six has two separated singletons and
    # a stronger non-joint match. Page ten contains a joint window.
    rows = {(p, j): () for p in (5, 6, 10) for j in range(1, 11) if j != 5}
    rows[5, 4] = ("baum", "bäume")
    rows[6, 1] = ("baum",)
    rows[6, 10] = ("vor", "bäume", "hier")
    rows[10, 3] = ("vor", "baum")
    rows[10, 7] = ("bäume",)
    return c.s.Pages(rows)


def test_boundaries():
    b = sample()
    q = query()
    e = c.evidence(b, q)
    assert set(e.left) == set(e.right) == {6, 10}
    assert not e.together and e.spans == {(10, 3)}
    assert s.decide(b, q, e, False) == "bäume"
    assert s.decide(b, q, e, True) == "baum"
    assert s.decide(b, q, s.drop_row(b, q, (10, 3)), True) is None
    assert c.evidence(b, q) == e


def test_masks_and_abstentions():
    pairs = list(
        c.contests({(1, 4): (("baum", "am", "ort"), ("bäume", "am", "platz"))})
    )
    assert [q.masked for q in pairs] == [("[?]", "am", "[…]"), ("[…]", "am", "[?]")]
    assert not s.adjacent(("ort", "[?]", "[…]"), 1, ("ort", "platz"))
    assert not s.adjacent(("[?]", "¤"), 0, ())
    q = query()
    for line in [("vor", "baum"), ("vor", "baum", "vor", "bäume")]:
        b = c.s.Pages({(10, 1): line, (10, 5): ()})
        e = c.evidence(b, q)
        assert s.decide(b, q, e, False) is None
        assert s.decide(b, q, e, True) is None


def test_null_by_enumeration():
    b = sample()
    x, y = {6: {1, 2}, 10: {10}}, {6: {10}, 10: {1, 4}}
    for left, right in [(x, y), (y, x)]:
        # Includes physical row five, a gap in the index.
        values = [
            any(
                abs(r - k) <= 4
                for p, placed in zip((6, 10), shuffled, strict=True)
                for r in placed
                for k in left[p]
            )
            for shuffled in product(
                *(combinations(range(1, 11), len(right[p])) for p in (6, 10))
            )
        ]
        assert 0 < sum(values) < len(values)
        assert c.chance(b, left, right) == pytest.approx(sum(values) / len(values))
    assert c.chance(b, {6: {1}}, {10: {1}}) == 0


def test_row_distance():
    q = query()
    assert s.effect(q, q.site.a) == 1
    assert s.effect(q, q.site.b) == -1
    assert s.effect(q, ("vor", "hier")) == 0
    assert s.effect(q, ("bäume", "vor", "baum", "hier")) == 1
    refs = {(1, 4): q.site.b}
    assert s.assess([(q, None)], refs)["abstain"] == 1
    assert s.assess([(q, "bäume")], refs)["keep_better"] == 1
    assert s.assess([(q, "baum")], refs)["net"] == -1
    with pytest.raises(ValueError):
        s.assess([(q, "ort")], refs)


def test_drop_against_full_reindex():
    b = sample()
    q = query()
    for key in b.rows:
        other = c.s.Pages({**b.rows, key: ()})
        reduced = s.drop_row(b, q, key)
        assert reduced == c.evidence(other, q)
        for both in [True, False]:
            assert s.decide(b, q, reduced, both) == s.decide(other, q, reduced, both)


def test_real_cards():
    b, pool, cards = c.build()
    assert c.select(b, pool) == cards
    sources = {q.page for q, _, _ in cards}
    assert len(cards) == len(sources) == len({q.pair for q, _, _ in cards}) == 16
    assert not sources & {87, 100}
    assert not set(b.keys) & c.a.RESERVED
    for q, options, k in cards:
        assert k[0] not in sources and abs(k[0] - q.page) > 4
        assert set(options) == set(q.pair) <= set(b.visible[k])
    for q, e in pool:
        assert e.spans == {
            k
            for k, line in b.visible.items()
            if abs(k[0] - q.page) > 4 and q.pair[0] in line and q.pair[1] in line
        }


def test_replay():
    assert s.report() == json.loads((c.HERE / "results.json").read_text())


def test_reachability():
    """Find the oracle pairs in the unkeyed pool by final position and both words."""
    rows, refs = c.a.load()
    candidates = {q.address: q.pair for q in c.contests(c.machines())}
    n = 0
    for row in rows:
        for site in c.a.sites(row.final, refs[row.address]):
            proposed = candidates.get((row.page, row.line, site.i))
            assert (proposed == tuple(sorted(site.pair))) == (
                c.a.vote(site, row.first) == "b"
            )
            n += 1
    assert n == 193
