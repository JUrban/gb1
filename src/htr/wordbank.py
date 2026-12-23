"""Word-level crops of the manuscript from CTC forced alignment.

For every aligned line the transcription is force-aligned to the frames of the
recogniser; the cut between two consecutive tokens is placed at the column of
least ink between the last emission of one and the first emission of the next.
Result: one crop per written token (word with attached punctuation, or a
formula region), with a stable id  Hs973-212_pNNN_lLL_wKK.

Uses: (1) the project's outline lexicon (HANDOFF §5.5: repeated Bernays outlines),
(2) cut-and-paste synthetic lines in Bernays's own hand, (3) per-word evidence.

  python src/htr/wordbank.py --model models/X/best.pt [--pages train|all] [--out data/wordbank]
"""
from __future__ import annotations

import argparse, json, os, sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autoalign import line_logprobs, load_model  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES, bernays_items  # noqa: E402
from htr.forced import word_spans  # noqa: E402

ROOT = "/project"
PX_PER_FRAME = 2
FORMULA = "¤"


def cut_columns(img: np.ndarray, spans, px=PX_PER_FRAME):
    """Column boundaries between consecutive tokens: least-ink column between their emissions."""
    W = img.shape[1]
    prof = cv2.GaussianBlur((img.astype(np.float32) / 255.0).sum(0).reshape(1, -1), (0, 0), 2.0).ravel()
    cuts = [0]
    for a, b in zip(spans, spans[1:]):
        lo = min(W - 1, max(0, int(a["f1"] * px) - 2))
        hi = min(W - 1, max(lo + 1, int(b["f0"] * px) + 2))
        seg = prof[lo:hi + 1]
        # prefer a real gap; among minima take the one closest to the middle
        m = seg.min()
        cand = np.nonzero(seg <= m + 0.15)[0]
        # a formula is one placeholder symbol whose emission can lie anywhere inside it,
        # so next to a formula the cut is the gap nearest to the word, not the middle one
        fa, fb = a["tok"].startswith(FORMULA), b["tok"].startswith(FORMULA)
        target = 0 if (fb and not fa) else (hi - lo) if (fa and not fb) else (hi - lo) / 2
        cuts.append(lo + int(cand[np.argmin(np.abs(cand - target))]))
    cuts.append(W)
    return cuts


def build(model_path, pages="train", out=f"{ROOT}/data/wordbank", auto_dir="align_auto", auto_min_score=-6.0, model=None):
    model = model or load_model(model_path)
    items = bernays_items(auto_dir=auto_dir, auto_min_score=auto_min_score, include_formula_only=False)
    if pages == "train":
        items = [it for it in items if it["page"] not in DEV_PAGES + TEST_PAGES]
    os.makedirs(f"{out}/img", exist_ok=True)
    lps = line_logprobs(model, [it["img"] for it in items])
    recs = []
    for it, lp in zip(items, lps):
        lp = lp.cpu().numpy()
        spans, score = word_spans(lp, it["text"])
        if spans is None:
            continue
        img = cv2.imread(it["img"], 0)
        cuts = cut_columns(img, spans)
        for k, sp in enumerate(spans):
            x0, x1 = cuts[k], cuts[k + 1]
            crop = img[:, x0:x1]
            cols = np.nonzero(crop.max(0) > 40)[0]
            if len(cols) == 0:
                continue
            x0, x1 = x0 + max(0, cols[0] - 3), x0 + min(crop.shape[1], cols[-1] + 4)
            wid = f"Hs973-212_p{it['page']:03d}_l{it['line']:02d}_w{k:02d}"
            cv2.imwrite(f"{out}/img/{wid}.png", img[:, x0:x1])
            recs.append(dict(id=wid, tok=sp["tok"], page=it["page"], line=it["line"], k=k, x0=int(x0), x1=int(x1),
                             logp_char=round(sp["logp"] / max(1, len(sp["tok"])), 3), n_frames=sp["f1"] - sp["f0"],
                             auto=bool(it.get("auto")), approx=bool(it["approx"])))
    with open(f"{out}/index.jsonl", "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("tokens", len(recs), "lines", len(items))
    return recs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--pages", default="train")
    ap.add_argument("--out", default=f"{ROOT}/data/wordbank")
    args = ap.parse_args()
    build(args.model, args.pages, args.out)
