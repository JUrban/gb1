"""Decoder settings compared on the fold readings: every scored line of the training pages is decoded by the model
of the fold that held its page out, with that fold's language model.

  rocm-venv/bin/python scripts/cv_tune.py ARM [--lm adapted] [--folds 0,1,2,3,4] [--workers 10] \
       --set name1='{"temp":0.5}' --set name2='{"temp":0.6,"alpha":1.0}' [--out data/cv/tune_ARM.json]

Each --set overrides config/decoder.json "best"; the set "config" (nothing overridden) is always run.  A set may
hold "_context": "known": the context of a line is then the transcription of the row before it (assisted reading).  The
log-probabilities of a fold are computed once and kept in data/cv/_lp/ARM_fK.full-v1.pkl. All segmented lines give
blind context. Only nonempty, non-approximate transcriptions are scored, as in cv.py read + score. Output: word and
character errors per set and fold, and a paired bootstrap over lines of every set against "config".
--model-override PATH reads all folds with one checkpoint (harness tests only; arms named _test*).
"""
from __future__ import annotations

import argparse, json, os, pickle, sys, tempfile
from multiprocessing import Pool

import numpy as np

ROOT = "/project"
sys.path.insert(0, f"{ROOT}/src"); sys.path.insert(0, f"{ROOT}/scripts")
import cv  # noqa: E402


def fold_lps(arm, k, override=None):
    from autoalign import line_logprobs, load_model, scheme_of
    from htr.read_pages import page_lines
    path = override or f"{cv.MODELS}/{arm}_f{k}/last.pt"
    if not override:
        cv.check_model(path, k)
    scheme = scheme_of(path)
    items = [dict(l, page=p) for p in cv.fold(k) for l in page_lines(p)]
    f = f"{ROOT}/data/cv/_lp/{arm}_f{k}.full-v1.pkl"
    key = (os.path.realpath(path), cv.sha(path), cv.code_sha(),
           [(it["page"], it["line"], it["spec"], it.get("approx"), it["text"], cv.sha(it["img"])) for it in items])
    if os.path.exists(f):
        with open(f, "rb") as fp:
            cached = pickle.load(fp)
        if cached["key"] == key:
            return cached["rows"], scheme
    lps = line_logprobs(load_model(path), [it["img"] for it in items])
    if len(lps) != len(items):
        raise ValueError("incomplete frame outputs")
    rows = [dict(page=it["page"], line=it["line"], text=it["text"],
                 score=bool(it["text"] and not it.get("approx")), lp=lp.cpu().numpy().astype(np.float32))
            for it, lp in zip(items, lps)]
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=os.path.dirname(f), delete=False) as fp:
        pickle.dump(dict(key=key, rows=rows), fp)
    os.replace(fp.name, f)
    return rows, scheme


def decode_fold(rows, lm_dir, kw, workers, scheme):
    import editdistance
    import htr.evaluate as E
    by_page = {}
    for r in rows:
        by_page.setdefault(r["page"], []).append(r)
    kw = dict(kw)
    # "_context": "known" is not a decoder setting: the language-model context of a line is then the TRANSCRIPTION of the
    # row before it where there is one (assisted reading, as the edition reads rows next to transcribed ones), not its reading
    known = kw.pop("_context", "blind") == "known"
    with Pool(min(workers, len(by_page)), initializer=E._init, initargs=(lm_dir, kw, scheme)) as pool:
        outs = pool.map(E._decode_page, [([r["lp"] for r in v], 20) + (([r["text"] for r in v],) if known else ()) for v in by_page.values()])
    res = []
    for v, o in zip(by_page.values(), outs):
        for r, nb in zip(v, o):
            if not r["score"]:
                continue
            ref, hyp = r["text"].split(), (nb[0]["text"] if nb else "")
            res.append(dict(page=r["page"], line=r["line"], n=len(ref), nc=len(r["text"]), err=editdistance.eval(hyp.split(), ref),
                            cerr=editdistance.eval(hyp, r["text"]), orc=min((editdistance.eval(d["text"].split(), ref) for d in nb), default=len(ref)),
                            hyp=hyp, ref=r["text"]))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arm"); ap.add_argument("--lm", default="adapted", choices=["base", "adapted"])
    ap.add_argument("--folds", default="0,1,2,3,4"); ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--set", action="append", default=[], metavar="NAME=JSON"); ap.add_argument("--out", default=None)
    ap.add_argument("--model-override", default=None)
    a = ap.parse_args()
    if a.model_override and not a.arm.startswith("_test"):
        sys.exit("--model-override is for arms named _test*")
    os.chdir(ROOT)
    folds = [int(x) for x in a.folds.split(",")]
    sets = {"config": {}}
    for s in a.set:
        name, _, js = s.partition("=")
        sets[name] = json.loads(js)
    res = {name: {} for name in sets}
    for k in folds:
        rows, scheme = fold_lps(a.arm, k, a.model_override)
        lm_dir = f"{cv.MODELS}/lmb_f{k}" if a.lm == "adapted" else cv.lm_dir(k)
        info = json.load(open(f"{lm_dir}/cv.json"))
        if info["pages"] != cv.fold(k) or info["lm_sha"] != cv.sha(f"{lm_dir}/lm.pkl"):
            sys.exit(f"fold {k}: wrong language model")
        from htr.decode import decoder_settings
        fixed = json.load(open(f"{ROOT}/config/decoder.json"))["best"]
        dec = decoder_settings(lm_dir)
        if any(dec[x] != v for x, v in fixed.items()):
            sys.exit("decoder differs from config/decoder.json")
        for name, kw in sets.items():
            res[name][k] = decode_fold(rows, lm_dir, kw, a.workers, scheme)
            r = res[name][k]
            print(f"fold {k} {name:14s} lines {len(r):4d}  WER {100 * sum(x['err'] for x in r) / sum(x['n'] for x in r):6.2f}  "
                  f"CER {100 * sum(x['cerr'] for x in r) / sum(x['nc'] for x in r):6.2f}  oracle-20 WER {100 * sum(x['orc'] for x in r) / sum(x['n'] for x in r):6.2f}", flush=True)
    print()
    rng = np.random.default_rng(0)
    base = [x for k in folds for x in res["config"][k]]
    N, NC = sum(x["n"] for x in base), sum(x["nc"] for x in base)
    for name in sets:
        r = [x for k in folds for x in res[name][k]]
        line = f"{name:14s} word errors {sum(x['err'] for x in r):5d} / {N} = {100 * sum(x['err'] for x in r) / N:5.2f} %   CER {100 * sum(x['cerr'] for x in r) / NC:5.2f} %   oracle-20 {100 * sum(x['orc'] for x in r) / N:5.2f} %"
        if name != "config":
            d = np.array([x["err"] - y["err"] for x, y in zip(r, base)], float); n = np.array([x["n"] for x in base], float)
            idx = rng.integers(0, len(d), (4000, len(d)))
            bs = 100 * d[idx].sum(1) / n[idx].sum(1)
            line += f"   against config: {100 * d.sum() / N:+.2f} points (95 % {np.percentile(bs, 2.5):+.2f} .. {np.percentile(bs, 97.5):+.2f})"
        print(line)
    if a.out:
        json.dump(dict(arm=a.arm, lm=a.lm, sets=sets, lines={n: {str(k): v for k, v in r.items()} for n, r in res.items()}), open(a.out, "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
