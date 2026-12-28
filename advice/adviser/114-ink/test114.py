"""Check the sample, spatial measurements, support restrictions and scoring."""

from dataclasses import replace

import numpy as np
import pytest

import measure114 as m

s = m.s


def test_frozen_sample():
    items, summary = s.sample()
    nearby = list(s.neighbors(items))
    controls = s.checks()
    points = m.coordinates(items + nearby + controls)
    assert len(points) == 37
    assert len(set((r.leaf, points[r.code]) for r in items + nearby + controls)) == 37
    assert not any(
        t.photo in s.photos.SKIP or s.src.excluded(t.leaf)
        for t in items + nearby + controls
    )
    assert summary["eligible_questions"] == 10
    assert (
        summary["eligible_occurrences"] == summary["dispute"]["letters"].total() == 12
    )
    assert not summary.get("without_unique_mark")
    assert len(nearby) == 3 and all(t.base == "a" and t.fraktur is None for t in nearby)
    assert len(controls) == 7 and all(
        t.base == "a" and t.plain[t.pos - 1] == "=" for t in controls
    )
    assert not {(t.leaf, t.row) for t in items} & {(t.leaf, t.row) for t in controls}
    with pytest.raises(ValueError):
        m.coordinates(items + controls)


def test_reservation():
    name = next(iter(s.photos.SKIP)) + "_R"
    with pytest.raises(ValueError, match="reserved"):
        list(s.words({}, name, 2))


def test_centered_hole_only():
    img = np.full((128, 128), 210, np.uint8)
    img[52:77, 52:77] = 20
    img[60:68, 60:68] = 210
    assert m.island(img, 64, 64) == 64
    assert m.island(img, 84, 64) == 0
    img[64, 64:80] = 210
    assert m.island(img, 64, 64) == 0
    with pytest.raises(ValueError):
        m.island(img, 34, 64)


def test_grid_against_direct_enumeration():
    gray = np.random.default_rng(50).integers(0, 256, (190, 250), dtype=np.uint8)
    desc = m.descriptor(gray, 120, 98)
    for j, (x, y) in enumerate(m.f.v.OFFSETS):
        sites = [
            m.f.v.features(gray, 120 + x + i, 98 + y + k) for i, k in m.f.v.OFFSETS
        ]
        for key in m.BANDS:
            raw = sum(p[key] for p in sites)
            np.testing.assert_allclose(
                desc[key][j], raw / np.linalg.norm(raw), atol=1e-12
            )


def test_exclusion_side_letter_self_and_abstention():
    t = s.Site("IMG_1_L", 0, 0, 0, ("a",), "dispute")
    same = replace(t, leaf="IMG_1_R")
    left = replace(t, leaf="IMG_2_R")
    right = replace(t, leaf="IMG_3_L")
    other = replace(right, plain=("b",))
    pixels = {
        k: {"centre": np.tile(v, (9, 1))}
        for k, v in [
            (t, [1, 0]),
            (same, [1, 0]),
            (left, [0, 1]),
            (right, [1, 0]),
            (other, [1, 0]),
        ]
    }
    labels = {t: True, same: True, other: True, left: False}
    assert m.vote(t, labels, pixels, "centre") is None
    assert all(m.vote(t, labels, pixels, "centre", allow_same=True) == 1)
    del labels[same]
    assert m.vote(t, labels, pixels, "centre", allow_same=True) is None
    labels[right] = True
    assert all(m.vote(t, labels, pixels, "centre") == 1)
    pixels[right] = pixels[left]
    assert all(m.vote(t, labels, pixels, "centre") == 0)


def test_flip_pairs_and_stability():
    t = s.Site("IMG_1_L", 0, 0, 0, ("a",), "example")
    bank = {replace(t, row=i, pair=i // 2 + 1): bool(i % 2) for i in range(8)}
    variants = list(m.variants(bank))
    assert variants[0] == bank
    assert len(set(tuple(x.values()) for x in variants)) == 16
    for labels in variants:
        for i in range(1, 5):
            assert sorted(b for e, b in labels.items() if e.pair == i) == [False, True]
    x = {0: np.ones(9), 1: None, 2: np.zeros(9), 3: np.array([-1] + [1] * 8)}
    r = m.counts(x, x)
    assert r["Fraktur"] == 2 and r["Fraktur_stable"] == 1
    assert r["unsupported"] == r["tie"] == 1
    assert m.counts(x, x, {0: False, 3: True})["wrong_stable"] == 1
