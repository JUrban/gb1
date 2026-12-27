"""H84. Hand locations within study 50 strips. No derived images written."""

import json
import sys
from pathlib import Path

import cv2

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "57-strokes"))
from ink57 import compare as compare  # noqa: E402
from ink57 import features as features  # noqa: E402
from ink57 import from_original  # noqa: E402
from ink57 import threshold as threshold  # noqa: E402

# Groups in the order (page, first row, last row, x0, y0, signs).
# Rectangles relative to the unscaled strip, exclusive ends.
# A = Fraktur A, a = Latin a, w = the shorthand word "auch".
TRAIN = [
    (
        67,
        13,
        14,
        0,
        1598,
        {
            "13A1": (826, 40, 919, 122),
            "13a": (936, 74, 975, 119),
            "13A2": (1570, 92, 1637, 166),
            "14A": (1221, 219, 1305, 306),
            "14a": (1310, 254, 1344, 306),
        },
    ),
    (
        67,
        16,
        16,
        565,
        2003,
        {
            "16A1": (34, 42, 130, 127),
            "16a": (152, 71, 189, 119),
            "16A2": (783, 62, 852, 138),
        },
    ),
    (68, 7, 7, 1122, 1066, {"07w": (185, 24, 286, 110)}),
    (63, 21, 21, 285, 2641, {"21w": (972, 62, 1049, 138)}),
    (72, 8, 8, 299, 781, {"08w": (1350, 57, 1471, 162)}),
    (61, 19, 19, 278, 2080, {"19w": (622, 61, 717, 165)}),
    (57, 6, 6, 305, 816, {"06w": (245, 52, 347, 168)}),
    (53, 6, 6, 172, 657, {"06w": (694, 22, 799, 129)}),
]
CHECK = [
    (67, 5, 5, 492, 448, {"05a1": (403, 67, 442, 111), "05a2": (1266, 84, 1333, 140)}),
    (
        67,
        9,
        9,
        207,
        1025,
        {
            "09A1": (657, 30, 723, 104),
            "09A2": (1159, 54, 1236, 119),
            "09A3": (1446, 54, 1526, 131),
            "09a": (1540, 85, 1576, 128),
        },
    ),
    (
        67,
        11,
        11,
        209,
        1321,
        {
            "11A1": (472, 33, 564, 112),
            "11a1": (581, 68, 615, 108),
            "11A2": (975, 41, 1079, 124),
            "11A3": (1551, 81, 1618, 145),
            "11a2": (1619, 109, 1647, 151),
        },
    ),
    (66, 3, 4, 172, 86, {"03w": (1553, 25, 1629, 111)}),
    (66, 12, 12, 349, 1217, {"12w": (927, 42, 1037, 131)}),
]
QUERY = [
    (67, 0, 3, 174, 24, {"01L": (1276, 169, 1363, 248), "01R": (1391, 154, 1484, 248)})
]
POINTS = {"67.01L": (1495, 230), "67.01R": (1620, 240)}


def places():
    for role, group in (("ref", TRAIN), ("check", CHECK), ("query", QUERY)):
        for p, _, _, x, y, rects in group:
            for name, (a, b, c, d) in rects.items():
                yield (
                    f"{p}.{name}",
                    role,
                    name[2] if role != "query" else "?",
                    p,
                    (a + x, b + y, c + x, d + y),
                )


def pages():
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    wanted = {p for _, _, _, p, _ in places()}
    if wanted & {25, 45, 64, 85, 91, 113}:
        raise ValueError("reserved")
    return {
        r["page"]: cv2.cvtColor(from_original(r), cv2.COLOR_RGB2GRAY)
        for r in manifest
        if r["page"] in wanted
    }


def samples(images, pad=0):
    return {
        k: images[p][b - pad : d + pad, a - pad : c + pad]
        for k, _, _, p, (a, b, c, d) in places()
    }
