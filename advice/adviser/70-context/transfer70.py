"""Apply the fixed underline flag to the remaining public development pages."""

import argparse
import csv
import json
import re
import warnings
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

from panel70 import RESERVED, ROOT, load
from parallel70 import box, from_original, segment_page
from underline70 import extent


def jobs():
    records = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    }
    pins = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    pages = {r.page for r in load()[0]} - {42, 51, 87}
    assert not pages & RESERVED and len(pages) == 67
    bypage = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            p = int(r["page"])
            if (
                p in pages
                and r["norm"].isalpha()
                and r["alignment"] in ("hand", "hand~")
            ):
                lo, _, hi, _ = map(int, r["bbox"].split(","))
                bypage[p].append((int(r["line"]), int(r["word"]), lo, hi))
    assert pages == bypage.keys()
    return [(records[p], pins[f"{p:03}"]["rows"], bypage[p]) for p in sorted(pages)]


def detect(job):
    rec, pin, crops = job
    cv2.setNumThreads(1)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("once", RuntimeWarning)
        seg = segment_page(from_original(rec))
    for warning in seen:
        if not (
            warning.category == RuntimeWarning
            and "invalid value encountered in scalar divide" in str(warning.message)
        ):
            raise warning.category(warning.message)
    results = []
    for r, i, x, u in crops:
        line = seg["lines"][r]
        if pin[r] != [line.x0, line.y0, line.x1, line.y1]:
            raise ValueError(f"changed row {rec['page']}.{r}")
        mask = np.isin(seg["lab"][line.y0 : line.y1, x:u], line.cc)
        if not mask.any():
            results.append((r, i, "empty"))
            continue
        ink = box(mask)
        status = "ordinary"
        if ink.shape[1] > 3 * ink.shape[0]:
            status = "wide" if extent(ink, False) is ink else "flag"
        results.append((r, i, status))
    return rec["page"], results, bool(seen)


def labels(text):
    result = {}
    label = None
    for line in text.splitlines():
        if line.startswith("## "):
            label = None
        start = re.match(r"^- \*\*l(\d+)!?\*\*\s*(.*)$", line)
        if start:
            label = int(start[1])
            assert label not in result
            prose = re.sub(r"\$[^$]*\$", "", start[2])
            result[label] = {
                "emphasis": bool(re.search(r"(?<!\w)_[^_]+_(?!\w)", prose)),
                "note": False,
            }
        elif label is not None and "<sub>note:" in line and "underlin" in line.lower():
            result[label]["note"] = True
    return result


def report(workers):
    with ProcessPoolExecutor(max_workers=workers) as pool:
        measured = list(pool.map(detect, jobs()))
    groups = defaultdict(set)
    label_sets = defaultdict(set)
    words = empty = warnings_count = 0
    hits = []
    for p, items, warned in measured:
        warnings_count += warned
        refs = labels((ROOT / f"edition/pages/p{p:03}.md").read_text())
        for r, i, status in items:
            words += 1
            k = p, r
            groups["all"].add(k)
            if status == "empty":
                empty += 1
            else:
                groups["measurable"].add(k)
            if status in ("wide", "flag"):
                groups["wide"].add(k)
            if status == "flag":
                groups["flag"].add(k)
                hits.append([p, r, i])
            for col in ("note", "emphasis"):
                if refs[r][col]:
                    label_sets[col].add(k)
                    label_sets["either"].add(k)
    assert words == 3456 and len(groups["all"]) == 563
    return {
        "pages": len(measured),
        "boxes": words,
        "empty_boxes": empty,
        "pages_with_warning": warnings_count,
        "hits": hits,
        "groups": {
            g: {
                "rows": len(s),
                "pages": len({p for p, r in s}),
                **{k: len(s & v) for k, v in label_sets.items()},
            }
            for g, s in groups.items()
        },
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--jobs", type=int, default=2)
    print(json.dumps(report(ap.parse_args().jobs), indent=2, sort_keys=True))
