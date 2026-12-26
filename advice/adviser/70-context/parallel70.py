"""Compare a displaced heading with the outline in a bibliographic cue. No output images."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "14-reread"), str(ROOT / "src")]
from geometry import from_original
from segment import segment_page

LEFT = (42, 20, 0)
RIGHT = (51, 16, 0)
WORD = "erwähnung"


def box(mask):
    y, x = np.nonzero(mask)
    if not len(y):
        raise ValueError("empty ink")
    return mask[y.min() : y.max() + 1, x.min() : x.max() + 1]


def sample():
    cv2.setNumThreads(1)
    records = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    }
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    with (ROOT / "transcription/occurrences.tsv").open() as file:
        entries = list(csv.DictReader(file, delimiter="\t"))
    data = {}
    for p, n in [(42, 88), (51, 89)]:
        seg = segment_page(from_original(records[p]))
        page = {}
        for row in entries:
            if int(row["page"]) != p or not row["norm"].isalpha():
                continue
            assert row["alignment"] in ("hand", "hand~")
            r, i = int(row["line"]), int(row["word"])
            line = seg["lines"][r]
            assert pin[f"{p:03}"]["rows"][r] == [line.x0, line.y0, line.x1, line.y1]
            lo, _, hi, _ = map(int, row["bbox"].split(","))
            mask = np.isin(seg["lab"][line.y0 : line.y1, lo:hi], line.cc)
            k = p, r, i
            assert k not in page
            page[k] = (row["norm"], box(mask))
        assert len(page) == n
        data[p] = page
    return data


def descriptor(ink, clip):
    if clip:
        ink = box(ink[:, : ink.shape[0]])
    grid = cv2.resize(ink.astype(np.float32), (48, 48), interpolation=cv2.INTER_AREA)
    grid = cv2.GaussianBlur(grid, (0, 0), 2, borderType=cv2.BORDER_CONSTANT).astype(
        np.float64
    )
    return grid / np.linalg.norm(grid)


def compare(data, clip, query, flip=False):
    other = LEFT if query == RIGHT else RIGHT
    src, dst = data[query[0]], data[other[0]]
    assert src[query][0] == dst[other][0] == WORD
    basis = {
        k: descriptor(ink, clip and k == RIGHT)
        for page in (src, dst)
        for k, (_, ink) in page.items()
    }

    def scores(k):
        x = basis[k][:, ::-1] if flip else basis[k]
        return {j: float((x * basis[j]).sum()) for j in dst}

    v = scores(query)
    s = v[other]
    assert all(np.isfinite(x) for x in v.values())
    # Charge a tie against the query.
    score = {
        "competitors_including_target": len(v),
        "rank": sum(x >= s for x in v.values()),
        "similarity": round(s, 6),
        "best": round(max(v.values()), 6),
    }
    shared = ({w for w, _ in src.values()} & {w for w, _ in dst.values()}) - {WORD}
    ctl = Counter(types=len(shared))
    for k, (w, _) in src.items():
        if w not in shared:
            continue
        sim = scores(k)
        best = max(x for j, x in sim.items() if dst[j][0] == w)
        rank = 1 + sum(x >= best for j, x in sim.items() if dst[j][0] != w)
        ctl.update(queries=1, first=int(rank == 1), top10=int(rank <= 10))
    return {**score, "other_words": dict(ctl)}


def report():
    data = sample()
    return {
        "sizes_hw": {str(q[0]): list(data[q[0]][q][1].shape) for q in [LEFT, RIGHT]},
        **{
            f"from_{q[0]}": {
                k: compare(data, c, q, f)
                for k, c, f in [
                    ("full", False, False),
                    ("left_square", True, False),
                    ("flipped_square", True, True),
                ]
            }
            for q in [LEFT, RIGHT]
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
