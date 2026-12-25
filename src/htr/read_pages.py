"""Read manuscript pages with a trained recogniser: the reusable core of the pipeline.

For every segmented line of a page:
  greedy      raw CTC reading (optical model only)
  nbest       lexicon + language-model beam search, with optical and LM scores kept apart
  confusion   per-word alternatives with posteriors
and, where an expert transcription is aligned to the line,
  evidence    per-word optical support of the transcribed word (no language model)

  python src/htr/read_pages.py --model models/X/best.pt --pages 85,91 [--lm models/lm]
  python src/htr/read_pages.py --folds models/folds.json --pages all      # out-of-fold model per page

Output: data/readings/pNNN.json
"""
from __future__ import annotations

import argparse, json, os, sys
from multiprocessing import Pool

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alignfmt import ROOT, block_of, line_text, load as load_align  # noqa: E402
from autoalign import line_logprobs, load_model  # noqa: E402
from htr.charset import normalize  # noqa: E402
from htr.decode import confusion  # noqa: E402
from htr.evaluate import _decode_page, _init, greedy_text  # noqa: E402
from htr.evidence import WordScorer, candidate_vocab  # noqa: E402
from htr.forced import word_spans  # noqa: E402


def page_lines(page):
    L = json.load(open(f"{ROOT}/data/lines/p{page:03d}.json"))["lines"]
    al, src = load_align(page, "align"), "hand"
    if al is None:
        al, src = load_align(page, "align_auto"), "auto"
    b = block_of(page)
    out = []
    for l in L:
        lid = l["line"]
        a = (al or {}).get(lid)
        rec = dict(line=lid, img=f"{ROOT}/data/lines/p{page:03d}/l{lid:02d}.png", w=l["w"], spec=None, text=None, align=src if al else None)
        if a is not None:
            if isinstance(a["spec"], list):
                rec["spec"] = "T"
                rec["text"] = normalize(line_text(b, a["spec"]))
                rec["approx"] = bool(a["approx"])
            else:
                rec["spec"] = a["spec"]
        out.append(rec)
    return out


def read(pages, model_for_page, lm_dir, dec_kw, out_dir, nbest=20, workers=8, with_evidence=True, blind=False,
         lines_of=None, name_of=None):
    """lines_of(page) -> [dict(line, img, w[, spec, text])] (default: the Bernays pages of this project);
    name_of(page) -> file stem of the output (default pNNN).  With these two the function reads any
    segmented page (pipeline.py)."""
    lines_of = lines_of or page_lines
    name_of = name_of or (lambda p: f"p{p:03d}")
    os.makedirs(out_dir, exist_ok=True)
    by_model = {}
    for p in pages:
        by_model.setdefault(model_for_page(p), []).append(p)
    from autoalign import scheme_of
    schemes = {m: scheme_of(m) for m in by_model}
    assert len({json.dumps(v) for v in schemes.values()}) == 1, "models with different target schemes in one run"
    scheme = next(iter(schemes.values()))
    pool = Pool(workers, initializer=_init, initargs=(lm_dir, dec_kw, scheme)) if lm_dir else None
    for mpath, pgs in by_model.items():
        model = load_model(mpath)
        held = model_heldout(mpath)
        # candidate words for the optical support: no word may come from the transcription of a page the model has not seen
        scorer = WordScorer(candidate_vocab(heldout=held)) if with_evidence else None
        pending = []
        for page in pgs:
            lines = lines_of(page)
            lps = line_logprobs(model, [l["img"] for l in lines]) if lines else []
            for l, lp in zip(lines, lps):
                l.setdefault("spec", None); l.setdefault("text", None)
                l["greedy"] = greedy_text(lp.cpu().numpy())
                if scorer is not None and l["spec"] == "T" and l["text"]:
                    l["evidence"] = scorer.evidence(lp, l["text"])
            page_lps = [lp.cpu().numpy() for lp in lps]
            known = [l["text"] if l["spec"] == "T" and not blind else None for l in lines]     # context for the lines that follow
            pending.append(((name_of(page), lines, pool.apply_async(_decode_page, ((page_lps, nbest, known),)) if pool else None), page_lps))
            while len(pending) > 2 * workers:                   # decode several pages at once, keep memory bounded
                r, pl = pending.pop(0)
                _finish(r, mpath, out_dir, pl, scorer, blind, held, lm_dir)
        while pending:
            r, pl = pending.pop(0)
            _finish(r, mpath, out_dir, pl, scorer, blind, held, lm_dir)
        del model
        torch.cuda.empty_cache()
    if pool:
        pool.close(); pool.join()


def model_heldout(path):
    """Pages whose transcription the model at `path` has not been trained on (recorded in the checkpoint;
    checkpoints from before that was recorded are split models: dev and test pages)."""
    from htr.data import DEV_PAGES, TEST_PAGES
    ck = torch.load(path, map_location="cpu", weights_only=False)
    h = ck.get("heldout")
    return sorted(h) if h is not None else sorted(DEV_PAGES + TEST_PAGES)


def spans_px(lp, text, width):
    """Where the tokens of `text` lie on the line image: [(token, x0, x1, log-prob per character)]
    from a forced alignment of the text to the recogniser's frames."""
    if not text.strip():
        return []
    sp, _ = word_spans(lp, text)
    if sp is None:
        return []
    pxf = width / max(1, lp.shape[0])
    return [(s_["tok"], int(s_["f0"] * pxf), int(s_["f1"] * pxf), round(s_["logp"] / max(1, len(s_["tok"])), 3)) for s_ in sp]


def _finish(results, mpath, out_dir, page_lps=None, scorer=None, blind=False, held=None, lm_dir=None):
    page, lines, fut = results
    if fut is not None:
        for k, (l, nb) in enumerate(zip(lines, fut.get())):
            l["nbest"] = [dict(text=d["text"], score=round(d["score"], 3), am=round(d["am"], 3), lm=round(d["lm"], 3)) for d in nb]
            l["lm_text"] = nb[0]["text"] if nb else ""
            l["confusion"] = confusion(nb)
            if page_lps is not None:
                l["spans"] = spans_px(page_lps[k], l["lm_text"], l["w"])        # of the machine reading
                if scorer is not None and l["lm_text"].strip():
                    # LM-free ranking of the candidate vocabulary on each word position of the machine reading
                    l["evidence_hyp"] = scorer.evidence(torch.from_numpy(page_lps[k]).to(scorer.dev), l["lm_text"])
                if l.get("text"):
                    l["spans_ref"] = spans_px(page_lps[k], l["text"], l["w"])   # of the transcription
    for l in lines:
        l.pop("img", None)
    import sources27
    lm_info = json.load(open(f"{lm_dir}/info.json")) if lm_dir and os.path.exists(f"{lm_dir}/info.json") else {}
    json.dump(dict(page=page, model=mpath, blind=blind, heldout=held, lm=lm_dir, lm_with_1927=lm_info.get("with_1927", True),
                   vocab_with_1927=not sources27.without_1927(), vocab_part_1927=sources27.part_file(), lm_part_1927=lm_info.get("part_1927"), lines=lines), open(f"{out_dir}/{page}.json", "w"), ensure_ascii=False)


def realign(dir_, pages, model_path, img_of=None):
    """After re-ranking (src/htr/rescore.py): word positions and optical support for the lines
    whose best reading changed.  img_of(page, line) -> path of the line image (default: this project's)."""
    model = load_model(model_path)
    scorer = WordScorer(candidate_vocab(heldout=model_heldout(model_path)))
    img_of = img_of or (lambda page, line: f"{ROOT}/data/lines/p{page:03d}/l{line:02d}.png")
    n = 0
    for page in pages:
        f = f"{dir_}/p{page:03d}.json" if isinstance(page, int) else f"{dir_}/{page}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f))
        todo = [l for l in R["lines"] if l.get("stale_positions")]
        if not todo:
            continue
        lps = line_logprobs(model, [img_of(page, l["line"]) for l in todo])
        for l, lp in zip(todo, lps):
            a = lp.cpu().numpy()
            l["spans"] = spans_px(a, l["lm_text"], l["w"])
            l["evidence_hyp"] = scorer.evidence(lp, l["lm_text"]) if l["lm_text"].strip() else []
            l.pop("stale_positions")
            n += 1
        json.dump(R, open(f, "w"), ensure_ascii=False)
    print("realigned lines:", n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None)
    ap.add_argument("--folds", default=None, help="json: {\"models\": {name: path}, \"page_model\": {page: name}}")
    ap.add_argument("--pages", default="all")
    ap.add_argument("--lm", default=f"{ROOT}/models/lm")
    ap.add_argument("--out", default=f"{ROOT}/data/readings")
    ap.add_argument("--alpha", type=float, default=None, help="decoder settings default to models/lm/decoder.json")
    ap.add_argument("--beta", type=float, default=None)
    ap.add_argument("--beam", type=int, default=None)
    ap.add_argument("--oov-base", type=float, default=None)
    ap.add_argument("--oov-char", type=float, default=None)
    ap.add_argument("--no-lm", action="store_true")
    ap.add_argument("--blind", action="store_true",
                    help="do not use the transcription of a line as language-model context for the next one "
                         "(for evaluation: every line is read as if its neighbours were unread too)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--realign", action="store_true", help="only refresh positions and optical support of re-ranked lines in --out")
    args = ap.parse_args()
    pages = list(range(1, 126)) if args.pages == "all" else [int(x) for x in args.pages.split(",")]
    if args.realign:
        realign(args.out, pages, args.model)
        return
    if args.folds:
        F = json.load(open(args.folds))
        mfp = lambda p: F["models"][F["page_model"][str(p)]]
    else:
        mfp = lambda p: args.model
    kw = dict(alpha=args.alpha, beta=args.beta, beam=args.beam, oov_base=args.oov_base, oov_char=args.oov_char)
    read(pages, mfp, None if args.no_lm else args.lm, kw, args.out, workers=args.workers, blind=args.blind)


if __name__ == "__main__":
    main()
