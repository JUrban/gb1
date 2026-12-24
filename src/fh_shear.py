"""A sheared copy of a cut of the diary lines: data/fh/SRC -> data/fh/DST, every line image sheared by --shear.

The two hands differ in slant (main stroke direction 38 degrees from the vertical in Bernays, 14 in Faulhaber).
A model of one hand reads the other clearly better when the slant is made alike (data/agents/normalise/REPORT.md;
notes/NOTEBOOK.md, 24 Dec 2026), so the diary lines used together with the manuscript are sheared towards it.
shear = dx/dy, > 0 leans the tops of the strokes to the right.  The shear is horizontal only: no ink leaves the
96-pixel canvas; the image grows by shear * 96 pixels in width.  index.json is copied with the new widths, so
fh_export.py --sub DST gives the same pairs on the sheared images.

  python src/fh_shear.py --src lines_z --dst lines_zs --shear 0.3 --workers 6
"""
import argparse, json, os, sys
from multiprocessing import Pool

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cv2.setNumThreads(1)


def shear_image(im, shear):
    h, w = im.shape
    nw = int(round(w + abs(shear) * h))
    A = np.array([[1.0, -shear], [0.0, 1.0]])
    t = np.array([(nw - 1) / 2, (h - 1) / 2]) - A @ np.array([(w - 1) / 2, (h - 1) / 2])
    return cv2.warpAffine(im, np.c_[A, t], (nw, h), flags=cv2.INTER_LINEAR, borderValue=0)


def one(job):
    src, dst, shear = job
    idx = json.load(open(f"{src}/index.json"))
    os.makedirs(dst, exist_ok=True)
    for L in idx.get("lines", []):
        im = cv2.imread(L["img"], 0)
        out = shear_image(im, shear)
        p = f"{dst}/{os.path.basename(L['img'])}"
        cv2.imwrite(p, out)
        L["img"], L["w"] = p, int(out.shape[1])
    idx["shear"] = shear
    json.dump(idx, open(f"{dst}/index.json", "w"))
    return len(idx.get("lines", []))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="lines_z"); ap.add_argument("--dst", default="lines_zs")
    ap.add_argument("--shear", type=float, default=0.3); ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    jobs = []
    for d, _, files in os.walk(f"{ROOT}/data/fh/{a.src}"):
        if "index.json" in files:
            out = d.replace(f"/data/fh/{a.src}", f"/data/fh/{a.dst}", 1)
            if not os.path.exists(f"{out}/index.json"):
                jobs.append((d, out, a.shear))
    print(len(jobs), "scans to do", flush=True)
    with Pool(a.workers) as pool:
        n = sum(pool.imap_unordered(one, jobs, chunksize=8))
    print(n, "line images written")
