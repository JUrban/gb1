"""Compare twos with their neighbors using one source photograph at a time."""

import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "184-equation"))
import product184 as p

e = p.e
c, m = e.c, e.s.m
ink = c.t.ink
trim = c.t.s.trim
GROUPS = ("list", "four", "inline2", "index")
METHODS = ("uniform", "40.03a", "direct", "match", "neighbor")


class Source(NamedTuple):
    mark: c.t.a.Mark
    number: str
    side: int
    crops: dict


def inventory(photos):
    """Recover the two-digit tokens in reading order before reading any image."""
    expected = []
    for (page, row), (_, line) in sorted(ink.f.rows(photos).items()):
        tokens = [n for n in re.findall(r"\d{2,}", line) if "2" in n]
        if (page, row) == (47, 3) and tokens == ["256"]:
            continue
        if (page, row) == (83, 9) and tokens[-1:] == ["22"]:
            tokens.pop()  # cropped at the right edge in 162
        expected.extend((page, row, n) for n in tokens)
    refs = (HERE / "references.tsv").read_text().splitlines()[1:]
    matrix = (HERE.parent / "162-count/matrix.tsv").read_text().splitlines()
    boxes = []
    for line in refs + matrix:
        page, row, num, *box = line.split()
        if len(num) == 2 and "2" in num:
            boxes.append((int(page), int(row), num, tuple(map(int, box))))
    if expected != [x[:3] for x in boxes] or len(boxes) != 23:
        raise ValueError("check source labels and cropping exclusions")
    return boxes


def crop(mask):
    """Study 174 filters small components *within* each cut, then trims."""
    h, w = mask.shape
    pad = max(h, w)
    return c.t.s.views(np.pad(mask, pad), (pad, pad, pad + w, pad + h), (0, 0))[0][1]


def split(mask):
    """Keep the same outer box while moving the vertical cut."""
    width = mask.shape[1]
    counts = np.count_nonzero(mask, axis=0)
    cut = min(
        (x for x in range(width) if 35 * width <= 100 * x <= 65 * width),
        key=lambda x: (counts[x], abs(2 * x - width), x),
    )
    views = {}
    for delta in (0, -2, 2):
        x = cut + delta
        views[delta] = crop(mask[:, :x]), crop(mask[:, x:])
    _, labels, stats, centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    sizes = stats[1:, cv2.CC_STAT_AREA]
    keep = 1 + np.flatnonzero(10 * sizes >= sizes.max())
    if len(keep) == 2:
        views["parts"] = tuple(
            trim(mask * (labels == k))
            for k in sorted(keep, key=lambda k: centers[k, 0])
        )
    return cut, views


def sources(photos):
    boxes = inventory(photos)
    needed = {x[0] for x in boxes}
    if len({photos[n] for n in needed}) != 5:
        raise ValueError("check source photographs")
    manifest = json.loads((ink.f.ROOT / "annotations/pages_manifest.json").read_text())
    records = {r["page"]: r for r in manifest if r["page"] in needed}
    result = []
    for page in sorted(needed):
        rec = records[page]
        if rec["photo"] != photos[page]:
            raise ValueError("wrong photograph")
        mask = ink.ink_mask(ink.darkness(ink.from_original(rec)))
        for n, row, number, box in boxes:
            if page != n:
                continue
            x, y, u, v = box
            cut, views = split(mask[y:v, x:u])
            for side, d in enumerate(number):
                if d == "2":
                    bounds = (x, y, x + cut, v) if not side else (x + cut, y, u, v)
                    mark = c.t.a.Mark(n, f"{row:02}.{x}.{side}", bounds, 2)
                    result.append(Source(mark, number, side, views))
    return result


def queries(text, src):
    """All index targets are centered. Preserve 178's stride for the reader."""
    extra = [s for s in src if s.mark.page in (83, 86, 93)]
    marks = text.marks + [s.mark for s in extra]
    images = text.samples + [s.crops[0][s.side] for s in extra for _ in range(c.N)]
    groups = m.groups(text.marks)
    groups["index"] = list(range(len(text.marks), len(marks)))
    return c.Queries(marks, images), groups


def by_photo(ids):
    """Weights summing to one, dividing each photograph's vote among its marks."""
    names, inverse, counts = np.unique(ids, return_inverse=True, return_counts=True)
    return 1 / (len(names) * counts[inverse])


def held_out(photos, source, marks, groups):
    """Group × target weights. No target on the source photograph contributes."""
    weights = np.zeros((len(GROUPS), len(marks)))
    for j, name in enumerate(GROUPS):
        keep = [i for i in groups[name] if photos[marks[i].page] != photos[source]]
        if not keep:
            raise ValueError("empty group")
        weights[j, keep] = (
            by_photo([photos[marks[i].page] for i in keep])
            if name == "index"
            else 1 / len(keep)
        )
    return weights


def evaluate(data, pool, src, key, target_weights):
    refs = e.s.b.references(pool)
    twos = list(refs.values())
    own = [s.crops[key][s.side] for s in src]
    other = [s.crops[key][1 - s.side] for s in src]
    choose = p.match(own + other, twos, np.ones(len(twos), dtype=bool))
    picks, neighbors = np.split(choose, 2)
    # Reads depend on one of the eight denominators or the source itself.
    four = pool.names.index("40.p2")
    rates = m.direct(data, pool, four, twos + own).mean(0)[:, e.CENTER]
    # Aggregate targets separately for each source, then apply reference choices.
    values = np.einsum("sgq,qrk->sgrk", target_weights, rates)
    old = values[:, :, : len(twos)]
    direct = np.stack([v[:, len(twos) + i] for i, v in enumerate(values)])
    results = np.stack(
        [
            old.mean(2),
            old[:, :, list(refs).index("40.03a")],
            direct,
            np.einsum("sgrk,sr->sgk", old, picks),
            np.einsum("sgrk,sr->sgk", old, neighbors),
        ],
        axis=1,
    )
    # Two 2s in one box cannot supply an other-digit control.
    results[[s.number == "22" for s in src], -1] = np.nan
    return results, picks, neighbors


def setup():
    _, text, photos, pool = c.inputs()
    src = sources(photos)
    data, groups = queries(text, src)
    weights = np.stack([held_out(photos, s.mark.page, data.marks, groups) for s in src])
    return photos, pool, src, data, groups, weights


def paired_effect(pages, rows, keep):
    """List accuracy difference by source page, including a deletion check."""
    delta = 100 * (
        rows[:, METHODS.index("match"), 0, 0] - rows[:, METHODS.index("neighbor"), 0, 0]
    )
    if not np.isfinite(delta[keep]).all():
        raise ValueError("other digit control is undefined on 22")
    return np.array(
        [delta[keep & (pages == p)].mean() for p in sorted(set(pages[keep]))]
    )


def report(photos, pool, src, data, groups, weights):
    names = np.array(list(e.s.b.references(pool)))
    pages = np.array([s.mark.page for s in src])
    paired = np.array([s.number != "22" for s in src])
    parts = np.array(["parts" in s.crops for s in src])
    print("cases, paired, separated", len(src), paired.sum(), parts.sum())
    print("columns", *GROUPS, "outcomes right wrong skip called-4 (%)")

    def show(label, results, subset, control=False):
        w = by_photo([photos[n] for n in pages[subset]])
        means = 100 * np.einsum("s,smgk->mgk", w, results[subset])
        print(label, subset.sum())
        for name, row in zip(METHODS, means, strict=True):
            if name != "neighbor" or control:
                print(name, *["/".join(f"{z:.3f}" for z in g) for g in row])

    def contrasts(label, results, keep):
        diffs = paired_effect(pages, results, keep)
        print(label, "paired list gain by page", diffs.round(3))
        print(
            label,
            "paired list gain dropping each page",
            ((diffs.sum() - diffs) / (len(diffs) - 1)).round(3),
        )

    center, picks, others = evaluate(data, pool, src, 0, weights)
    for s, x, y in zip(src, picks, others, strict=True):
        print(
            s.mark.page,
            s.mark.name,
            s.number,
            ",".join(names[x > 0]),
            ",".join(names[y > 0]) if s.number != "22" else "-",
            "parts" in s.crops,
        )
    show("all", center, pages > 0)
    show("paired", center, paired, True)
    print("paired picks in order", *names)
    print("source counts", picks[paired].sum(0))
    print("other counts", others[paired].sum(0))
    contrasts("center", center, paired)
    for page in sorted(set(pages)):
        show(page, center, pages == page)
        show(f"{page} paired", center, (pages == page) & paired, True)
    for key in (-2, 2, "parts"):
        keep = parts if key == "parts" else pages > 0
        if key == "parts":
            show("parts baseline", center, keep)
            show("parts baseline paired", center, keep & paired, True)
            contrasts("parts baseline", center, keep & paired)
        changed, alt, control = evaluate(
            data, pool, [s for s in src if key in s.crops], key, weights[keep]
        )
        print("changed matches", key, np.any(alt != picks[keep], axis=1).sum())
        if key == "parts":
            print(
                "changed other matches",
                np.any(control != others[keep], axis=1)[paired[keep]].sum(),
            )
            for idx, a, b in zip(np.flatnonzero(keep), alt, control, strict=True):
                if not np.array_equal(a, picks[idx]) or not np.array_equal(
                    b, others[idx]
                ):
                    print(
                        "new picks",
                        pages[idx],
                        src[idx].mark.name,
                        names[a > 0],
                        names[b > 0],
                    )
        aligned = np.full_like(center, np.nan)
        aligned[keep] = changed
        show(key, aligned, keep)
        show(f"{key} paired", aligned, keep & paired, True)
        contrasts(key, aligned, keep & paired)


if __name__ == "__main__":
    report(*setup())
