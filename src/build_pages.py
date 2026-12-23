"""Assemble the canonical page set data/pages/pNNN.png and a tracked manifest.

For out-of-focus pages the sharper re-shoot is preferred; the blurred original
stays in data/pages_raw for reference.
"""
import json, os, shutil, hashlib
import cv2, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sharpness(path):
    g = cv2.imread(path, 0)
    h, w = g.shape
    c = g[h // 8:-h // 8, w // 8:-w // 8]
    gx = cv2.Sobel(c, cv2.CV_32F, 1, 0); gy = cv2.Sobel(c, cv2.CV_32F, 0, 1)
    return float(np.percentile(np.hypot(gx, gy), 99))


def main():
    raw = os.path.join(ROOT, "data/pages_raw")
    out = os.path.join(ROOT, "data/pages")
    os.makedirs(out, exist_ok=True)
    recs = json.load(open(os.path.join(raw, "pages.json")))
    re = {r["page"]: r for r in json.load(open(os.path.join(raw, "reshoots.json")))}
    man = []
    for r in sorted(recs, key=lambda r: r["page"]):
        alt = None
        if r["page"] in re:
            alt, r = r, re[r["page"]]
        dst = os.path.join(out, f"p{r['page']:03d}.png")
        shutil.copyfile(r["out"], dst)
        g = cv2.imread(dst, 0)
        m = dict(page=r["page"], image=os.path.relpath(dst, ROOT), photo=r["photo"], side=r["side"],
                 quad=[[round(v, 1) for v in p] for p in r["quad"]], rotate180=r.get("rotate180", False),
                 crop_x=[r["x0"], r["x1"]], size=[g.shape[1], g.shape[0]], sharpness=round(sharpness(dst), 1))
        if alt:
            m["superseded_photo"] = alt["photo"]
        man.append(m)
    json.dump(man, open(os.path.join(ROOT, "annotations/pages_manifest.json"), "w"), indent=1)
    print(len(man), "pages; min sharpness", min(m["sharpness"] for m in man))


if __name__ == "__main__":
    main()
