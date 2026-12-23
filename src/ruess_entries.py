"""Cut every Ruess dictionary row into headword / outline / abbreviation crops.

Outline and abbreviation crops are built from connected components whose
centroid lies in the row band, so strokes reaching into neighbouring rows are
kept whole and the neighbours' strokes are excluded.
"""
import json, os, sys
import cv2, numpy as np
from PIL import Image

ROOT = "/project"


def cc_crop(bw, d, x0, x1, ya, yb, pad=3):
    """Components of bw inside columns [x0,x1) whose centroid row is in [ya,yb)."""
    H, W = bw.shape
    x0, x1 = max(0, x0), min(W, x1)
    y_lo, y_hi = max(0, ya - 30), min(H, yb + 30)
    sub = bw[y_lo:y_hi, x0:x1]
    n, lab, st, cen = cv2.connectedComponentsWithStats(sub, connectivity=8)
    keep = [i for i in range(1, n) if ya - y_lo <= cen[i][1] < yb - y_lo and st[i, 4] >= 3]
    if not keep:
        return None, None
    m = np.isin(lab, keep)
    ys, xs = np.nonzero(m)
    a, b, c, e = max(0, ys.min() - pad), min(sub.shape[0], ys.max() + pad + 1), max(0, xs.min() - pad), min(sub.shape[1], xs.max() + pad + 1)
    md = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8))[a:b, c:e]
    crop = (np.clip(d[y_lo:y_hi, x0:x1][a:b, c:e], 0, 1) * md * 255).astype(np.uint8)
    box = [int(x0 + c), int(y_lo + a), int(x0 + e), int(y_lo + b)]
    return crop, dict(box=box, n_cc=len(keep), ink=int(m.sum()))


def main():
    L = json.load(open(f"{ROOT}/data/ruess/layout.json"))
    out_dir = f"{ROOT}/data/ruess/entries"
    os.makedirs(out_dir, exist_ok=True)
    index = []
    for lay in L:
        if lay["rule_score"] < 4:
            continue
        name = f"s{lay['scan']:03d}{lay['side']}"
        rgb = np.asarray(Image.open(f"{ROOT}/data/ruess/pages/{name}.png").convert("RGB"))
        d = np.asarray(Image.open(f"{ROOT}/data/ruess/pages/{name}_d.png")).astype(np.float32) / 255.0
        bw = (d > 0.16).astype(np.uint8) * 255
        # remove rules
        for x in lay["rules"]:
            bw[:, max(0, x - 3):x + 4] = 0
        bw[:, max(0, lay["rules"][2] - 7):lay["rules"][2] + 8] = 0
        for gi, g in enumerate(lay["groups"]):
            for r in g["rows"]:
                if r["hw_ink"] < 40 or r["ol_ink"] < 12:
                    continue
                eid = f"{name}_g{gi}_r{r['r']:02d}"
                ol, oi = cc_crop(bw, d, r["split"], g["x1"], r["ya"], r["yb"])
                if ol is None:
                    continue
                ab, ai = cc_crop(bw, d, g["ax0"], g["ax1"], r["ya"], r["yb"])
                hw = rgb[max(0, r["ya"] - 5):r["yb"] + 7, max(0, g["x0"] - 2):r["split"]]
                Image.fromarray(hw).save(f"{out_dir}/{eid}_hw.png")
                Image.fromarray(ol).save(f"{out_dir}/{eid}_ol.png")
                rec = dict(id=eid, scan=lay["scan"], side=lay["side"], group=gi, row=r["r"], ol=oi)
                if ab is not None:
                    Image.fromarray(ab).save(f"{out_dir}/{eid}_ab.png")
                    rec["ab"] = ai
                index.append(rec)
    json.dump(index, open(f"{ROOT}/data/ruess/entries.json", "w"))
    print("entries", len(index), "with abbreviation", sum("ab" in r for r in index))
    w = np.array([r["ol"]["box"][2] - r["ol"]["box"][0] for r in index]); h = np.array([r["ol"]["box"][3] - r["ol"]["box"][1] for r in index])
    print("outline w median/95%", np.median(w), np.percentile(w, 95), "h", np.median(h), np.percentile(h, 95))


if __name__ == "__main__":
    main()
