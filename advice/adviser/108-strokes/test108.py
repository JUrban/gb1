"""Independent checks of study 108's interventions and accounting."""

import json

import numpy as np
import pytest

import parts108 as h
import probe108 as p


def test_full_grid_matches_original_at_edges():
    g = np.random.default_rng(238).integers(0, 256, (310, 420), dtype=np.uint8)
    with pytest.raises(ValueError):
        p.crop(g, 19, 100)
    for x, y in [(200, 150), (20, 20), (399, 289)]:
        gray = p.crop(g, x, y)
        assert gray.shape == p.reg.SHAPE
        np.testing.assert_allclose(
            p.grid(p.gradients(gray)), p.f.grid(g, x, y), atol=1e-12, rtol=0
        )


def test_mask_ink_edges_and_clipping():
    g = np.full(p.reg.SHAPE, 200, np.uint8)
    g[10, 5] = 150
    g[10, 10] = 149
    area = np.ones_like(g, bool)
    area[:10] = False
    (mask,) = p.reg.masks(g, [area])
    assert mask.sum() == 15 and mask[10:13, 8:13].all()
    with pytest.raises(ValueError):
        p.reg.masks(g[:-1, :], [area])


def test_perturbation_is_local_and_mass_control_is_exact():
    g = np.random.default_rng(0).integers(0, 256, p.reg.SHAPE, dtype=np.uint8)
    hist = p.gradients(g)
    mask = g > 123
    a = p.intervene(hist, mask, "omit")
    b = p.intervene(hist, mask, "diffuse")
    assert not a[mask].any()
    np.testing.assert_array_equal(a[~mask], hist[~mask])
    np.testing.assert_array_equal(b[~mask], hist[~mask])
    np.testing.assert_allclose(b.sum(-1), hist.sum(-1))
    assert np.all(np.ptp(b[mask], axis=1) == 0)
    np.testing.assert_array_equal(hist, p.gradients(g))
    with pytest.raises(ValueError):
        p.intervene(hist, mask, "unsupported")


def test_regions_match_the_fixed_inventory():
    regions = p.reg.load()
    records = p.a.old.c.read()
    cases = [t for t in p.a.old.c.comparisons(records) if t.side == "right"]
    pos = {t.pair for t in cases}
    neg = {i for i, u in enumerate(records) if not u.mark.right}
    assert len(cases) == 18 and len(pos) == 16 and len(neg) == 17
    assert set(regions) == pos | neg
    assert all(regions[i][0] == ")" for i in pos)
    assert all(len(regions[i][1]) == 2 for i in neg)
    assert [i for i, (label, _) in regions.items() if label.endswith("y")] == [
        1,
        12,
        20,
        24,
        29,
        34,
    ]
    assert [
        (records[i].page, records[i].row, records[i].letter) for i in (24, 25, 34, 35)
    ] == [("IMG_1115_L", 12, "u")] * 2 + [("IMG_1116_R", 12, "x")] * 2
    assert not regions[59][1][1].any()


def test_exposure_and_split():
    v = h.coverage()
    assert v.sum() == 9 * 60 * 120
    assert v[81, 121] == 6 and v[81, 131] == 9 and v[81, 191] == 0
    hist = np.zeros((*p.reg.SHAPE, 9))
    hist[..., 3] = 1
    mask = np.ones(p.reg.SHAPE, bool)
    upper, lower, w = h.split(hist, mask)
    assert not (upper & lower).any() and (upper | lower).all()
    assert w == 0.5 and v[upper].sum() == v[lower].sum()
    assert np.flatnonzero(upper).max() < np.flatnonzero(lower).min()
    with pytest.raises(ValueError):
        h.split(hist, ~mask)


def test_order_average():
    assert h.contributions(8, 6, 4, 3) == (1.5, 3.5)
    assert h.contributions(8, 4, 6, 3) == (3.5, 1.5)
    assert h.contributions(1, 2, 1, 2) == (-1, 0)


def test_contrasts_and_saved_values():
    d = json.loads((p.reg.HERE / "counts.json").read_text())
    s = json.loads((p.reg.HERE / "parts.json").read_text())
    for mode in p.MODES:
        for report in d[mode]["contrasts"].values():
            for counts in report.values():
                assert counts["right"] + counts["reverse"] + counts["pass_count"] == 18
        for name in ["arc", "y"]:
            g = s[mode + "_" + name]
            assert g["n"] == len(g["sites"])
            for i, frac, above, below in g["sites"]:
                assert abs(frac - 0.5) < 0.002
                if i in (24, 34, 35):
                    example = d["p50" if i == 24 else "p53"]
                    key = f"{i}_{mode}_" + ("first" if i == 35 else "next")
                    change = example[f"{i}_raw"][1] - example[key][1]
                    assert abs(above + below - change) < 2.1e-6
