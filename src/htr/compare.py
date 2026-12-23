"""Compare alternative wordings of a manuscript line by their optical likelihood.

For each candidate text the recogniser's CTC log-likelihood of the whole line is computed
(all alignments of the text to the ink, no lexicon, no language model).  The difference
between two candidates is a log-likelihood ratio: how much better one wording explains the
ink than the other.  Formulas are the placeholder ¤ in both.

The test is only fair if the recogniser was not trained on the line with one of the
candidates as its label: use a model for which the page (dev/test pages, split model) or the
line (annotations/examine/lines.tsv, production model) was held out.  The script refuses
nothing but says which case applies.

    python src/htr/compare.py --model M --page 30 --line 1 \
        --text "hier würden statt der Werte 0 bis 1 die drei Werte ¤" \
        --text "hier würden statt der Werte von 0 bis 1 die drei Werte ¤"
    python src/htr/compare.py --model M --table annotations/examine/conjectures.tsv --out reports/data/conjectures.json

Table columns: page, line, label, text (several rows per line; the first row of a line is the
transcription as it stands).
"""
from __future__ import annotations

import argparse, csv, json, os, sys

import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autoalign import line_logprobs, load_model  # noqa: E402
from htr.charset import encode, normalize  # noqa: E402
from htr.evaluate import greedy_text  # noqa: E402

ROOT = "/project"


def loglik(lp: torch.Tensor, text: str) -> float:
    y = encode(normalize(text))
    T = lp.shape[0]
    if not y or len(y) > T:
        return float("-inf")
    l = F.ctc_loss(lp[:, None, :], torch.tensor([y], device=lp.device), torch.tensor([T]), torch.tensor([len(y)]),
                   blank=0, reduction="sum", zero_infinity=False)
    return float(-l)


SPLIT_DEFAULT = [25, 45, 64, 85, 91, 113, 30, 53, 89, 118]


def lineage(model_path):
    """The checkpoint and the checkpoints it was initialised from, as far as they can be found.
    A model has "not seen" a line only if none of its ancestors was trained on it: fine-tuning
    without a line does not make a network forget it."""
    out, p, seen = [], model_path, set()
    while p and p not in seen:
        seen.add(p)
        if not os.path.exists(p):
            out.append((p, None))              # ancestor no longer on disk: every model of this project used the default split
            break
        ck = torch.load(p, map_location="cpu", weights_only=False)
        out.append((p, ck))
        init = (ck.get("args") or {}).get("init")
        p = None if not init else init if os.path.isabs(init) else os.path.join(ROOT, init)
    return out


def _unseen(ck, page, line):
    if ck is None:
        return page in SPLIT_DEFAULT
    held = ck.get("heldout")
    if page in set(SPLIT_DEFAULT if held is None else held):
        return True
    return [page, line] in [list(x) for x in (ck.get("excluded_lines") or [])]


def held_out(model_path, page, line):
    chain = lineage(model_path)
    if all(_unseen(ck, page, line) for _, ck in chain):
        ck = chain[0][1]
        held = ck.get("heldout") if ck else None
        return "page held out" if page in set(SPLIT_DEFAULT if held is None else held) else "line held out"
    if _unseen(chain[0][1], page, line):
        return "SEEN by the model this one was initialised from (the likelihoods favour the training label)"
    return "IN TRAINING (the likelihoods favour the training label)"


def compare(model, model_path, page, line, texts):
    img = f"{ROOT}/data/lines/p{page:03d}/l{line:02d}.png"
    lp = line_logprobs(model, [img])[0]
    T = lp.shape[0]
    rows = [dict(text=t, loglik=round(loglik(lp, t), 2)) for t in texts]
    best = max(r["loglik"] for r in rows)
    for r in rows:
        r["per_frame"] = round(r["loglik"] / T, 4)
        r["delta"] = round(r["loglik"] - best, 2)
    return dict(page=page, line=line, frames=T, status=held_out(model_path, page, line), raw_reading=greedy_text(lp.cpu().numpy()), candidates=rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--page", type=int)
    ap.add_argument("--line", type=int)
    ap.add_argument("--text", action="append", default=[])
    ap.add_argument("--table", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    model = load_model(a.model)
    jobs = []
    if a.table:
        by = {}
        for r in csv.DictReader(open(a.table, encoding="utf-8"), delimiter="\t"):
            by.setdefault((int(r["page"]), int(r["line"])), []).append((r["label"], r["text"]))
        jobs = [(pg, ln, v) for (pg, ln), v in by.items()]
    else:
        jobs = [(a.page, a.line, [(f"text {i + 1}", t) for i, t in enumerate(a.text)])]
    out = []
    for pg, ln, cands in jobs:
        res = compare(model, a.model, pg, ln, [t for _, t in cands])
        for (lab, _), r in zip(cands, res["candidates"]):
            r["label"] = lab
        out.append(res)
        print(f"p{pg:03d} l{ln:02d}  [{res['status']}]  raw reading: {res['raw_reading']}")
        for r in res["candidates"]:
            print(f"   {r['delta']:8.2f}  ({r['loglik']:9.2f}, {r['per_frame']:.3f}/frame)  {r['label']}: {r['text']}")
    if a.out:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        json.dump(dict(model=a.model, results=out), open(a.out, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
