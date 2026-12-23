"""Printed Gabelsberger books (gbres1) -> line images and machine readings.

    python src/gb_harvest.py BOOK FIRST-LAST [--model M] [--lm DIR] [--tag r1] [--width 1600]

Per page: render, find text lines (src/segment.py), normalise them like manuscript lines
(src/lines.py), read them with the recogniser, decode with lexicon + language model (20 best),
and store per line: reading, token posteriors from the n-best list, and where each token lies.
Nothing here uses a transcription: the books have none.  Output:

    data/gb/lines/BOOK/pNNN_lKK.png          line images (kept across rounds)
    data/gb/read_TAG/BOOK/pNNN.json          readings of this round
"""
import argparse, glob, json, os, sys, time
from multiprocessing import Pool

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = "/project"


def book_path(prefix):
    fs = sorted(glob.glob(f"{ROOT}/data/gb/pdf/*/{prefix}*.pdf"))
    if not fs:
        raise SystemExit(f"no book {prefix}")
    return fs[0]


def render(doc, pno, width):
    import fitz
    p = doc[pno - 1]
    z = width / p.rect.width
    pm = p.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csRGB)
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3).copy()


def _lines_of_page(job):
    """Worker: one page -> line images on disk; returns their descriptions."""
    f, book, pno, width, out = job
    import fitz
    from segment import segment_page
    from lines import line_image
    try:
        rgb = render(fitz.open(f), pno, width)
        seg = segment_page(rgb)
    except Exception as e:                                   # a blank or odd page must not stop the book
        return pno, [], repr(e)
    res = []
    for k, L in enumerate(sorted(seg["lines"], key=lambda l: (l.y0 + l.y1) / 2)):
        img, geom = line_image(seg, L)
        if img is None or img.shape[1] < 60:
            continue
        path = f"{out}/p{pno:03d}_l{k:02d}.png"
        cv2.imwrite(path, img)
        core = img[24:72]
        res.append(dict(img=path, w=int(img.shape[1]), line=k, ink=round(float((img > 96).mean()), 4),
                        core=round(float((core > 96).mean()), 4), bbox=[geom["x0"], geom["y0"], geom["x1"], geom["y1"]],
                        scale=round(float(seg["scale"]), 2), page_w=int(rgb.shape[1])))
    return pno, res, None


def lines_of_book(book, pages, width=1600, workers=8):
    f = book_path(book)
    name = os.path.basename(f)[:-4]
    out = f"{ROOT}/data/gb/lines/{name}"
    os.makedirs(out, exist_ok=True)
    idx = f"{out}/index.json"
    have = json.load(open(idx)) if os.path.exists(idx) else {}
    todo = [p for p in pages if str(p) not in have]
    if todo:
        with Pool(workers) as pool:
            for pno, res, err in pool.imap_unordered(_lines_of_page, [(f, name, p, width, out) for p in todo]):
                have[str(pno)] = res
                if err:
                    print("  page", pno, err)
        json.dump(have, open(idx, "w"))
    return name, {p: have[str(p)] for p in pages}


def read_book(name, by_page, model, lm_dir, dec_kw, tag, workers=8, nbest=20):
    from htr import evaluate as E
    from htr.decode import confusion
    from htr.read_pages import spans_px
    out = f"{ROOT}/data/gb/read_{tag}/{name}"
    os.makedirs(out, exist_ok=True)
    pages = [p for p in sorted(by_page) if by_page[p] and not os.path.exists(f"{out}/p{p:03d}.json")]
    if not pages:
        return 0
    flat = [l for p in pages for l in by_page[p]]
    lps = [x.cpu().numpy() for x in E.line_logprobs(model, [l["img"] for l in flat])]
    it = iter(lps)
    page_lps = {p: [next(it) for _ in by_page[p]] for p in pages}
    with Pool(workers, initializer=E._init, initargs=(lm_dir, dec_kw)) as pool:
        outs = pool.map(E._decode_page, [(page_lps[p], nbest) for p in pages], chunksize=1)
    n = 0
    for p, nbs in zip(pages, outs):
        recs = []
        for l, lp, nb in zip(by_page[p], page_lps[p], nbs):
            text = nb[0]["text"] if nb else ""
            recs.append(dict(l, greedy=E.greedy_text(lp), lm_text=text,
                             nbest=[dict(text=d["text"], score=round(d["score"], 3), am=round(d["am"], 3), lm=round(d["lm"], 3)) for d in nb[:5]],
                             confusion=[(t, round(float(q), 4)) for t, q, _ in confusion(nb)],
                             spans=spans_px(lp, text, l["w"]), frames=int(lp.shape[0])))
            n += 1
        json.dump(dict(book=name, page=p, lines=recs), open(f"{out}/p{p:03d}.json", "w"), ensure_ascii=False)
    return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("book"); ap.add_argument("pages", help="FIRST-LAST")
    ap.add_argument("--model", default=f"{ROOT}/models/final/best.pt")
    ap.add_argument("--lm", default=f"{ROOT}/models/lm")
    ap.add_argument("--tag", default="r1")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--general-top", type=int, default=None)
    ap.add_argument("--lines-only", action="store_true")
    a = ap.parse_args()
    lo, hi = [int(x) for x in a.pages.split("-")]
    t0 = time.time()
    name, by_page = lines_of_book(a.book, list(range(lo, hi + 1)), a.width, a.workers)
    nl = sum(len(v) for v in by_page.values())
    print(f"{name}: {len(by_page)} pages, {nl} lines ({time.time() - t0:.0f} s)", flush=True)
    if not a.lines_only:
        from htr import evaluate as E
        model = E.load_model(a.model)
        n = read_book(name, by_page, model, a.lm, dict(general_top=a.general_top) if a.general_top else {}, a.tag, a.workers)
        print(f"  read {n} lines ({time.time() - t0:.0f} s)", flush=True)
