"""Independent finite checks, anonymized search edge cases and public replay."""

import json
from collections import Counter
from fractions import Fraction
from itertools import product

import pytest

import domain120 as d
import find120 as f
import references120 as ref


def saved(name):
    return json.loads((f.HERE / f"{name}.json").read_bytes())


def test_cell_and_guards():
    points = [(1, 2), (1, 1), (3, 2), (2, 1), (3, 1)]
    assert [d.cell(*xy) for xy in points] == [1, 2, 4, 8, 16]
    for r in range(32):
        included = [i for i in range(5) if 2**i & r]
        check = d.passes(r)
        assert check["inhabited"] == bool(included)
        assert check["proper"] == (len(included) < 5)
        assert check["downward"] == (included == list(range(len(included))))
        assert check["no_maximum"] == (not included or max(included) in (0, 2, 4))
    assert d.allowed() == {1, 7}
    with pytest.raises(ValueError):
        d.cell(1, 0)
    with pytest.raises(ValueError):
        d.passes(32)
    with pytest.raises(ValueError):
        d.allowed("unrecognized")


@pytest.mark.parametrize(
    ("dropped", "rogue", "result"),
    [("inhabited", 0, 1), ("proper", 31, 31), ("downward", 6, 7), ("no_maximum", 3, 3)],
)
def test_each_guard_has_a_witness(dropped, rogue, result):
    subset = {1, rogue}
    assert {k for k, v in d.passes(rogue).items() if not v} == {dropped}
    assert d.union(subset, d.allowed(dropped)) == result
    assert d.union(subset, d.allowed()) == 1


def test_dp_against_subfamily_counts():
    # Count extensions whose union is contained in each possible ceiling T.
    # Forced choices cannot leak outside T. Optional choices outside the domain are free.
    for domain in [set(d.ALL), set(), d.allowed()] + [d.allowed(k) for k in d.RULES]:
        hist = d.outcomes(domain)
        for top in range(32):
            permitted = sum(
                1
                for r in range(32)
                if r not in {1, 7} and (r not in domain or r | top == top)
            )
            expected = 0 if (1 in domain and not (top & 1)) else 2**permitted
            assert sum(n for r, n in hist.items() if r | top == top) == expected
    # Closed finite family, brute force only the four optional subrelations.
    check = Counter()
    domain = {0, 1, 2, 3, 6, 7}
    for pick in product((0, 1), repeat=4):
        r = 1
        for take, element in zip(pick, (0, 2, 3, 6), strict=True):
            if take:
                r |= element
        check[r] += 2**26
    assert d.outcomes(domain) == check


def test_nested_quantifiers():
    for n in (3, 24):
        for b, values in d.quantifiers(n).items():
            assert values["exists_x_exists_y"] and values["all_y_exists_x"]
            assert not (values["all_x_all_y"] or values["exists_x_all_y"])
            assert (
                values["all_x_exists_y"]
                == values["exists_y_all_x"]
                == (Fraction(b) <= 1)
            )
    with pytest.raises(ValueError):
        d.quantifiers(1)
    assert d.report() == saved("domain")


def test_mask_and_neighbour_boundaries(tmp_path):
    raw = {(50, 19): "1:alt 2:~~Wort~~", (50, 20): "1:geheim", (51, 0): "1:anders"}
    path = f.make_corpus(raw, tmp_path, False, (50, 20))
    with open(path) as stream:
        text = stream.read()
    assert "geheim" not in text and "Wort" not in text
    assert f.visible(raw[50, 19], True) == "1:alt 2:Wort"
    words = {(50, 1): {"dog"}, (51, 0): {"cat"}}
    assert f.window(words, 50, 1, range(-2, 3)) == {"dog"}
    assert [c for c in range(15) if f.covers(50, 18, c)] == [7, 8]
    assert not f.covers(50, 17, 7)


def test_ties_and_distant_only():
    dest = {
        (46, 9): {"cat", "dog"},
        (18, 8): {"cat"},
        (18, 7): {"cat"},
        (17, 2): {"cat"},
    }
    out = f.rank({"cat", "dog"}, 50, dest, {"dog": 10, "cat": 2})
    assert out["rank"] == 2 and out["ties"] == [1, 2]
    assert out["covers"] and out["top3"] == ["17.02", "18.07"]
    assert f.rank(set(), 50, dest, {})["rank"] is None


def test_bibliography():
    data = ref.find(
        [
            ("p.1", "Upper boundary segment. UNION REAL\nNUMBERS"),
            ("p.2", "predicative class of classes. reducibility"),
        ]
    )
    assert data["direct_all"] == data["limit_segment"] == [1]
    assert data["predicative_reduce"] == [2]
    assert data["class_segment"] == []
    assert saved("references")["Principia"]["class_segment"] == [317]


def test_archive():
    assert json.loads(json.dumps(f.report())) == saved("find")
    for k, v in saved("find").items():
        if "keep_strikes" in k:
            assert v["before_5"]["rank"] == 1 and v["before_5"]["covers"]
