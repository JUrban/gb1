"""Several recognisers read the same line; their frame-wise probabilities are averaged before decoding.

    python src/htr/ensemble.py --models models/a/best.pt,models/b/best.pt --pages dev [--lm models/lm]

The models must share the architecture (same frame rate and symbol table).  Averaging is done on
probabilities (not log-probabilities): a model that is sure of a wrong symbol can be outvoted, a model
that gives a symbol zero probability cannot veto it.
"""
from __future__ import annotations

import argparse, json, os, sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr import evaluate as E  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES, bernays_items  # noqa: E402
from htr.metrics import cer, wer  # noqa: E402


def mean_logprobs(per_model):
    """per_model: list (models) of lists (lines) of [T, V] log-probabilities -> list of [T, V]."""
    out = []
    for lps in zip(*per_model):
        T = min(x.shape[0] for x in lps)
        a = np.stack([x[:T] for x in lps]).astype(np.float64)
        m = a.max(0)
        out.append((m + np.log(np.exp(a - m).mean(0))).astype(np.float32))
    return out


def line_lps(paths, imgs):
    per = []
    for p in paths:
        model = E.load_model(p)
        per.append([x.cpu().numpy() for x in E.line_logprobs(model, imgs)])
        del model
    return per


def run(paths, pages, lm_dir=None, dec_kw=None, nbest=20, workers=8):
    items = bernays_items(pages=pages, include_approx=True, include_formula_only=False)
    items.sort(key=lambda it: (it["page"], it["line"]))
    per = line_lps(paths, [it["img"] for it in items])
    clean_ix = [i for i, it in enumerate(items) if not it["approx"]]
    res = dict(n_lines=len(items), n_clean=len(clean_ix), single=[])
    for p, lps in zip(paths, per):
        pairs = [(E.greedy_text(lps[i]), items[i]["text"]) for i in clean_ix]
        res["single"].append(dict(model=p, greedy_cer=round(cer(pairs), 4), greedy_wer=round(wer(pairs), 4)))
    lps = mean_logprobs(per)
    pairs = [(E.greedy_text(lps[i]), items[i]["text"]) for i in clean_ix]
    res["greedy_cer"], res["greedy_wer"] = round(cer(pairs), 4), round(wer(pairs), 4)
    if lm_dir:
        def decoded(lps_):
            by_page = {}
            for i, it in enumerate(items):
                by_page.setdefault(it["page"], []).append(i)
            jobs = [([lps_[i] for i in v], nbest) for v in by_page.values()]
            with Pool(min(workers, len(jobs)), initializer=E._init, initargs=(lm_dir, dec_kw or {})) as pool:
                outs = pool.map(E._decode_page, jobs)
            text = {}
            for v, o in zip(by_page.values(), outs):
                for i, nb in zip(v, o):
                    text[i] = nb[0]["text"] if nb else ""
            pairs = [(text[i], items[i]["text"]) for i in clean_ix]
            return round(cer(pairs), 4), round(wer(pairs), 4)
        res["lm_cer"], res["lm_wer"] = decoded(lps)
        res["single"][0]["lm_cer"], res["single"][0]["lm_wer"] = decoded(per[0])
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True, help="comma list; the first is the reference single model")
    ap.add_argument("--pages", default="dev")
    ap.add_argument("--lm", default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    pages = DEV_PAGES if a.pages == "dev" else TEST_PAGES if a.pages == "test" else [int(x) for x in a.pages.split(",")]
    r = run(a.models.split(","), pages, a.lm, workers=a.workers)
    print(json.dumps(r, indent=1))
    if a.out:
        json.dump(r, open(a.out, "w"), indent=1)
