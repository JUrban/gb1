"""Checks on packet selection, letter identity, score direction and dependence."""

import json
from collections import Counter
from unittest.mock import patch

import numpy as np
import pytest

import measure106 as m
from centres106 import comparisons, parse, read
from pool106 import HERE, PAGES, SKIP, camera, f, photo, sample, select


def test_excludes_both_sides():
    name = sorted(SKIP)[0] + "_L"
    assert photo(name) == photo(name[:-1] + "S")
    with patch.object(
        PAGES, "extract", side_effect=AssertionError("read forbidden file")
    ):
        for side in "LRS":
            with pytest.raises(ValueError):
                camera(name[:-1] + side)
        with pytest.raises(ValueError):
            camera("IMG_1010_L/../foo")
    x = {(name, 1, 1): [("$(Ex)P(x)$", 90)]}
    assert select(x, x) == {}


def test_one_edit_and_exact_agreement():
    key = ("IMG_0000_L", 2, 3)
    x = {key: [("$(Ex)P(x)$", 80)]}
    group = select(x, x)
    a, b = group[key[:2] + ("x",)]
    assert a.right and not a.left and b.pair
    for value in [[("$(Ex)P(x)$", 79)], [("$(Ex)A(x)$", 80)], x[key] * 2, []]:
        assert select(x, {key: value}) == {}
    assert select(x, {(*key[:2], 4): x[key]}) == {}


def test_orientation_and_order():
    x = {("IMG_0000_R", 2, 3): [("$F(y,z)G(y)H(z)$", 100)]}
    groups = select(x, x)
    s = "IMG_0000_R 2 y 10,9 50,11\nIMG_0000_R 2 z 23,8 79,11"
    a, b = comparisons(parse(s, groups))
    assert (a.pair, a.single, a.side, a.earlier) == (1, 0, "right", False)
    assert (b.pair, b.single, b.side, b.earlier) == (3, 2, "left", False)
    for txt in [
        s.splitlines()[0],
        s.replace("50,11", "10,9"),
        s.replace("10,9 ", ""),
        s + "\n" + s,
    ]:
        with pytest.raises(ValueError):
            parse(txt, groups)
    points = parse(s.replace("10,9", "-"), groups)
    dummy = {"direct": {k: np.ones((4, 9)) for k in f.SIDES}}
    result = m.summarize(points, dummy)
    assert result["comparisons"] == 2 and result["missed"] == 1
    assert result["panels"]["all"]["methods"]["direct"]["wins"] == 0.5


def test_scores_from_other_notebook_only():
    data = [
        f.Letter(str(i), 1, 1, "a", left, right)
        for i, (left, right) in enumerate(
            [(False, False), (False, True), (True, False), (True, True)]
        )
    ]
    rng = np.random.default_rng(123)
    a, b = (f.v.unit(rng.normal(size=(size, 25, 1296))) for size in (4, 3))
    scores = m.predict(data, a, b)
    va, vb = f.views(a), f.views(b)
    for name in m.MODELS:
        for side in f.SIDES:
            k = ("right" if side == "left" else "left") if name == "opposite" else side
            key = k + "_avg"
            labels = [getattr(row, side) for row in data]
            ids = range(3) if name == "no_pair_photos" else range(4)
            sim = vb[key] @ va[key][:, f.CENTRE].T
            pos = sim[:, :, [i for i in ids if labels[i]]].mean(2)
            neg = sim[:, :, [i for i in ids if not labels[i]]].mean(2)
            np.testing.assert_allclose(scores[name][side], pos - neg, atol=1e-12)


def test_all_shifts():
    a = np.arange(9)
    g = m.credit(a + 0.5, a)
    assert g.trace() == 9 and g.sum() == 45
    assert m.credit(a, a).sum() == 40.5
    with pytest.raises(ValueError):
        m.credit(a, a * np.nan)
    assert m.sensitivity(g.reshape(1, -1))["changes"] == 1
    x = sample()
    rec = read()
    cases = list(comparisons(rec))
    assert (len(x), len(rec), len(cases)) == (32, 85, 55)
    assert len({(p.page, p.point) for p in rec}) == 85
    assert Counter(c.side for c in cases) == {"left": 37, "right": 18}
    assert sum(t.earlier for t in cases) == 41
    assert len({t.photo for t in cases}) == 11
    assert all(t.photo not in SKIP for t in cases)
    for group in {r[:2] for r in rec}:
        line = [r for r in rec if r[:2] == group]
        assert sorted(line, key=lambda x: x.point[0]) == sorted(
            line, key=lambda x: x.mark
        )


def test_photo_mean_weights():
    cases = list(comparisons(read()))
    a = cases[0]
    b = next(t for t in cases if t.photo != a.photo)
    info = m.metric(
        [a, a, b], np.broadcast_to(np.array([0, 0, 1])[:, None, None], (3, 9, 9))
    )
    assert info["wins"] == 1 and info["photo_mean"] == 0.5


def test_saved():
    r = json.loads((HERE / "counts.json").read_text())
    assert r["missed"] == r["missing_centres"] == 0
    t = r["panels"]
    assert t["all"]["n"] == r["comparisons"]
    for k, s in t["all"]["methods"].items():
        assert s["wins"] == sum(photo[k] for photo in r["by_photo"])
        for a, b in [("left", "right"), ("earlier", "later")]:
            assert s["wins"] == t[a]["methods"][k]["wins"] + t[b]["methods"][k]["wins"]
        assert s["common"]["all_win"] >= s["independent"]["all_win"]


def test_ink_direction_and_margin():
    x = np.zeros((240, 240), np.uint8)
    x[118:122, 70:76] = 1
    x[116:124, 166:169] = 255
    a = m.counts(x, 120, 120)
    assert (a == [-24, 24]).all()
    # At the leftmost probe three of nine nested shifts reach x=120.
    x[120, 120] = 1
    diff = m.counts(x, 120, 120) - a
    np.testing.assert_allclose(
        diff[:, 1], [1 / 3 if dx == -10 else 0 for dx, _ in f.v.OFFSETS]
    )
    assert not diff[:, 0].any()
    assert m.counts(x, 0, 0).shape == (9, 2)
    with pytest.raises(ValueError):
        m.counts(x, 240, 12)


def test_disjoint_intervals():
    cases = list(comparisons(read()))[:1]
    (item,) = cases
    scores = np.zeros((85, 9))
    scores[item.pair] = np.arange(9)
    scores[item.single] = np.arange(9) - 1
    # The common offsets agree. Different offsets can reverse the comparison.
    assert (m.credit(scores[item.pair], scores[item.single]).diagonal() == 1).all()
    assert m.selective(cases, {item.side: scores})["all"]["kept"] == 0
    scores[item.single] -= 7
    assert m.selective(cases, {item.side: scores})["all"]["kept"] == 0
    scores[item.single] -= 1
    got = m.selective(cases, {item.side: scores})["all"]
    assert got["kept"] == got["wins"] == 1
    got = m.selective(cases, {item.side: -scores})["all"]
    assert got["kept"] == 1 and got["wins"] == 0


def test_saved_stability():
    r = json.loads((HERE / "counts.json").read_text())
    for k, v in (("all", "all"), ("left", "left"), ("right", "right")):
        a = r["panels"][k]["methods"]["direct"]["independent"]
        b = r["selective"]["1927"][v]
        assert b["kept"] == a["all_win"] + a["all_loss"]
        assert b["wins"] == a["all_win"]
        assert b["n"] == b["kept"] + a["changes"]
    assert sum(r["panels"]["all"]["ink_overlap"].values()) == r["comparisons"]
