"""Reproduce agreement, compare position claims, and check the permutation argument."""

import json
from itertools import permutations

import page55
import reuse130 as r
from rows130 import HERE, TEST, gaps, inventory, originals


def test_inputs():
    assert all(p not in inventory.b.marks.HELD for _, p, *_ in originals())
    assert all(p not in TEST for _, p, *_ in gaps())
    assert all(5 not in rows for _, p, rows, *_ in gaps() if p == 65)


def test_ownership_is_physical():
    assert not r.collisions([{(0, 1), (0, 2)}, {(1, 1), (0, 3)}])
    assert r.collisions([{(0, 1), (0, 2)}, {(1, 1), (0, 2)}]) == {(0, 2)}


def test_counterexample_and_reversal():
    x, y = r"$P\to M$", r"$M\to S$"
    parts = r.parts(x, y)
    assert parts == (r"$P\to$", "$M$", r"$\to S$")
    cases = dict(r.trials(x, y, parts))
    assert cases["marked", 1, 0]["all_same"] == 1
    assert cases["marked", 1, 1]["all_same"] == 0
    for (mode, copies, _), outcome in cases.items():
        if copies == 1:
            assert not outcome["guard_all_same"]
        elif mode != "insert":
            assert outcome["guard_all_same"] == outcome["all_same"] == 1


def test_do_not_split_index():
    assert r.parts(r"$a_k$", r"$k=1$") == ()
    assert r.parts("$A$", "$AB$") is None
    assert r.parts(r"$A\to B$", r"$\mathfrak B\to C$") is None


def test_adjacent():
    left = r.tok(1, "$P$")
    right = r.tok(3, "$Q$")
    assert list(r.adjacent([left, r.tok(2, ","), right])) == [("$P$", "$Q$")]
    assert not list(r.adjacent([left, r.tok(2, "und"), right]))


def test_enumeration():
    six = tuple("".join(t) for t in permutations("abc"))
    pairs, equiv, exact, models, sym = page55.predict(
        six, ("bac", "cba", "acb"), ("abc", "cba", "acb", "bca")
    )
    assert (len(pairs), len(models), len(sym)) == (36, 64, 8)
    assert set(exact) == {("cab", "bac"), ("bac", "cab")}
    assert set(equiv) == {p for p in pairs if "bac" in p or "cab" in p}
    assert [p for p in exact if p[1].startswith("c")] == [("bac", "cab")]


def test_archive():
    assert r.result() == json.loads((HERE / "results.json").read_text())
    assert json.loads(json.dumps(page55.result())) == json.loads(
        (HERE / "page55.json").read_text()
    )
