"""Tests of the Faulhaber chain: reading the edition's markup, finding rows, aligning text to rows."""
import os, sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import fh_align, fh_pages, fh_parse  # noqa: E402


def test_markup_gives_lines_pages_and_flags():
    html = ('<html><body><div class="doc-text">Erste Zeile mit <span class="longhand">Huber</span>'
            '<span class="lb edit-comment"> /</span><br>zweite <span class="line-through">falsch</span> Zeile'
            '<span class="lb edit-comment"> /</span><br>'
            '<div class="edit-comment new-folio">➥ Seite 2</div>dritte Zeile</div><p>ausserhalb</p></body></html>')
    d = fh_parse.Doc(); d.feed(html); d.close()
    pages = [[l for l in p] for p in d.pages]
    assert [len(p) for p in pages] == [2, 1]
    assert pages[0][0]["raw"] == "Erste Zeile mit Huber" and abs(pages[0][0]["lh"] - 5 / 18) < 0.002 and not pages[0][0]["flags"]
    assert pages[0][1]["raw"] == "zweite Zeile" and pages[0][1]["flags"] == ["deleted"]       # struck-out word left out, line flagged
    assert pages[1][0]["raw"] == "dritte Zeile"                                               # the page note is not text
    assert fh_parse.norm_text("Um ½ 3 Uhr") == "um 1/2 3 uhr"


def test_indentation_inside_the_markup_is_not_counted_as_longhand():
    """The edition's files are indented inside the spans; that white space is no writing (a line once measured 5.5)."""
    html = ('<html><body><div class="doc-text"><span class="longhand">16\n                    <span class="super">h</span>\n'
            '            Dr\n            \n            Tettenweis,</span>\n            \n            wird dorthin schreiben. Wieder nach\n'
            '            <span class="longhand">Tirol</span></div></body></html>')
    d = fh_parse.Doc(); d.feed(html); d.close()
    l = d.pages[0][0]
    assert l["raw"] == "16 h Dr Tettenweis, wird dorthin schreiben. Wieder nach Tirol"
    assert abs(l["lh"] - 21 / 52) < 0.002 and abs(l["longhand"] / len(l["raw"]) - l["lh"]) < 0.02


def test_rows_of_a_drawn_page_are_found_and_touching_rows_parted():
    rng = np.random.RandomState(0)
    m = np.zeros((700, 900), np.uint8)
    ys = [80 + 56 * k for k in range(10)]
    for k, y in enumerate(ys):                         # ten rows of short strokes, slightly rising
        for x in range(40, 860, 22):
            yy = int(y - 0.01 * (x - 450) + rng.randint(-3, 4))
            m[yy - 9:yy + 9, x:x + 14] = 1
    m[ys[3]:ys[4], 300:304] = 1                        # a long descender joins rows 3 and 4
    import cv2
    _, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    seg = dict(mask=m, lab=lab, stats=st, cen=cen, scale=18.0)
    lines = fh_pages.profile_lines(seg)
    assert len(lines) == 10
    assert abs(seg["pitch"] - 56) <= 3 and abs(seg["shear"] + 0.01) <= 0.005
    assert max(L.y1 - L.y0 for L in lines) < 56        # no line holds two rows


def test_alignment_follows_the_order_and_knows_how_sure_it_is():
    C = np.full((5, 4), 6.0, np.float32)
    for i, j in ((0, 0), (1, 1), (3, 2), (4, 3)):      # image line 2 has no text
        C[i, j] = 2.0
    assert fh_align.nw(C, 2.5) == [(0, 0), (1, 1), (3, 2), (4, 3)]
    P = fh_align.posteriors(C, 2.5, 0.5)
    assert all(P[i, j] > 0.95 for i, j in ((0, 0), (1, 1), (3, 2), (4, 3))) and P[2].max() < 0.05
    C[3, 2] = C[2, 2] = 4.0                            # two image lines fit text 2 equally: neither pair is sure
    P = fh_align.posteriors(C, 2.5, 0.5)
    assert 0.3 < P[2, 2] < 0.7 and 0.3 < P[3, 2] < 0.7 and P[0, 0] > 0.95
