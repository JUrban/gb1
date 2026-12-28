"""The audit of page edges: a stroke that runs across the straightened page's edge is found; the paper's own
edge is not taken for one; the old page stays in the extended one pixel for pixel."""
import os, sys, tempfile

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
sys.path.insert(0, HERE)
import edge_audit as E                                          # noqa: E402

PAPER, TABLE, WHITE, INK = (205, 196, 160), (120, 120, 124), (238, 238, 240), (40, 50, 90)


def photo(table, strokes, paper=(200, 300, 1400, 2100)):
    """A sheet (x, y, w, h) on a table, with strokes given as (x0, y0, x1, y1, width)."""
    im = np.full((2600, 1900, 3), table, np.uint8)
    x, y, w, h = paper
    im[y:y + h, x:x + w] = PAPER
    for x0, y0, x1, y1, t in strokes:
        cv2.line(im, (x0, y0), (x1, y1), INK, t, cv2.LINE_AA)
    rng = np.random.default_rng(0)
    return np.clip(im.astype(np.int16) + rng.integers(-3, 4, im.shape), 0, 255).astype(np.uint8)


def run(rgb, quad, m=130, out_h=1200, store=None):
    rec = dict(name="t", quad=quad, side="S", crop=None, image=store or "/nonexistent", rotate180=False)
    ext, ok, pw = E.extended(rgb, rec, m, out_h)
    if store:
        E.with_old(ext, rec, pw, m, out_h)
    return E.measure(ext, ok, pw, m, out_h), ext, pw


# the sheet is 1400 x 2100 at (200, 300); the page stage's corners lie 80 px inside it at the bottom
QUAD = [[200, 300], [1599, 300], [1599, 2320], [200, 2320]]
WRITING = (500, 1000, 620, 1040, 7)                             # ordinary writing inside the page: the ink threshold needs some


def test_a_stroke_across_the_bottom_edge_is_flagged():
    res, _, _ = run(photo(TABLE, [(700, 2250, 760, 2370, 7), WRITING]), QUAD)
    assert res["bottom"]["crossing"] > 40 and res["bottom"]["pieces"] == 1, res["bottom"]
    assert all(res[e]["crossing"] == 0 for e in ("top", "left", "right")), res


def test_a_stroke_wholly_beyond_the_edge_is_counted_apart():
    res, _, _ = run(photo(TABLE, [(700, 2340, 800, 2365, 7), WRITING]), QUAD)
    assert res["bottom"]["crossing"] == 0 and res["bottom"]["whole"] == 1, res["bottom"]


def test_the_end_of_the_paper_is_no_stroke():
    """Corners on the paper's own corners, a white table, a short dark shadow along the paper's end."""
    quad = [[200, 300], [1599, 300], [1599, 2399], [200, 2399]]
    res, _, _ = run(photo(WHITE, [(800, 2399, 1000, 2399, 5), WRITING]), quad)
    assert res["bottom"]["crossing"] == 0 and res["top"]["crossing"] == 0, res


def test_writing_that_reaches_the_end_of_the_paper_goes_to_the_second_queue():
    """The corners lie 20 px inside the paper at the right; a bracket runs from the page to the paper's end."""
    quad = [[200, 300], [1579, 300], [1579, 2320], [200, 2320]]
    res, _, _ = run(photo(TABLE, [(1560, 900, 1597, 905, 7), (1597, 880, 1597, 1000, 7), WRITING]), quad)
    assert res["right"]["crossing"] == 0 and res["right"]["at_end"] > 40, res["right"]


def test_the_stored_page_is_in_the_extension_pixel_for_pixel():
    rgb = photo(TABLE, [(700, 2250, 760, 2370, 7), WRITING])
    M, out_w = E.transform(QUAD, 1200)
    old = cv2.warpPerspective(rgb, M, (out_w, 1200), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "t.png")
        cv2.imwrite(path, cv2.cvtColor(old, cv2.COLOR_RGB2BGR))
        _, ext, pw = run(rgb, QUAD, store=path)
        assert (ext[130:130 + 1200, 130:130 + pw] == old).all()
        assert E.strip(ext, pw, 130, "bottom", 190, 1200).shape[:2] == (190 + 130, pw)


def test_which_side_is_the_fold():
    assert E.kind("L", "right") == "gutter" and E.kind("L", "left") == "outer"
    assert E.kind("R", "left") == "gutter" and E.kind("R", "right") == "outer"
    assert E.kind("S", "left") == "outer" and E.kind("R", "top") == "top"


if __name__ == "__main__":
    for name, f in sorted(globals().items()):
        if name.startswith("test_") and callable(f):
            f(); print("ok", name)
