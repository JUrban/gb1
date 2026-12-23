"""Read pages of the printed Gabelsberger books (gbres1) with the recogniser: render, find lines, decode.

    python src/gb_read.py BOOKPREFIX PAGES [--model models/final/best.pt] [--lm models/lm] [--save DIR]
"""
import argparse, glob, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = "/project"


def book_path(prefix):
    fs = sorted(glob.glob(f"{ROOT}/data/gb/pdf/*/{prefix}*.pdf"))
    if not fs:
        raise SystemExit(f"no book {prefix}")
    return fs[0]


def render(path, pno, width=1600):
    import fitz
    d = fitz.open(path)
    p = d[pno - 1]
    z = width / p.rect.width
    pm = p.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csRGB)
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3).copy()


def page_lines(rgb):
    from segment import segment_page
    from lines import line_image
    seg = segment_page(rgb)
    out = []
    for L in sorted(seg["lines"], key=lambda l: (l.y0 + l.y1) / 2):
        img, geom = line_image(seg, L)
        if img is not None and img.shape[1] >= 40:
            out.append((img, geom))
    return out, seg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("book"); ap.add_argument("pages")
    ap.add_argument("--model", default=f"{ROOT}/models/final/best.pt")
    ap.add_argument("--lm", default=f"{ROOT}/models/lm")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--save", default=None)
    a = ap.parse_args()
    from htr import evaluate as E
    model = E.load_model(a.model)
    E._init(a.lm, {})
    f = book_path(a.book)
    for pno in [int(x) for x in a.pages.split(",")]:
        rgb = render(f, pno, a.width)
        ls, seg = page_lines(rgb)
        import cv2, tempfile
        tmp = a.save or tempfile.mkdtemp(dir="/tmp/claude-1001/s/330651796628/scratchpad")
        os.makedirs(tmp, exist_ok=True)
        paths = []
        for k, (im, _) in enumerate(ls):
            paths.append(f"{tmp}/p{pno:03d}_l{k:02d}.png"); cv2.imwrite(paths[-1], im)
        lps = [x.cpu().numpy() for x in E.line_logprobs(model, paths)]
        nb = E._decode_page((lps, 5))
        print(f"== {os.path.basename(f)[:40]} p.{pno}: {len(ls)} lines, text scale {seg['scale']:.1f}")
        for k, ((im, g), lp, n) in enumerate(zip(ls, lps, nb)):
            print(f"{k:2d} w={im.shape[1]:4d} | {E.greedy_text(lp)[:110]}\n       LM | {(n[0]['text'] if n else '')[:110]}")
