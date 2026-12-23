"""Dictionary outlines at the manuscript's size.

The normalised dictionary outlines (data/ruess/norm, "text scale 30") are smaller and thinner than
the same words in the manuscript's line images: measured on 117 words present in both, Bernays's
outline is 1.64x as tall, 1.39x as wide, strokes 1.70x as thick (notes/NOTEBOOK.md, 23 Dec).  The
augmentation varies size by about +-10 %, so the recogniser met the dictionary at a scale at which
it never meets the manuscript.  This writes rescaled copies (data/ruess/norm_s) and the matching
index files train_s.jsonl / train_AB_s.jsonl.

    python src/ruess_rescale.py [--fy 1.6 --fx 1.5]
"""
import argparse, json, os
from multiprocessing import Pool

import cv2
import numpy as np

ROOT = "/project"
H = 96


def one(job):
    r, fx, fy = job
    im = cv2.imread(r["img"], 0)
    if im is None:
        return None
    ys, xs = np.nonzero(im > 45)
    if len(ys) < 5:
        return None
    ih = ys.max() - ys.min() + 1
    f = min(1.0, 90.0 / (ih * fy))                         # a tall outline must still fit the line canvas
    sx, sy = fx * f, fy * f
    big = cv2.resize(im, (max(4, int(round(im.shape[1] * sx))), max(4, int(round(im.shape[0] * sy)))), interpolation=cv2.INTER_CUBIC)
    # keep the canvas centre where it was (outlines are placed relative to the line), then make it fit
    top = int(round(big.shape[0] / 2 - H / 2))
    y0, y1 = int(ys.min() * sy), int((ys.max() + 1) * sy)
    top = min(top, y0 - 2) if y0 - top < 2 else top
    top = max(top, y1 + 2 - H) if y1 - top > H - 2 else top
    out = np.zeros((H, big.shape[1]), np.uint8)
    a, b = max(0, top), min(big.shape[0], top + H)
    out[a - top:b - top] = big[a:b]
    cols = np.nonzero(out.max(0) > 30)[0]
    if len(cols) == 0:
        return None
    out = out[:, max(0, cols[0] - 3):cols[-1] + 4]
    path = r["img"].replace("/norm/", "/norm_s/")
    cv2.imwrite(path, out)
    return dict(r, img=path, w=int(out.shape[1]), dy=round(r.get("dy", 0.0) * sy, 1), f=round(f, 3))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fy", type=float, default=1.6)
    ap.add_argument("--fx", type=float, default=1.5)
    a = ap.parse_args()
    os.makedirs(f"{ROOT}/data/ruess/norm_s", exist_ok=True)
    recs = [json.loads(l) for l in open(f"{ROOT}/data/ruess/train.jsonl", encoding="utf-8")]
    with Pool(8) as pool:
        out = [x for x in pool.map(one, [(r, a.fx, a.fy) for r in recs], chunksize=200) if x]
    by_img = {x["img"].replace("/norm_s/", "/norm/"): x for x in out}
    with open(f"{ROOT}/data/ruess/train_s.jsonl", "w", encoding="utf-8") as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    n = 0
    with open(f"{ROOT}/data/ruess/train_AB_s.jsonl", "w", encoding="utf-8") as f:
        for l in open(f"{ROOT}/data/ruess/train_AB.jsonl", encoding="utf-8"):
            r = json.loads(l)
            x = by_img.get(r["img"])
            if x:
                f.write(json.dumps(dict(img=x["img"], text=r["text"], w=x["w"]), ensure_ascii=False) + "\n"); n += 1
    print(f"{len(out)} outlines rescaled ({sum(1 for x in out if x['f'] < 1)} reduced to fit); {n} in train_AB_s.jsonl; median width {int(np.median([x['w'] for x in out]))}")
