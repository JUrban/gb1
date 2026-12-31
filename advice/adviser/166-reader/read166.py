"""Isolated readers. The first two sets of 11 arrays are examples in label order."""

import hashlib
import json
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

PASS = 0
LABELS = tuple(map(str, range(1, 12)))
BANK = 2 * len(LABELS)


def descriptor(im, keep):
    """Four by four cells with nine unsigned gradient bins and 2x2 block normalization."""
    if keep:
        pad = []
        for dim in im.shape:
            d = max(im.shape) - dim
            pad.append((d // 2, d - d // 2))
        im = np.pad(im, pad)
    tile = cv2.resize(im.astype(float) / 255, (24, 24), interpolation=cv2.INTER_AREA)
    blur = cv2.GaussianBlur(np.pad(tile, 4), (5, 5), 0.9)
    dx = cv2.Sobel(blur, cv2.CV_64F, 1, 0)
    dy = cv2.Sobel(blur, cv2.CV_64F, 0, 1)
    direction = np.arctan2(dy, dx) * 9 / np.pi
    lower = np.floor(direction)
    frac = direction - lower
    cells = np.arange(4).repeat(8)
    slot = 9 * (4 * cells[:, None] + cells)
    hist = np.zeros(4 * 4 * 9)
    mag = np.hypot(dx, dy)
    for i, w in ((0, 1 - frac), (1, frac)):
        idx = slot + ((lower.astype(int) + i) % 9)
        hist += np.bincount(idx.ravel(), (mag * w).ravel(), minlength=hist.size)
    hist = hist.reshape(4, 4, 9)
    blocks = np.stack(
        [hist[i : i + 2, j : j + 2].ravel() for i in range(3) for j in range(3)]
    )
    blocks /= np.sqrt((blocks**2).sum(axis=1, keepdims=True) + 1e-8)
    return blocks.ravel() / np.linalg.norm(blocks)


def vector(mask):
    return np.concatenate([descriptor(mask, k) for k in (False, True)]) / np.sqrt(2)


def nearest(gallery, v):
    scores = gallery @ v
    choices = np.flatnonzero(scores >= scores.max() - 1e-10)
    return int(choices[0]) + 1 if len(choices) == 1 else PASS


@lru_cache(maxsize=512)
def ocr(png):
    p = subprocess.run(
        [
            "tesseract",
            "stdin",
            "stdout",
            "-l",
            "eng",
            "--psm",
            "8",
            "-c",
            "tessedit_char_whitelist=0123456789",
        ],
        input=png,
        capture_output=True,
        check=True,
        timeout=60,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},
    )
    raw = p.stdout.decode().strip()
    return int(raw) if raw in LABELS else PASS


def word(im):
    h, w = im.shape
    a = cv2.resize(255 - im, (round(96 * w / h), 96), interpolation=cv2.INTER_LINEAR)
    ok, data = cv2.imencode(".png", np.pad(a, 24, constant_values=255))
    if not ok:
        raise ValueError("cannot encode word")
    return data.tobytes()


def read(cards):
    galleries = np.stack([vector(im) for im in cards[:BANK]]).reshape(
        2, len(LABELS), -1
    )
    for im in cards[BANK:]:
        v = vector(im)
        yield [nearest(g, v) for g in galleries] + [ocr(word(im))]


def digest(cards):
    h = hashlib.sha256()
    for im in cards:
        if im.ndim != 2 or im.dtype != np.uint8 or not im.any():
            raise ValueError("invalid card")
        h.update(np.asarray(im.shape, dtype="<u4").tobytes())
        h.update(im.tobytes())
    return h.hexdigest()


def run(folder):
    cv2.setNumThreads(1)
    with np.load(folder / "cards.npz", allow_pickle=False) as z:
        cards = [z[k] for k in z.files]
    payload = {"inputs": digest(cards), "answers": list(read(cards))}
    blob = json.dumps(payload, separators=(",", ":")).encode()
    print("input", payload["inputs"], "response", hashlib.sha256(blob).hexdigest())
    result = folder / "calls.json"
    if result.exists():
        if blob != result.read_bytes():
            raise ValueError("replay differs")
    else:
        result.write_bytes(blob)


if __name__ == "__main__":
    os.umask(0o077)
    run(Path(sys.argv[1]))
