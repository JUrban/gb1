"""Track the effect of original stroke pixels through the actual row renderer."""

import sys
from dataclasses import dataclass
from pathlib import Path
from types import FunctionType

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
import lines  # noqa: E402
from ink import ink_mask  # noqa: E402
from segment import components  # noqa: E402


class RecordWarp:
    """Capture exact inputs to the worker's affine map, before its parameters are rounded."""

    def __init__(self):
        self.source = None

    def __getattr__(self, name):
        return getattr(cv2, name)

    def warpAffine(self, source, *args, **kwargs):
        if self.source is not None:
            raise ValueError("unexpected second warp")
        self.source, self.args, self.kwargs = source, args, kwargs
        return self.apply(source)

    def apply(self, source):
        return cv2.warpAffine(source, *self.args, **self.kwargs)


def byte_image(x):
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


@dataclass(frozen=True)
class Effect:
    full: int = 0
    band: int = 0
    strip: int = 0

    @property
    def hit(self):
        return self.strip >= 5

    @property
    def stage(self):
        if self.full < 5:
            return "weak_or_masked"
        if self.band < 5:
            return "vertical_crop"
        if not self.hit:
            return "horizontal_crop"
        return "hit"


class FixedStrip:
    def __init__(self, seg, row):
        line = seg["lines"][row]
        self.warp = RecordWarp()
        render = lines.line_image
        # Isolate the recorder in a private function namespace. No source edits.
        copy = FunctionType(
            render.__code__,
            dict(render.__globals__, cv2=self.warp),
            argdefs=render.__defaults__,
        )
        image, geo = copy(seg, line)
        reference, other = render(seg, line)
        if geo != other or not np.array_equal(image, reference):
            raise ValueError("intercepted renderer changed the strip")
        self.active = image is not None
        if not self.active:
            return
        self.x, self.y = geo["x0"], geo["y0"]
        self.width = image.shape[1]
        self.c0 = geo["c0"]
        self.orig = byte_image(self.warp.apply(self.warp.source))
        self.top = max(0, geo["top"])
        self.bottom = min(self.orig.shape[0], geo["top"] + lines.LINE_H)
        recovered = np.zeros_like(image)
        offset = self.top - geo["top"]
        recovered[offset : offset + self.bottom - self.top] = self.crop(self.orig)
        if not np.array_equal(recovered, reference):
            raise ValueError("strip does not reproduce byte for byte")

    def crop(self, warped):
        return warped[self.top : self.bottom, self.c0 : self.c0 + self.width]

    def remove(self, ys, xs):
        """Erase ink in source coordinates. Keep warp, ink centre and both trims fixed."""
        if not self.active:
            return Effect()
        y, x = ys - self.y, xs - self.x
        src = self.warp.source
        valid = (x >= 0) & (y >= 0) & (x < src.shape[1]) & (y < src.shape[0])
        y, x = y[valid], x[valid]
        if not np.any(src[y, x]):
            return Effect()
        changed = src.copy()
        changed[y, x] = 0
        diff = self.orig.astype(np.int16) - byte_image(self.warp.apply(changed))
        reduced = diff >= 16
        return Effect(
            int(reduced.sum()),
            int(reduced[self.top : self.bottom].sum()),
            int(self.crop(reduced).sum()),
        )


def disk(shape, x, y, r=30):
    """Page coordinates in a Euclidean disk, clipped to the original page."""
    h, w = shape
    a, b = max(0, x - r), max(0, y - r)
    u, v = min(w, x + r + 1), min(h, y + r + 1)
    if a >= u or b >= v:
        return np.array([], dtype=int), np.array([], dtype=int)
    yy, xx = np.ogrid[b:v, a:u]
    dy, dx = np.nonzero((xx - x) ** 2 + (yy - y) ** 2 <= r**2)
    return dy + b, dx + a


def nearest(seg, x, y, r=30, min_area=30):
    """Nearest substantial component inside the disk, breaking ties in raster order."""
    ys, xs = disk(seg["lab"].shape, x, y, r)
    ids = seg["lab"][ys, xs]
    valid = (ids > 0) & (seg["stats"][ids, 4] >= min_area)
    if not np.any(valid):
        return None, (ys[:0], xs[:0]), (ys, xs)
    d = (xs[valid] - x) ** 2 + (ys[valid] - y) ** 2
    label = int(ids[valid][np.argmin(d)])
    take = ids == label
    return label, (ys[take], xs[take]), (ys, xs)


def inside(line, x, y):
    return line.x0 <= x < line.x1 and line.y0 <= y < line.y1


class Page:
    def __init__(self, rgb):
        self.seg = lines.segment_page(rgb)
        # Follow-up. The closest component may have disappeared during clean_mask.
        raw, stats, _, _ = components(ink_mask(self.seg["darkness"]))
        self.raw = dict(lab=raw, stats=stats)
        self.rows = self.seg["lines"]
        self.owner = {}
        self.cache = {}
        for i, line in enumerate(self.rows):
            for label in line.cc:
                if label in self.owner:
                    raise ValueError("component assigned twice")
                self.owner[label] = i

    def strip(self, i):
        if i not in self.cache:
            self.cache[i] = FixedStrip(self.seg, i)
        return self.cache[i]

    def probe(self, i, x, y):
        label, pixels, all_pixels = nearest(self.seg, x, y)
        owner = self.owner.get(label)
        if label is None:
            status = "no_component"
        elif owner is None:
            status = "unassigned"
        else:
            status = "requested" if owner == i else "elsewhere"
        effect = self.strip(i).remove(*pixels)
        neighbours = [j for j in (i - 1, i + 1) if 0 <= j < len(self.rows)]
        adjacent = any(self.strip(j).remove(*pixels).hit for j in neighbours)
        raw_id, raw, _ = nearest(self.raw, x, y)
        filtered = raw_id is not None and not self.seg["lab"][raw].any()
        raw_hit = self.strip(i).remove(*raw).hit
        return dict(
            raw_hit=raw_hit,
            filtered=filtered,
            other_strip=owner is not None
            and owner != i
            and self.strip(owner).remove(*pixels).hit,
            owner=status,
            stage=effect.stage,
            full=effect.full >= 5,
            hit=effect.hit,
            disk=self.strip(i).remove(*all_pixels).hit,
            inside=inside(self.rows[i], x, y),
            adjacent=adjacent,
            adjacent_box=any(inside(self.rows[j], x, y) for j in neighbours),
        )
