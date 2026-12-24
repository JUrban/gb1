"""Evaluate a recogniser on hand-aligned pages: greedy CTC vs lexicon+LM decoding.

  python src/htr/evaluate.py --model models/X/best.pt --pages dev [--lm models/lm] [--out reports/X_dev.json]

CER/WER are computed on lines with a clean alignment (no "!" flag); formula
regions count as the single symbol ¤.
"""
from __future__ import annotations

import argparse, json, os, sys
from multiprocessing import Pool

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autoalign import line_logprobs, load_model  # noqa: E402
from htr.charset import ITOS  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES, bernays_items  # noqa: E402
from htr.decode import confusion, load_decoder  # noqa: E402
from htr.metrics import cer, wer  # noqa: E402
from lm.ngram import Mix  # noqa: E402

ROOT = "/project"
_DEC = None


def greedy_text(lp):
    am = lp.argmax(-1)
    prev, out = 0, []
    for c in am:
        if c != prev and c != 0:
            out.append(ITOS[int(c)])
        prev = c
    return "".join(out).strip()


def _init(lm_dir, kw, scheme=None):
    """Worker start-up.  scheme = (units, signs) of the model whose outputs will be decoded; needed
    when the workers are started before the model is loaded (they would otherwise decode in letters)."""
    global _DEC
    if scheme is not None:
        from htr.charset import set_units
        set_units(scheme[0], signs=scheme[1])
    _DEC = load_decoder(lm_dir, **(kw or {}))


def _decode_page(args):
    """args = (lps, nbest[, known]); known[i] = transcribed text of line i or None.
    The language-model context of a line is the best reading of the preceding
    line, or its transcription where one is given."""
    lps, nbest = args[0], args[1]
    known = args[2] if len(args) > 2 else None
    ctx = ("<s>", "<s>")
    out = []
    for i, lp in enumerate(lps):
        nb = _DEC.decode(lp, ctx=ctx, nbest=nbest)
        if known is not None and known[i]:
            ctx = _DEC.ctx_after(known[i], ctx)
        elif nb:
            ctx = nb[0]["ctx"]
        out.append([dict(text=d["text"], score=d["score"], am=d["am"], lm=d["lm"]) for d in nb])
    return out


def run(model_path, pages, lm_dir=None, dec_kw=None, nbest=20, workers=8, model=None):
    model = model or load_model(model_path)
    items = bernays_items(pages=pages, include_approx=True, include_formula_only=False)
    items.sort(key=lambda it: (it["page"], it["line"]))
    lps = [x.cpu().numpy() for x in line_logprobs(model, [it["img"] for it in items])]
    for it, lp in zip(items, lps):
        it["greedy"] = greedy_text(lp)
    res = dict(n_lines=len(items), n_clean=sum(not it["approx"] for it in items))
    clean = [it for it in items if not it["approx"]]
    from htr.charset import signs_on
    from htr.signs import reduce_text
    rr = reduce_text if signs_on() else (lambda t: t)      # raw reading of a sign-level model: compared in its own terms
    res["greedy_cer"] = cer([(it["greedy"], rr(it["text"])) for it in clean])
    res["greedy_wer"] = wer([(it["greedy"], rr(it["text"])) for it in clean])
    if lm_dir:
        by_page = {}
        for it, lp in zip(items, lps):
            by_page.setdefault(it["page"], []).append((it, lp))
        jobs = [([lp for _, lp in v], nbest) for v in by_page.values()]
        with Pool(min(workers, len(jobs)), initializer=_init, initargs=(lm_dir, dec_kw or {})) as pool:
            outs = pool.map(_decode_page, jobs)
        for v, o in zip(by_page.values(), outs):
            for (it, _), nb in zip(v, o):
                it["nbest"] = nb
                it["lm_text"] = nb[0]["text"] if nb else ""
        res["lm_cer"] = cer([(it["lm_text"], it["text"]) for it in clean])
        res["lm_wer"] = wer([(it["lm_text"], it["text"]) for it in clean])
        # oracle: best hypothesis in the n-best list (upper bound for rescoring; how often the truth is among alternatives)
        import editdistance
        orc = [(min((d["text"] for d in it["nbest"]), key=lambda h: editdistance.eval(h.split(), it["text"].split())) if it["nbest"] else "", it["text"]) for it in clean]
        res["oracle_wer"] = wer(orc)
    return res, items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--pages", default="dev")
    ap.add_argument("--lm", default=None)
    ap.add_argument("--alpha", type=float, default=None, help="default: models/lm/decoder.json, else built-in")
    ap.add_argument("--beta", type=float, default=None)
    ap.add_argument("--beam", type=int, default=None)
    ap.add_argument("--oov-base", type=float, default=None)
    ap.add_argument("--oov-char", type=float, default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    pages = DEV_PAGES if args.pages == "dev" else TEST_PAGES if args.pages == "test" else [int(x) for x in args.pages.split(",")]
    kw = dict(alpha=args.alpha, beta=args.beta, beam=args.beam, oov_base=args.oov_base, oov_char=args.oov_char)
    res, items = run(args.model, pages, args.lm, kw)
    from htr.decode import decoder_settings
    res.update(model=args.model, pages=pages, decoder=decoder_settings(args.lm, **kw) if args.lm else None)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}))
    if args.out:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        json.dump(res, open(args.out, "w"), indent=1)
        with open(args.out.replace(".json", ".txt"), "w", encoding="utf-8") as f:
            for it in items:
                f.write(f"p{it['page']:03d} l{it['line']:02d}{'!' if it['approx'] else ''}\n  REF    {it['text']}\n  GREEDY {it['greedy']}\n")
                if "lm_text" in it:
                    f.write(f"  LM     {it['lm_text']}\n")
                    cn = confusion(it["nbest"])
                    alts = "  ".join(f"{w}[{p:.2f}|" + ",".join(f"{a}:{q:.2f}" for a, q in al) + "]" for w, p, al in cn if al)
                    if alts:
                        f.write(f"  ALTS   {alts}\n")
                f.write("\n")


if __name__ == "__main__":
    main()
