"""Synthetic and aggregate safeguards for the separate sign experiment."""

import json

import numpy as np
import pytest

import flanks105 as f
import report105 as r


def sample(photo, kind, symbol="x", row=0, page=1):
    return f.Letter(photo, page, row, symbol, "l" in kind, "r" in kind)


def fixture():
    data = [
        sample("A", "lr"),
        sample("A", "l", page=2),
        sample("B", "l"),
        sample("C", "r"),
        sample("D", ""),
        sample("E", "lr"),
    ]
    rng = np.random.default_rng(112)
    inputs = f.views(f.v.unit(rng.normal(size=(len(data), 25, 1296))))
    return data, inputs


def test_windows():
    assert len(f.OFFSETS) == 25
    for (x, y), row in zip(f.v.OFFSETS, f.WINDOWS, strict=True):
        assert [f.OFFSETS[i] for i in row] == [(x + u, y + v) for u, v in f.v.OFFSETS]
    raw = np.zeros((1, 25, 12, 12, 9))
    raw[0, f.OFFSETS.index((20, -20)), 11, 5, 2] = 1
    features = f.views(raw.reshape(1, 25, -1))
    assert not features["right_avg"].any()
    assert not features["left"].any()
    assert np.flatnonzero(features["left_avg"].any(-1)).tolist() == [
        f.v.OFFSETS.index((10, -10))
    ]


def test_real_layout_on_synthetic_strokes():
    img = np.zeros((180, 240), np.uint8)
    img[60:140, 58:67] = 127
    left = f.views(f.grid(img, 120, 90)[None])
    assert not left["right_avg"].any()
    img[82:96, 172:177] = 255
    both = f.views(f.grid(img, 120, 90)[None])
    np.testing.assert_allclose(left["left_avg"], both["left_avg"])
    np.testing.assert_allclose(np.linalg.norm(both["right_avg"], axis=2), 1)
    v = both["joint"][0]
    np.testing.assert_allclose(both["joint_avg"][0, f.CENTRE], f.v.unit(v.sum(0)))


def test_distance():
    rng = np.random.default_rng(3)
    ref = f.v.unit(rng.normal(size=(7, 10)))
    qs = f.v.unit(rng.normal(size=(3, 9, 10)))
    label = np.arange(7) < 2
    pos, neg = (ref[ix].mean(0) for ix in (label, ~label))
    diff = ((qs - neg) ** 2).sum(-1) - ((qs - pos) ** 2).sum(-1)
    np.testing.assert_allclose(f.project(ref, qs, label, True), diff / 2, atol=1e-14)
    sims = qs @ ref.T
    np.testing.assert_allclose(
        f.project(ref, qs, label),
        sims[..., label].mean(-1) - sims[..., ~label].mean(-1),
        atol=1e-14,
    )
    assert np.isnan(f.project(ref, qs, label | ~label)).all()


def test_held_photo_and_bands():
    data, views = fixture()
    scores = f.out_of_photo(data, views)
    train = np.arange(2, 6)
    for feature, name in (("left_avg", "separate_avg"), ("right_avg", "opposite_avg")):
        s = views[feature][0] @ views[feature][train, f.CENTRE].T
        expected = s[:, [0, 3]].mean(1) - s[:, [1, 2]].mean(1)
        np.testing.assert_allclose(scores[name]["left"][0], expected, atol=1e-14)
    data[1] = sample("A", "r")
    for x in views.values():
        x[1] = 100
    changed = f.out_of_photo(data, views)
    for name, model in changed.items():
        for key, vec in model.items():
            np.testing.assert_allclose(vec[0], scores[name][key][0])


def test_unpaired_folds_and_unknown():
    data, views = fixture()
    train = np.arange(5)
    query = np.array([5])
    assert f.outside_paired_photos(data, train).tolist() == [
        False,
        False,
        True,
        True,
        True,
    ]
    score = f.fit(data, views, train, query)
    for name, start in (("unpaired_avg", 1), ("unpaired_photos_avg", 2)):
        desired = f.fit(data, views, train[start:], query)["separate_avg"]
        for k in ("left", "right", "pair"):
            np.testing.assert_allclose(score[name][k], desired[k])
        np.testing.assert_allclose(
            score[name]["pair"], np.minimum(score[name]["left"], score[name]["right"])
        )
    assert np.isnan(
        f.fit(data, views, np.array([2, 4]), query)["separate"]["pair"]
    ).all()


def test_matches():
    data = [
        sample("A", "lr"),
        sample("A", "l"),
        sample("A", "r"),
        sample("A", "l", "y"),
        sample("B", "l"),
        sample("B", "lr", row=1),
    ]
    pairs = list(r.contrasts(data))
    assert pairs == [(0, 1, "right"), (0, 2, "left"), (5, 4, "right")]
    scores = {k: np.zeros((6, 9)) for k in f.SIDES}
    scores["left"][0] = 1
    scores["right"][4] = 2
    report = r.rank(data, scores, pairs)
    assert (
        report["wins"] == 1.5 and report["ties"] == 1 and report["mean_photo"] == 0.375
    )


def test_grid_ties_and_missing():
    a = np.array([[1] * 9, [-1] * 9, [0] * 9, [1, -1] * 4 + [1], [np.nan] * 9])
    assert r.grid_stats(a) == dict(n=4, missing=1, centre=2, ever=2, always=1, ties=9)
    data = [sample("Z", "l")] * 2
    scores = {
        "separate_avg": dict(left=a[:2], right=a[:2]),
        "separate_mid": dict(left=a[:2] * 0, right=a[:2] * 0),
    }
    with pytest.raises(ValueError):
        r.cutoffs(data, scores)


def test_saved_counts():
    d = json.loads((f.HERE / "counts.json").read_text())
    r.compare_old(d)
    for model, t in d["all"].items():
        assert [t[k]["n"] for k in ("both", "single", "neither")] == [49, 95, 125]
        for x in t.values():
            assert x["always"] <= x["centre"] <= x["ever"] <= x["n"]
            assert x["missing"] == x["ties"] == 0
        if model in d["side_check"]:
            s = d["side_check"][model]
            assert s["left"]["both"] + s["right"]["both"] == t["single"]["centre"]
            assert s["both"]["both"] == t["both"]["centre"]
