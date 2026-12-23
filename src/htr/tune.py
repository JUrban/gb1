"""Tune the decoder on the dev pages: language-model weight, word bonus,
out-of-lexicon penalties and the size of the general part of the lexicon.

The recogniser's log-probabilities are computed once; every configuration is
then decoded line by line.  The language-model context of a line is the
transcription of the preceding line (as in `read_pages.py`, where the lines
next to an untranscribed line are usually transcribed), so lines can be decoded
independently and in parallel.

  python src/htr/tune.py --model models/X/best.pt [--pages dev] [--out models/lm/decoder.json]
"""
from __future__ import annotations

import argparse, itertools, json, os, sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autoalign import line_logprobs, load_model  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES, bernays_items  # noqa: E402
from htr.decode import Decoder, Lexicon  # noqa: E402
from htr.metrics import cer, wer  # noqa: E402
from lm.ngram import Mix  # noqa: E402

ROOT = "/project"
_G = {}


def lexicon_words(lm_dir: str, general_top: int | None):
    """Words of the lexicon; `general_top` keeps only the N most frequent of the
    words that are known from the general frequency list alone (None = all)."""
    lex = json.load(open(f"{lm_dir}/lexicon.json"))
    if general_top is None:
        return set(lex)
    rank = {}
    for i, ln in enumerate(open(f"{ROOT}/data/ext/freq/de_full.txt", encoding="utf-8")):
        p = ln.split()
        if len(p) == 2:
            rank.setdefault(p[0].lower().replace("ß", "ss"), i)
    return {w for w, src in lex.items() if src != ["general"] or rank.get(w, 10 ** 9) < general_top}


def _job(a):
    k, cfg = a
    lex_key = cfg["general_top"]
    kw = {x: cfg[x] for x in ("alpha", "beta", "oov_base", "oov_char", "beam", "max_chars", "char_floor", "lookahead")}
    dec = Decoder(_G["lm"], _G["lex"][lex_key], **kw)
    ctx = dec.ctx_after(_G["prev"][k]) if _G["prev"][k] else ("<s>", "<s>")
    nb = dec.decode(_G["lps"][k], ctx=ctx, nbest=1)
    return nb[0]["text"] if nb else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--pages", default="dev")
    ap.add_argument("--lm", default=f"{ROOT}/models/lm")
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--alpha", default="0.6,1.0,1.5")
    ap.add_argument("--beta", default="0.5,1.5,3.0")
    ap.add_argument("--oov-base", default="-8,-14")
    ap.add_argument("--oov-char", default="-1.5")
    ap.add_argument("--general-top", default="20000,60000,all")
    ap.add_argument("--beam", default="32")
    ap.add_argument("--lookahead", default="0", help="1 = prune with the best unigram completion of the unfinished word")
    ap.add_argument("--max-chars", default="5", help="symbols considered per frame")
    ap.add_argument("--char-floor", default="1e-3", help="minimum posterior of a symbol to be considered at a frame")
    args = ap.parse_args()
    pages = DEV_PAGES if args.pages == "dev" else TEST_PAGES if args.pages == "test" else [int(x) for x in args.pages.split(",")]
    model = load_model(args.model)
    items = bernays_items(pages=pages, include_approx=True, include_formula_only=False)
    items.sort(key=lambda it: (it["page"], it["line"]))
    _G["lps"] = [x.cpu().numpy() for x in line_logprobs(model, [it["img"] for it in items])]
    _G["prev"] = [items[k - 1]["text"] if k and items[k - 1]["page"] == items[k]["page"] else None for k in range(len(items))]
    _G["lm"] = Mix.load(f"{args.lm}/lm.pkl")
    tops = [None if x == "all" else int(x) for x in args.general_top.split(",")]
    _G["lex"] = {t: Lexicon(lexicon_words(args.lm, t)) for t in tops}
    print("lexicon sizes:", {str(t): len(_G["lex"][t].words) for t in tops}, flush=True)
    clean = [k for k, it in enumerate(items) if not it["approx"]]
    import math
    fl = lambda s_: [float(x) for x in s_.split(",")]
    grid = [dict(alpha=a, beta=b, oov_base=ob, oov_char=oc, general_top=t, beam=int(bm), max_chars=int(mc), char_floor=math.log(cf), lookahead=int(la))
            for a, b, ob, oc, t, bm, mc, cf, la in itertools.product(fl(args.alpha), fl(args.beta), fl(args.oov_base), fl(args.oov_char), tops,
                                                                     fl(args.beam), fl(args.max_chars), fl(args.char_floor), fl(args.lookahead))]
    for t in tops:
        if any(g["lookahead"] for g in grid):
            _G["lex"][t].set_lookahead(_G["lm"])
    jobs = [(k, cfg) for cfg in grid for k in range(len(items))]
    with Pool(args.workers) as pool:          # forked: the model outputs, LM and lexicons are shared
        outs = pool.map(_job, jobs, chunksize=4)
    res = []
    for g, cfg in enumerate(grid):
        hyp = outs[g * len(items):(g + 1) * len(items)]
        pairs = [(hyp[k], items[k]["text"]) for k in clean]
        res.append(dict(cfg, wer=round(wer(pairs), 4), cer=round(cer(pairs), 4)))
    res.sort(key=lambda r: (r["wer"], r["cer"]))
    for r in res[:12]:
        print(r)
    print("worst:", res[-1])
    if args.out:
        json.dump(dict(model=args.model, pages=pages, best=res[0], table=res), open(args.out, "w"), indent=1)


if __name__ == "__main__":
    main()
