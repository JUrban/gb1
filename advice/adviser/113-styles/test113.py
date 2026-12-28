"""Synthetic controls, independent alignment oracle and archived totals."""

import itertools
import json
from pathlib import Path

import pytest

import audit113 as a
import coverage113 as c
import examples113 as s


def paths(x, y, j=0):
    if not x:
        yield len(y), ()
        return
    for d, path in paths(x[1:], y, j):
        yield d + 1, (None, *path)
    if y:
        for d, path in paths(x, y[1:], j + 1):
            yield d + 1, path
        for d, path in paths(x[1:], y[1:], j + 1):
            yield d + (x[0] != y[0]), (j, *path)


def oracle(x, y, free):
    # Enumerate every allowed substring of the longer one and every edit path.
    trials = []
    n, m = len(x), len(y)
    for start in range(max(m, n) + 1 if free and m != n else 1):
        for end in range(start, max(m, n) + 1) if free and m != n else [max(m, n)]:
            if m > n:
                trials.extend(paths(x, y[start:end], start))
            else:
                for d, path in paths(x[start:end], y):
                    trials.append((d, (None,) * start + path + (None,) * (n - end)))
    best = min(d for d, _ in trials)
    return [{p[i] for d, p in trials if d == best} for i in range(n)]


def test_all_minimum_alignment_destinations():
    words = [t for k in range(4) for t in itertools.product("ab", repeat=k)]
    for x, y, free in itertools.product(words, words, [False, True]):
        assert a.possible(x, y, free) == oracle(x, y, free)


def test_scope_and_ambiguity():
    assert a.possible(["FRx"], ["x", "FRx"]) == [{0, 1}]
    assert a.kind(["FRx"], ["x", "FRx"], 0, {0, 1}) == "unclear"
    assert a.kind(["FRx"], ["x", "x"], 0, {0, 1}) == "latin"
    assert a.kind(["FRx"], ["x"], 0, {0, None}) == "unclear"
    assert a.kind(["FRx"], ["X"], 0, {0}) == "unclear"


def test_display_contrasts_preserve_case_and_context():
    assert s.contrast((("FRa", "_", "2"), ("a", "_", "2"))) == {("a", "index")}
    assert not s.contrast((("FRa",), ("A",)))
    assert not s.contrast((("FRa", "X"), ("a", "Y")))
    assert s.role("(Ex)", 1) == "binder"
    assert s.role("a(x)", 0) == "head"


def test_exclusion_before_file_open():
    missing = Path("must_not_be_opened")
    for book, page in [("27", min(s.RESERVED)), ("29", "25"), ("29", "11")]:
        with pytest.raises(ValueError, match="ineligible"):
            s.agreed(book, {page: (missing, missing)}, set())
    assert not any(s.excluded(n) for n in s.files27())
    assert not (set(map(int, s.files29())) & (s.GUIDE_PAGES | s.SKIP29))


def test_pool_rejects_duplicates_uncertainty_and_blocked_rows(tmp_path):
    file = tmp_path / "marks.tsv"
    file.write_text(
        "".join(
            f"r{i:02d}\tformula\t1\t{x}\t{score}\t-\n"
            for i, x, score in [
                (1, "$x$", 90),
                (1, "$x$", 90),
                (2, "$x$", 79),
                (3, "$x?$", 99),
                (4, "$x$", 95),
                (5, "$x$", 80),
            ]
        )
    )
    leaf = next(iter(s.files27()))
    _, pool = s.agreed("27", {leaf: (file, file)}, {(leaf, 4)})
    assert [e.row for e in pool] == [5]


def test_pairs_are_whole_and_row_disjoint():
    def ex(row, seq):
        return list(s.examples("27", "p", row, 1, seq))

    q = s.Query("q", frozenset([("x", "other"), ("y", "other")]))
    pool = ex(1, ("FRx", "FRy")) + ex(2, ("x",)) + ex(3, ("y",))
    assert c.profile([q], pool)["role"] == 1
    assert c.capacity([q], pool, "role")["disjoint_pairs"] == 1
    assert c.profile([q], pool[:-1])["role"] == 0
    assert c.profile([q], ex(1, ("FRx", "FRy", "x", "y")))["book"] == 0
    assert c.profile([q], pool + ex(5, ("x", "y")))["twin"] == 1


def test_review_has_no_row_reuse_and_matches_the_intended_contrast():
    pairs, _ = c.review_candidates()
    assert len({e.address for pair in pairs for e in pair}) == len(pairs) * 2
    for x, y in pairs:
        assert (x.role, x.base) == (y.role, y.base)
        assert not x.fraktur and y.fraktur and x.base.islower()


def test_replay():
    for name, module in [("coverage", c), ("audit", a)]:
        assert module.audit() == json.loads(
            Path(__file__).with_name(name + ".json").read_bytes()
        )
