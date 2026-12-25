"""A reader's packet for the foot of IMG_1092_L. All images stay local."""

import argparse
import json
from pathlib import Path

from PIL import Image

from lists import detect, read
from order import L, R

from segment import segment_page  # isort: skip

REGIONS = {
    "left": (0, 2200, 495, 2800),
    "right": (1360, 2025, 2199, 2800),
    "middle": (365, 2040, 1360, 2380),
}
TAIL = 2665


def zone(x, y):
    # Disjoint for counting. Prefer left to middle in their overlap.
    for name, (x0, y0, x1, y1) in REGIONS.items():
        if x0 <= x < x1 and y0 <= y < y1:
            return name
    return None


def mixed_lines(seg):
    s = float(seg["scale"])
    result = {}
    for i, line in enumerate(seg["lines"]):
        units = {}
        for j in line.cc:
            x, y, w, h, area = seg["stats"][j].tolist()
            if area < 0.10 * s * s or max(w, h) < 0.5 * s or w > 5 * s or h > 4 * s:
                continue
            unit = zone(x + w / 2, y + h / 2)
            if unit:
                units.setdefault(unit, []).append(int(j))
        if len(units) > 1:
            result[i] = units
    return result


def bands(group, box, padding):
    """Core intervals are disjoint. Expose extra ink across the cut to the reader."""
    x0, y0, x1, y1 = box
    edges = [y0] + [y for _, y, _, _ in group[1:]] + [y1]
    for i, (x, y, w, h) in enumerate(group):
        if not (x0 <= x < x + w <= x1 and edges[i] <= y < y + h <= edges[i + 1]):
            raise ValueError("marker crosses the cut")
        yield (x0, max(y0, edges[i] - padding), x1, min(y1, edges[i + 1] + padding))


def build(p, folder=None):
    rgb = p["rgb"]
    runs = detect(p)["dot"]["groups"]
    if rgb.shape[:2] != (2800, 2199) or [g["ids"] for g in runs] != [L, R]:
        raise ValueError("unexpected page or markers")
    seg = segment_page(rgb)
    local = {}
    for name, (x, y, u, v) in REGIONS.items():
        s = segment_page(rgb[y:v, x:u])
        local[name] = {"rows": len(s["lines"]), "scale": float(s["scale"])}
    boxes = {
        "overview": (0, 1740, 2199, 2800),
        **REGIONS,
        "tail": (0, TAIL - 15, 575, 2800),
    }
    for side, group, key in zip(("left", "right"), runs, ("L", "R")):
        x, y, u, v = REGIONS[side]
        if side == "left":
            v = TAIL
        crops = bands(group["boxes"], (x, y, u, v), round(p["scale"] * 0.75))
        boxes.update({f"{key}{i}": b for i, b in enumerate(crops, 1)})
    if folder is not None:
        folder.mkdir(exist_ok=False, parents=True, mode=0o700)
        page = Image.fromarray(rgb)
        for key, b in boxes.items():
            page.crop(b).save(folder / f"{key}.png")
    return {"mixed": mixed_lines(seg), "local": local, "boxes": boxes}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("page", type=Path)
    ap.add_argument("--private", type=Path, help="new local folder outside the repo")
    args = ap.parse_args()
    print(json.dumps(build(read(args.page), args.private), indent=2))
