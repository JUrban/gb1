"""Independent enumeration and synthetic location, image and fold controls."""

from itertools import product

import numpy as np
import pytest

import edges104 as e
import point104 as p
import visual104 as v


def paths(x, y, i=0, j=0):
    """All edit scripts, with the unchanged target index (if any) of each source sign."""
    if i == len(x):
        yield len(y) - j, ()
        return
    if j < len(y):
        for cost, path in paths(x, y, i, j + 1):
            yield cost + 1, path
        for cost, path in paths(x, y, i + 1, j + 1):
            yield cost + (x[i] != y[j]), (j if x[i] == y[j] else None, *path)
    for cost, path in paths(x, y, i + 1, j):
        yield cost + 1, (None, *path)


def test_optimal_paths():
    strings = [s for k in range(4) for s in product("ab", repeat=k)]
    for x, y in product(strings, repeat=2):
        all_paths = list(paths(x, y))
        d = min(cost for cost, _ in all_paths)
        assert e.dist(x, y) == d
        expected = []
        for i in range(len(x)):
            ids = {path[i] for cost, path in all_paths if cost == d}
            expected.append((ids - {None}, None in ids))
        assert e.possible(x, y) == expected


def test_cases():
    x, y = tuple("Fx"), tuple("F(x)")
    assert e.terminal_pair(x, y)
    assert not e.terminal_pair(y, x) and not e.terminal_pair(x, tuple("(Fx)"))
    assert not e.terminal_pair(tuple("F1"), tuple("F(1)"))
    a = e.edge(x, y, 1)
    assert a["kept"] and not a["drop_helps"] and not a["one_run_explains"]
    assert e.edge(y, x, 1)["must_edit"]
    assert e.edge(x, y, 0)["fixed_edge"]
    assert e.edge("xx", "x", 1)["may_edit"]
    assert e.edge("ab", "abcd", 1)["one_run_explains"]
    assert e.edge("ab", "cab", 0)["one_sign_explains"]
    with pytest.raises(ValueError):
        e.edge([], y, 1)


def test_slots():
    a = p.parse(r"$( □1 ) + F(□2,□3)$ and $□4$", 4)
    assert a[1] == (1, 1, True, True)
    assert a[2] == (6, 1, True, False)
    assert a[3] == (7, 1, False, True)
    assert a[4][1] == 3
    for s in ("□1□1", "$□1□2", "□2□1", "□1"):
        with pytest.raises(ValueError):
            p.parse(s, 2)


def test_interpolation(monkeypatch):
    def site(i, x):
        pt = (x, 10, x, 10)
        return i, "a", [pt, pt], pt

    line = [site(1, 0), site(2, 100), site(3, 400)]
    line[1][2][:] = [None, None]
    slots = p.parse("$□1□2++□3$", 3)
    monkeypatch.setattr(p, "inventory", lambda: [(122, line, slots)])
    a = p.audit()
    for reader in ("hand", "opus", "sonnet"):
        rec = a["scores"]["local/" + reader + "/one_formula"]
        assert rec["order"] == 0 and rec["structure"] == 1 and rec["fix"] == 1
        assert rec["median_x_structure"] == 0
    assert p.panel([((25, 35), (26, 30), (0, 0))])["harm"] == 1


def test_development_counts():
    a = p.audit()
    assert a["inventory"]["hand"] == dict(centres=39, targets=25, rows=7)
    assert a["inventory"]["agreement"] == dict(centres=265, targets=161, rows=55)
    assert a["scores"]["local/agreement/one_formula"]["n"] == 139
    for report in a["scores"].values():
        assert report["fix"] - report["harm"] == report["structure"] - report["order"]


def test_gradient_regions():
    image = np.zeros((160, 200), np.uint8)
    image[40:80, 98:102] = 255
    a = v.features(image, 100, 80)
    assert not a["sides"].any()
    assert np.isclose(np.linalg.norm(a["centre"]), 1)
    image[54:94, 124:144] = 155
    b = v.features(image, 100, 80)
    np.testing.assert_array_equal(a["centre"], b["centre"])
    assert np.isclose(np.linalg.norm(b["sides"]), 1)
    for key in a:
        np.testing.assert_allclose(b[key], v.features(255 - image, 100, 80)[key])
    assert not v.features(image, 0, 0)["centre"].any()
    with pytest.raises(ValueError):
        v.features(image, -1, 0)


def test_photograph_holdout():
    data = [
        v.Sample("A", 1, 1, "x", 2),
        v.Sample("A", 2, 2, "x", 2),
        v.Sample("B", 3, 3, "x", 0),
        v.Sample("C", 4, 4, "y", 2),
    ]
    assert v.vote([1, 0.99, 0.6, 0.5], data) == 1
    assert v.vote([1, 0.99, 0.6, 0.5], data, data[0]) == 0
    assert v.vote([1, 0.99, 0.6, 0.6], data, data[0]) == 0.5
    assert v.vote([1, 0.99, 0.6, 0.5], data, data[0], True) is None
    assert v.vote([1, 0.99, 0.6, 0.5], data, data[2]) is None
    a = v.evaluate(data, [1, 0.5, 0, None])
    assert a["balanced_accuracy"] == 0.875 and a["both_skipped"] == 1


def test_grid():
    data = [v.Sample(str(i), i, i, "a", f) for i, f in enumerate([0, 1, 2, 2])]
    m = np.array([[1, 0], [1, 0], [0, 1], [0, 1]])
    grid = np.repeat(m[:, None], 9, axis=1)
    grid[0, 0] = [0, 1]
    report = v.stability(data, m, grid)
    assert report["none"]["mixed"] == report["one"]["never"] == 1
    assert report["both"]["always"] == 2
