"""Look for short sequences of consecutive numbers using only sixteen source outlines."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from lists import ROOT, detect, neighbours, prepare, read, shape

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "14-reread"))
from geometry import from_original

L = [207, 214, 225, 233, 247, 253]
R = [183, 195, 221, 255, 264, 278]
U = [88, 101, 124, 133]


def prototypes(path):
    p = read(path)
    if [v["ids"] for v in detect(p)["gap"]["groups"]] != [L, R, U]:
        raise ValueError("check page geometry or the OpenCV build")
    return [
        np.stack([shape(p, g[i]) for g in (L, R, U) if i < len(g)]) for i in range(6)
    ]


def scores(sim):
    def window(i):
        return sim[i : i + 4]

    def ordered(i):
        return float(np.diag(window(i)[:, :4]).mean())

    def free(i):
        return float(window(i).max(1).mean())

    def contrast(i):
        return ordered(i) - free(i)

    starts = range(len(sim) - 3)
    result = {
        name: round(max(fn(i) for i in starts), 5)
        for name, fn in [("ordered", ordered), ("free", free), ("regret", contrast)]
    }
    result["start"] = max(starts, key=ordered)
    result["nearest"] = (sim.argmax(1) + 1).tolist()
    return result


def panel(p, group, path):
    b = group["boxes"]
    x0 = max(0, min(x for x, _, _, _ in b) - 72)
    x1 = max(x + w for x, _, w, _ in b) + 365
    y0 = max(0, b[0][1] - 45)
    y1 = b[-1][1] + 134
    pic = Image.fromarray(p["rgb"][y0:y1, x0:x1])
    draw = ImageDraw.Draw(pic)
    for x, y, w, h in b:
        draw.rectangle(
            (x - x0 - 4, y - y0 - 3, x - x0 + w + 3, y - y0 + h + 3),
            outline="#cc4010",
            width=2,
        )
    pic.thumbnail((325, 348))
    pic.save(path)


def process(job):
    source, proto, folder = job
    cv2.setNumThreads(1)
    if isinstance(source, Path):
        p = read(source)
        num = int(source.stem[1:])
    else:
        p = prepare(from_original(source))
        num = source["page"]
    out = detect(p)
    for i, group in enumerate(out["gap"]["groups"]):
        q = np.stack([shape(p, j) for j in group["ids"]])
        sim = np.stack([(q @ a.T).max(1) for a in proto], axis=1)
        group.update(scores(sim))
        if folder:
            panel(p, group, folder / f"p{num:03d}_{i}.png")
    if isinstance(source, Path) and num == 4:
        out["nearest_from_left"] = neighbours(p, L, U + R)
    return num, out


def abbreviated(r):
    return {
        "scale": r["scale"],
        "dot": len(r["dot"]["groups"]),
        "gap": [
            {
                "n": len(g["ids"]),
                **{k: g[k] for k in ("free", "ordered", "regret", "nearest", "start")},
            }
            for g in r["gap"]["groups"]
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pages", type=Path, help="kit 18 rectifications")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--more", type=Path, help="kit 21 rectifications")
    mode.add_argument(
        "--transfer",
        action="store_true",
        help="1929/30 excluding the six reserved pages",
    )
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument(
        "--private", type=Path, help="fresh local output for small visual checks"
    )
    args = parser.parse_args()
    if args.private:
        args.private.mkdir(parents=True, exist_ok=False)
    proto = prototypes(args.pages / "p004.png")
    if args.more:
        batch = sorted(args.pages.glob("p???.png")) + sorted(args.more.glob("p???.png"))
        if len(batch) != 22:
            raise ValueError("unexpected set")
    else:
        reserved = set(
            json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
        )
        manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
        batch = [r for r in manifest if r["page"] not in reserved]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        result = dict(pool.map(process, [(p, proto, args.private) for p in batch]))
    if len(result) != len(batch):
        raise ValueError("duplicate IDs")
    print(
        json.dumps(
            {
                num: abbreviated(r)
                for num, r in sorted(result.items())
                if r["gap"]["groups"] or r["dot"]["groups"]
            }
            | {
                "pages": len(batch),
                "nearest_from_left": result[4].get("nearest_from_left"),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
