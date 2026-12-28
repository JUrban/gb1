"""Aggregate endpoint visibility in the original 1927 H90 recognizer strips."""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from optics103 import Page, nearest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "102-anchors"))
import scan102 as archive  # noqa: E402


def bounds():
    bands = {}
    for part in (archive.H90 / "rows.md").read_text().split("## ")[1:]:
        key = part.splitlines()[0]
        found = re.findall(
            r"row's own ink lies between about y = (\d+) and y = (\d+)", part
        )
        if len(found) != 1 or key in bands:
            raise ValueError("expected one band per site")
        bands[key] = tuple(map(int, found[0]))
    return bands


def points(box, margin=0):
    if box is None:
        raise ValueError("missing coordinate")
    a, b = archive.ends(box)
    return [(x - margin, y - margin) for x, y in dict.fromkeys([a[:2], b[:2]])]


def summarize(reports):
    """Reports are lists of endpoint interventions. One or two reports per site."""
    tally = Counter(sites=1, reports=len(reports))
    for report in reports:
        for q in report:
            tally.update(endpoints=1)
            tally["owner_" + q["owner"]] += 1
            for k in ("inside", "full", "hit", "disk", "adjacent", "adjacent_box"):
                tally[k] += int(q[k])
            for k in ("raw_hit", "filtered", "other_strip"):
                tally[k] += int(q[k])
            tally["filtered_miss"] += int(q["filtered"] and not q["hit"])
            tally["hit_but_raw_missed"] += int(q["hit"] and not q["raw_hit"])
            if not q["hit"]:
                reason = q["stage"] if q["owner"] == "requested" else q["owner"]
                tally["miss_" + reason] += 1
                tally["miss_in_adjacent"] += int(q["adjacent"])
                tally["miss_disk_hits"] += int(q["disk"])
        tally["reports_all"] += int(all(q["hit"] for q in report))
    probes = [q for r in reports for q in r]
    for k in ("hit", "disk", "inside", "full", "raw_hit"):
        tally["sites_all_" + k] += int(all(q[k] for q in probes))
    tally["sites_miss_in_adjacent"] += int(
        any(q["adjacent"] and not q["hit"] for q in probes)
    )
    tally["reports_miss_in_adjacent"] += sum(
        any(q["adjacent"] and not q["hit"] for q in r) for r in reports
    )
    tally["sites_no_hit"] += int(not any(q["hit"] for q in probes))
    return tally


def check_shifts(page, index, boxes, margin):
    """Exploratory. Are the three assignments to other rows sensitive to pointing error?"""
    other = []
    totals = Counter()
    for box in boxes:
        for pos, (x, y) in enumerate(points(box, margin)):
            label, _, _ = nearest(page.seg, x, y)
            owner = page.owner.get(label)
            if owner is None or owner == index:
                continue
            other.append((pos, label, owner))
            for dx in (-10, 0, 10):
                for dy in (-10, 0, 10):
                    if dx == dy == 0:
                        continue
                    k, pixels, _ = nearest(page.seg, x + dx, y + dy)
                    totals.update(
                        shifted=1,
                        shift_same_component=int(label == k),
                        shift_same_row=int(page.owner.get(k) == owner),
                        shift_owner_hit=int(page.strip(owner).remove(*pixels).hit),
                        shift_requested_hit=int(page.strip(index).remove(*pixels).hit),
                    )
    if len(other) == 2:
        totals.update(
            both_other=1,
            same_end=int(other[0][0] == other[1][0]),
            same_component=int(other[0][1] == other[1][1]),
            same_owner=int(other[0][2] == other[1][2]),
        )
    return totals


def job(item):
    cv2.setNumThreads(1)
    photo, queries = item
    margin = archive.marks.M
    rgb = archive.wide(photo)
    page = Page(np.ascontiguousarray(rgb[margin:-margin, margin:-margin]))
    answers = {}
    for name, index, band, boxes in queries:
        if (
            not 0 <= index < len(page.rows)
            or (page.rows[index].y0 + margin, page.rows[index].y1 + margin) != band
        ):
            answers[name] = Counter(unavailable=1)
            continue
        answers[name] = summarize(
            [[page.probe(index, x, y) for x, y in points(box, margin)] for box in boxes]
        )
        if answers[name]["owner_elsewhere"]:
            answers[name].update(check_shifts(page, index, boxes, margin))
    return answers


def hand():
    records = json.loads((archive.prev.LOC / "truth_p122_p123.json").read_text())
    if len(records) != 39 or {t["page"] for t in records} != {"p122", "p123"}:
        raise ValueError("development panel changed")
    result = defaultdict(Counter)
    expected = json.loads((archive.ROOT / "annotations/row_boxes.json").read_text())[
        "pages"
    ]
    for p in (122, 123):
        page = Page(archive.prev.camera(p))
        if [[row.x0, row.y0, row.x1, row.y1] for row in page.rows] != expected[str(p)][
            "rows"
        ]:
            raise ValueError("segmentation differs from published rectangles")
        for t in records:
            if t["page"] == f"p{p}":
                counts = summarize([[page.probe(t["row"], t["x"], t["y"])]])
                result["hand"].update(counts)
                result[f"hand_{p}"].update(counts)
        if p == 122:
            for row, x, y in other_points():
                result["other_122"].update(summarize([[page.probe(row, x, y)]]))
    return result


def other_points():
    """H72 supplementary panel. Exclude the examples shared with the struck block."""
    folder = archive.ROOT / "annotations/letter_check/p122_r286"
    points = set()
    for label in ("A", "B"):
        data = json.loads((folder / f"spec_{label}.json").read_text())
        if data["page"] != "p122" or data["origin"] != [0, 0]:
            raise ValueError("unexpected coordinates")
        points.update(
            (r["row"], r["u"], r["v"]) for r in data["places"] if r["use"] == "asked"
        )
    if len(points) != 26 or any(row >= 11 for row, _, _ in points):
        raise ValueError("wrong supplementary panel")
    return sorted(points)


def measure(workers):
    archive.verify(archive.H90)
    bands = bounds()
    tasks = defaultdict(list)
    kinds = {}
    for row, _, boxes in archive.packet_rows():
        name = row["name"]
        tasks[row["photo side"]].append((name, int(row["row"]), bands[name], boxes))
        kinds[name] = {
            "asked": "real",
            archive.EMPTY: "empty",
            archive.FORMULA: "formula",
        }[row["kind"]]
    if set(kinds) != set(bands) or len(tasks) != 30:
        raise ValueError("different site list")
    with ProcessPoolExecutor(max_workers=workers) as run:
        data = {
            k: v
            for batch in run.map(job, sorted(tasks.items()))
            for k, v in batch.items()
        }
    if set(data) != set(kinds):
        raise ValueError("not all sites processed")
    return data, kinds


def groups(data, kinds):
    # Join H91 outcomes only after the pixel tests. Never output individual records.
    archive.verify(archive.H91)
    marks = {
        m["name"]: m
        for m in json.loads((archive.H91 / "outcome.json").read_text())["marks"]
    }
    if {k for k in data if kinds[k] == "real"} != set(marks) or len(marks) != 28:
        raise ValueError("bad join to H91")
    out = defaultdict(Counter)
    for k, scores in data.items():
        out[kinds[k]].update(scores)
        if kinds[k] != "real":
            continue
        m = marks[k]
        out[m["decision"]].update(scores)
        if m["decision"] == "the mark stays":
            answer = m["argument"]["opus"]["answer"].strip().lower()
            if (
                answer != "nothing"
                and not answer.startswith("not determined")
                and m["blind"] == "printed as doubtful"
            ):
                out["competing_formulas"].update(scores)
            if answer != "nothing":
                out[
                    "open_unsure"
                    if answer.startswith("not determined")
                    else "open_formula"
                ].update(scores)
        if (
            m["decision"] == "the mark stays"
            and m["argument"]["opus"]["answer"] == "nothing"
        ):
            out["open_nothing"].update(scores)
            typed = all(
                r["answer"].strip().lower() not in {"nothing", "cannot read"}
                for r in m["answers"].values()
            )
            out["both_typed" if typed else "other_open_nothing"].update(scores)
    for key, n in (
        ("open_nothing", 8),
        ("both_typed", 5),
        ("formula", 8),
        ("empty", 6),
    ):
        if out[key]["sites"] + out[key]["unavailable"] != n:
            raise ValueError("unexpected cohort")
    return out


def audit(workers=3):
    cv2.setNumThreads(1)
    centres = hand()
    return dict(**centres, **groups(*measure(workers)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workers", type=int, default=3)
    print(json.dumps(audit(p.parse_args().workers), sort_keys=True, indent=2))
