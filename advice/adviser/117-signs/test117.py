"""Synthetic controls for the cut, passage, sign and grouped-letter diagnostics."""

import itertools

import pytest

import focus117 as f
import macro117 as m
import predict117 as q
import score117 as s


def exhaustive(a, b):
    if len(a) == len(b):
        return [(0, len(a))]
    x, y = sorted([a, b], key=len)
    vals = {
        (i, j): q.p.dist(x, y[i:j])
        for i in range(len(y) + 1)
        for j in range(i, len(y) + 1)
    }
    best = min(vals.values())
    return [ij for ij, d in vals.items() if d == best]


def naive(seq, other, sources):
    return max(
        (
            len(seq[i:j])
            for i in range(len(seq))
            for j in range(i + 3, len(seq) + 1)
            if seq[i:j] not in other and any(seq[i:j] in src for src in sources)
        ),
        default=0,
    )


def test_cuts_and_passages():
    words = ["".join(t) for n in range(5) for t in itertools.product("ab", repeat=n)]
    sources = ["abbaba", "aaaa"]
    lookup = q.index(list(map(tuple, sources)))
    for a, b in itertools.product(words, repeat=2):
        assert q.cuts(a, b) == exhaustive(a, b)
        score = q.one_cut(q.distinctive((tuple(a), tuple(b))), lookup)
        assert score == (naive(a, b, sources), naive(b, a, sources))
        assert f.loci(a, b) == {(y, x) for x, y in f.loci(b, a)}


def test_no_votes_on_end_only_or_straddling_two_formulas():
    a, b = tuple("abc"), tuple("xabc")
    assert q.trim((a, b), q.cuts(a, b)[0]) == (a, a)
    x = q.distinctive((a, tuple("azc")))
    assert q.vote([x], q.index([tuple("ab"), tuple("c")])) == "-"
    assert q.vote([x], q.index([a, tuple("azc")])) == "-"
    assert q.vote([x], q.index([a])) == "A"


def test_mixed_includes_tie():
    pair = tuple("abc"), tuple("adc")
    x = q.distinctive(pair)
    assert q.vote([x, x[::-1]], q.index([pair[0]])) == "-"
    assert q.vote([x, ([], [])], q.index([pair[0]])) == "-"


def test_private_witness_and_gap():
    pair = (tuple("abc"), tuple("axc"))
    page = q.p.Section(1, [tuple("zabc")], {7: 0}, {7: pair})
    assert list(q.inspect(page, 7)) == [((0, 3), [(pair[0], 0, 1)], [])]
    assert f.loci(*pair) == {((1, 2), (1, 2))}
    assert len(f.loci("abc", "axbc")) == 3
    assert f.loci("abcd", "abxcd") == {((2, 2), (2, 3))}
    assert f.focus("abc", "abbc") == "ambiguous"
    assert f.focus("abc", "zaxcy") == "substitution_inside"
    assert not f.loci("abc", "bca")


def test_flat_group_preserves_scope_and_case():
    grouped = r"$\overline{\mathfrak {Xyz}}_n$"
    explicit = r"$\overline{\mathfrak X \mathfrak y \mathfrak z}_n$"
    assert q.p.fnorm(m.repair(grouped)) == q.p.fnorm(explicit) == m.independent(grouped)
    assert q.p.fnorm(m.repair(r"$\mathfrak{xy}$")) == ["FRx", "FRy"]
    assert m.printed_kind(r"$\overline{ab}$", r"$\overline{a}b$") == "signs"


@pytest.mark.parametrize(
    "tex",
    [
        r"\mathfrak{x_1}",
        r"\mathfrak{x}",
        r"\mathfrak a",
        r"\mathfrak{ab+c}",
        r"\mathfrak{\alpha b}",
        r"\mathfrak{{ab}}",
        r"\\mathfrak{ab}",
    ],
)
def test_unsupported_groups_untouched(tex):
    assert m.expand(tex) == tex


def test_frozen():
    with pytest.raises(ValueError):
        s.frozen(b"{}")
    with pytest.raises(ValueError):
        s.j.s.verify(b"[]")
