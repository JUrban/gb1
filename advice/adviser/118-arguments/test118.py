"""Checks for masked arguments, template substitution and the overlay control."""

import itertools
import json

import numpy as np
import pytest

import check118 as c
import ink118 as i
import predict118 as p
import score118 as s


def item(text, name="30"):
    seq = tuple(p.src.fnorm(text))
    return p.Item(name, 0, 0, seq, p.slots(seq))


def test_bare_bracketed_fraktur_and_binder():
    t = item(r"(Ex) \mathfrak{K}x \to F(x) \vee Lx")
    assert [slot.head for slot in t.args] == ["FRK", "F", "L"]
    assert p.decisions(t)["diverse"] == "x"
    assert p.decisions(t)["left_mode"] == "x"
    assert not item(r"F(x,y) \to Fx_1 \to Dy' \vee Az^2").args
    assert c.is_name(item(r"Zw(a,b,c)"))
    assert not c.is_name(item(r"Z(w)"))


def test_first_vs_rest():
    t = item("Hq & Kx & Kx")
    assert p.decisions(t)["two"] == "x"
    assert p.decisions(t)["diverse"] is None
    assert p.decisions(t, 2)["one"] is None
    assert p.decisions(t, 1)["first_other"] == "q"
    assert p.decisions(item("Fx & Gy"))["two"] is None
    assert p.decisions(item("Fx & Gy"))["one"] == "y"
    assert p.decisions(item("Fy"))["first_other"] is None
    assert p.mode("xyz") is None


def test_target_identity_hidden_everywhere():
    for seq in ("(x)Fq & (y)Ky & Ry", "Ab & Gb & Rc"):
        t = item(seq)
        for k, (pos, _) in enumerate(t.args):
            for x in "abxy":
                u = item("".join(t.seq[:pos] + (x,) + t.seq[pos + 1 :]))
                assert t.args == u.args
                assert p.decisions(t, k) == p.decisions(u, k)


def test_rotation_excludes_both_sides_and_weights_recipients():
    a, b, d = [item("F" + x, n) for x, n in zip("xyx", ["22", "23", "24"], strict=True)]
    assert a.photo == b.photo != d.photo
    assert s.rotated([a, b, d], {a: "x", b: "y", d: "x"}) == {
        "covered": 3,
        "expected_hits": 1.5,
    }
    assert s.rotated([a, b], {a: "x", b: "y"})["covered"] == 0
    assert len(p.dedup([a, b, d])) == 2


def test_real_change_filter_and_binding():
    t = item("Fq & Ky & Ry")
    assert c.changes(t.seq, item("Fy & Ky & Ry").seq) == 0
    assert c.changes(t.seq, item("Fq & Ka & Ry").seq) == 1
    assert c.changes(t.seq, item("Fq & Ky & Sy").seq) is None
    assert c.changes(t.seq, item("Fq & Ka & Ra").seq) is None
    # Three later a's. The first argument belongs to a different quantifier.
    u = item("(x)P(x) & (Qa & Ra & Pa)")
    assert p.decisions(u)["left_mode"] == "x"
    assert p.decisions(u)["two"] == "a"


def test_constant_and_parametric_substitutions():
    t = tuple("Fx")
    for var in ("x", "y"):
        mapping = {"F": (var, tuple("Gx"))}
        assert c.substitute(t, mapping, {"F"}) == tuple("Gx")
        assert c.substitute(t, mapping, set()) == tuple("Gx" if var == "x" else "Fx")
    assert c.substitute(t, {"F": ("y", tuple("Gy"))}, {"F"}) == tuple("Gx")
    assert c.substitute(t, {"F": ("x", tuple("Gy"))}, {"F"}) == tuple("Gy")
    with pytest.raises(ValueError):
        c.substitute(tuple("ExFx"), mapping, {"F"})
    with pytest.raises(ValueError):
        c.substitute(("F",), mapping, {"F"})


def test_overlays_and_shifts():
    a = np.eye(12, dtype=bool)
    b = a[:, ::-1]
    x, y = map(i.place, (a, b))
    x0, y0 = i.bits(x), i.bits(y)
    assert i.bits(x | y) == x0 | y0
    assert all(v.bit_count() == x0.bit_count() for v in i.views(x))
    table = i.fit(x0 | y0, [("b", [x0]), ("c", [y0])])
    assert table["bc"] == [1.0] and table["bb"] == table["cc"] == []
    assert table["b"] == table["c"] == [2 / 3]
    assert i.classify({"b": 1, "c": 1}) == "tie"
    with pytest.raises(ValueError):
        i.place(np.zeros((20, 20), dtype=bool))


def test_balanced_analytic_against_all_subsets_with_ties():
    vals = {"bb": [2, 5, 6], "bc": [3, 4, 5, 6, 6], "cc": [1, 3, 4, 5]}
    for short in vals:
        for n in (1, 2, 3):
            trial = dict(vals)
            trial[short] = vals[short][:n]
            combos = itertools.product(
                *(itertools.combinations(trial[k], n) for k in ("bb", "bc", "cc"))
            )
            wins = [max(y) > max(max(x), max(z)) for x, y, z in combos]
            assert i.equal_chance(trial) == pytest.approx(sum(wins) / len(wins))


def test_replay():
    with pytest.raises(ValueError):
        s.report(b"{}")
    data = s.report((p.freeze() + "\n").encode())
    assert json.loads(json.dumps(data)) == json.loads(
        (p.HERE / "counts.json").read_bytes()
    )
    result = json.loads((p.HERE / "checks.json").read_bytes())
    assert c.substitution() == result["substitution"]
    for book in ("27", "29"):
        assert c.cohort(book) == result[book]
