#!/usr/bin/env python
"""Word crops of the 1927 lecture from the rows that scripts/align1927.py gave text to.

    scripts/bank1927.py --model models/X/last.pt [--align data/ms1927/align] [--out data/ms1927/wordbank] [--min-score -1.2]

Same cutting as src/htr/wordbank.py (forced alignment of the row's text to the recogniser's frames, cut at the column
of least ink).  The row texts come from an automatic alignment of the page transcription, so every crop is marked
`auto`; `row_score` is that alignment's score per symbol and `logp_char` the word's own.  Ids: V27_pNNN_lLL_wKK with
NNN the manuscript page number.  NOT to be used for anything that is still to be tested on the 1927 photographs."""
import argparse, json, os, sys

import cv2
import numpy as np

ROOT = "/project"
sys.path[:0] = [f"{ROOT}/src"]
from autoalign import line_logprobs, load_model      # noqa: E402
from htr.forced import word_spans                    # noqa: E402
from htr.wordbank import cut_columns                 # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True); ap.add_argument("--align", default=f"{ROOT}/data/ms1927/align")
ap.add_argument("--out", default=f"{ROOT}/data/ms1927/wordbank"); ap.add_argument("--min-score", type=float, default=-1.2)
a = ap.parse_args()
rows = []
for f in sorted(os.listdir(a.align)):
    if f.startswith("b") and f.endswith(".json"):
        j = json.load(open(f"{a.align}/{f}", encoding="utf-8"))
        rows += [dict(r, block=j["block"]) for r in j["rows"] if r["text"] and r["score"] >= a.min_score]
model = load_model(a.model)
lps = line_logprobs(model, [r["img"] for r in rows])
os.makedirs(f"{a.out}/img", exist_ok=True)
recs, lost = [], 0
for r, lp in zip(rows, lps):
    spans, score = word_spans(lp.cpu().numpy(), r["text"])
    if spans is None:
        lost += 1; continue
    img = cv2.imread(r["img"], 0)
    cuts = cut_columns(img, spans)
    for k, sp in enumerate(spans):
        x0, x1 = cuts[k], cuts[k + 1]
        cols = np.nonzero(img[:, x0:x1].max(0) > 40)[0]
        if len(cols) == 0:
            continue
        x0, x1 = x0 + max(0, cols[0] - 3), x0 + min(x1 - x0, cols[-1] + 4)
        wid = f"V27_p{r['ms_page']:03d}_l{r['line']:02d}_w{k:02d}"
        cv2.imwrite(f"{a.out}/img/{wid}.png", img[:, x0:x1])
        recs.append(dict(id=wid, tok=sp["tok"], page=r["ms_page"], line=r["line"], k=k, x0=int(x0), x1=int(x1), block=r["block"], name=r["page"],
                         logp_char=round(sp["logp"] / max(1, len(sp["tok"])), 3), n_frames=sp["f1"] - sp["f0"], row_score=r["score"], auto=True, approx=False))
with open(f"{a.out}/index.jsonl", "w", encoding="utf-8") as f:
    for r in recs:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"{len(rows)} rows (score >= {a.min_score}), {lost} without a forced alignment, {len(recs)} crops -> {a.out}")
