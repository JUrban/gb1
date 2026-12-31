"""Count digits on isolated ink masks. No page or reading context."""

import os
import subprocess
from functools import lru_cache

import cv2
import numpy as np
from sklearn.datasets import load_digits
from sklearn.ensemble import ExtraTreesClassifier

SEED = 162


def crop(a):
    i, j = np.nonzero(a)
    return a[i.min() : i.max() + 1, j.min() : j.max() + 1]


def render(digits, rng):
    """Set a single numeral or overlap two by up to a quarter of a digit."""
    parts = []
    for patch in digits:
        h, w = patch.shape
        height = int(rng.integers(28, 37))
        width = max(3, round(w * height / h * rng.uniform(0.75, 1.25)))
        a = cv2.resize(patch, (width, height), interpolation=cv2.INTER_LINEAR)
        parts.append((a >= 128).astype(np.uint8) * 255)
    if len(parts) == 1:
        return crop(parts[0])
    a, b = parts
    gap = round(rng.uniform(-0.25, 0.25) * min(a.shape[1], b.shape[1]))
    start = a.shape[1] + gap
    combined = np.zeros((42, start + b.shape[1]), np.uint8)
    combined[: a.shape[0], : a.shape[1]] = a
    top = int(rng.integers(0, 7))
    section = combined[top : top + b.shape[0], start:]
    np.maximum(section, b, out=section)
    return crop(combined)


def describe(a):
    img = cv2.resize(a, (16, 16), interpolation=cv2.INTER_AREA).astype(float) / 255
    feats = [[a.shape[1] / a.shape[0]], img.ravel()]
    for mat in (img, img.T):
        mask = mat >= 0.5
        runs = mask[:, 0].astype(int) + (mask[:, 1:] & ~mask[:, :-1]).sum(axis=1)
        feats.extend([mat.sum(axis=1), runs])
    return np.concatenate(feats)


def fit(bank, n=2500):
    rng = np.random.default_rng(SEED)
    labels = np.tile([1, 2], n)
    examples = []
    for size in labels:
        ids = rng.integers(len(bank), size=size)
        examples.append(describe(render([bank[i] for i in ids], rng)))
    return ExtraTreesClassifier(
        n_estimators=128, min_samples_leaf=2, n_jobs=1, random_state=SEED
    ).fit(examples, labels)


def models(singles):
    if len(singles) != 9:
        raise ValueError("need nine exemplars")
    modern = [crop((a >= 8).astype(np.uint8) * 255) for a in load_digits().images]
    return {"nine": fit(singles), "modern": fit(modern)}


@lru_cache(maxsize=1024)
def ocr(png):
    proc = subprocess.run(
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
    raw = proc.stdout.decode().strip()
    return len(raw) if raw.isdigit() and len(raw) <= 2 else 0


def word(a):
    h, w = a.shape
    glyph = cv2.resize(255 - a, (round(96 * w / h), 96), interpolation=cv2.INTER_LINEAR)
    ok, data = cv2.imencode(".png", np.pad(glyph, 24, constant_values=255))
    if not ok:
        raise ValueError("invalid mask")
    return data.tobytes()


def predict(masks, models, threshold):
    features = np.stack([describe(a) for a in masks])
    result = {"width": 1 + (features[:, 0] >= threshold).astype(int)}
    for name, model in models.items():
        result[name] = model.predict(features)
    result["ocr"] = np.array([ocr(word(a)) for a in masks])
    return result
