"""Re-rank the n-best readings of every line with a large language model.

The recogniser proposes (n-best list with optical and n-gram scores); a local large
language model scores each proposed line as German text in its context; the two are
combined.  The language model only chooses among readings that the recogniser found
in the ink — it never writes a word of its own.

    score' = score + gamma * log P_LLM(reading | context) + delta * (number of words)

gamma and delta are tuned on the dev pages (--tune), then applied:

    python src/htr/rescore.py --readings data/readings_blind --out data/readings_blind_rs --tune dev
    python src/htr/rescore.py --readings data/readings --out data/readings_rs --gamma G --delta D

Context of a line: the two preceding lines of the page (their transcription where the
reading file used it as context, otherwise their best reading).
"""
from __future__ import annotations

import argparse, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.calibrate import pages_of  # noqa: E402
from htr.decode import confusion  # noqa: E402
from htr.metrics import wer  # noqa: E402

def written(text: str) -> str:
    """The recogniser works in lower case; the language model should see German as it is written."""
    from edition.machine import cased
    return " ".join(cased(t) for t in text.split())


MODEL = "Qwen/Qwen3-VL-8B-Instruct"
HEAD = ("Paul Bernays, Vorlesung „Mathematische Logik“, Göttingen, Wintersemester 1929/30. "
        "Stichwortartige Vorlesungsnotizen; ¤ steht für eine Formel.\n\n")


class Scorer:
    def __init__(self, model=MODEL, device="cuda"):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        self.torch = torch
        self.tok = AutoProcessor.from_pretrained(model).tokenizer
        self.tok.padding_side = "right"
        self.model = AutoModelForImageTextToText.from_pretrained(model, dtype=torch.bfloat16).to(device).eval()
        self.device = device

    def logprobs(self, context: str, hyps: list[str], bs=24):
        """log P(hyp | context) in nats for every hypothesis (sum over its tokens)."""
        torch = self.torch
        pre = self.tok(HEAD + context, add_special_tokens=True)["input_ids"]
        out = []
        for s in range(0, len(hyps), bs):
            hs = [self.tok(" " + h if context and not context.endswith("\n") else h, add_special_tokens=False)["input_ids"] or [self.tok.eos_token_id]
                  for h in hyps[s:s + bs]]
            L = max(len(h) for h in hs)
            ids = torch.full((len(hs), len(pre) + L), self.tok.pad_token_id or 0, dtype=torch.long)
            for k, h in enumerate(hs):
                ids[k, : len(pre)] = torch.tensor(pre); ids[k, len(pre): len(pre) + len(h)] = torch.tensor(h)
            with torch.no_grad():
                lg = self.model(input_ids=ids.to(self.device)).logits.float()
            lp = torch.log_softmax(lg[:, len(pre) - 1: -1], -1)                 # predictions for the hypothesis tokens
            tgt = ids[:, len(pre):].to(self.device)
            tok_lp = lp.gather(2, tgt[:, :, None])[:, :, 0]
            for k, h in enumerate(hs):
                out.append(float(tok_lp[k, : len(h)].sum()))
        return out


def stem(page):
    """File stem of a reading file: pNNN for a page number of this project, else the name itself (pipeline.py)."""
    return f"p{page:03d}" if isinstance(page, int) else str(page)


def add_llm_scores(readings_dir, pages, scorer, out_dir):
    """Write copies of the reading files with `llm` in every n-best entry."""
    os.makedirs(out_dir, exist_ok=True)
    for pg in pages:
        f = f"{readings_dir}/{stem(pg)}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f))
        if hasattr(scorer, "reader_sha256"):
            if not R.get("blind"):
                raise ValueError("Direct GGUF scoring requires a blind reading")
            R["llm_scorer"] = dict(**scorer.identity, backend="llama.cpp", reader_sha256=scorer.reader_sha256)
        else:
            R.pop("llm_scorer", None)
        prev = []
        for l in R["lines"]:
            nb = l.get("nbest") or []
            if len(nb) > 1:
                ctx = written(" ".join(prev[-2:]))
                scores = scorer.logprobs(ctx, [written(d["text"]) for d in nb])
                for i, (d, s) in enumerate(zip(nb, scores, strict=True)):
                    d["llm"] = round(s, 3)
                    if "llm_scorer" in R:
                        d["llm_request"] = scorer.calls[i-len(nb)]["request"]
                    else:
                        d.pop("llm_request", None)
            known = l.get("text") if (l.get("spec") == "T" and not R.get("blind")) else None
            best = known or (nb[0]["text"] if nb else l.get("greedy", ""))
            if best.strip():
                prev.append(best)
        json.dump(R, open(f"{out_dir}/{stem(pg)}.json", "w"), ensure_ascii=False)
        print(stem(pg), flush=True)


def rerank(line, gamma, delta):
    nb = line.get("nbest") or []
    if len(nb) < 2 or "llm" not in nb[0]:
        return nb
    # score0 = the decoder's own score; "score" already holds an earlier re-ranking once apply() has run
    return sorted(nb, key=lambda d: -(d.get("score0", d["score"]) + gamma * d["llm"] + delta * len(d["text"].split())))


def apply(dir_, pages, gamma, delta):
    """Re-sort the n-best lists in place (files in dir_ must have llm scores) and refresh lm_text / confusion.
    The word positions and optical supports of the file belong to the old best reading and are dropped
    when it changes (run read_pages' alignment again if they are needed)."""
    changed = 0
    for pg in pages:
        f = f"{dir_}/{stem(pg)}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f))
        for l in R["lines"]:
            nb = rerank(l, gamma, delta)
            if not nb:
                continue
            if "score0" not in nb[0]:
                for d in nb:
                    d["score0"] = d["score"]
            for d in nb:
                d["score"] = round(d["score0"] + gamma * d.get("llm", 0.0) + delta * len(d["text"].split()), 3)
            nb.sort(key=lambda d: -d["score"])
            if nb[0]["text"] != l.get("lm_text"):
                changed += 1
                l["lm_text_ngram"] = l.get("lm_text")
                l["lm_text"] = nb[0]["text"]
                l["stale_positions"] = True
            l["nbest"] = nb
            l["confusion"] = confusion(nb)
        R["rescored"] = dict(gamma=gamma, delta=delta, **R.get("llm_scorer", {"model": MODEL}))
        json.dump(R, open(f, "w"), ensure_ascii=False)
    return changed


def tune(dir_, pages):
    items = []
    for pg in pages:
        for l in json.load(open(f"{dir_}/{stem(pg)}.json"))["lines"]:
            if l.get("spec") == "T" and not l.get("approx") and l.get("nbest"):
                items.append(l)
    res = []
    for g in (0.0, 0.1, 0.2, 0.3, 0.45, 0.6, 0.8):
        for dl in (0.0, 0.5, 1.0, 2.0, 3.0):
            pairs = [(rerank(l, g, dl)[0]["text"], l["text"]) for l in items]
            res.append((round(wer(pairs), 4), g, dl))
    res.sort()
    base = wer([(max(l["nbest"], key=lambda d: d.get("score0", d["score"]))["text"], l["text"]) for l in items])
    print(f"lines {len(items)}  WER without rescoring {base:.4f}")
    for r in res[:8]:
        print("  WER %.4f  gamma %.2f  delta %.1f" % r)
    return res[0], base


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readings", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pages", default="all")
    ap.add_argument("--tune", default=None, help="page set (dev) on which gamma and delta are chosen")
    ap.add_argument("--gamma", type=float, default=None)
    ap.add_argument("--delta", type=float, default=None)
    ap.add_argument("--save", default="/project/config/rescore.json")
    a = ap.parse_args()
    pages = list(range(1, 126)) if a.pages == "all" else pages_of(a.pages)
    if not all(os.path.exists(f"{a.out}/p{p:03d}.json") for p in pages if os.path.exists(f"{a.readings}/p{p:03d}.json")):
        add_llm_scores(a.readings, pages, Scorer(), a.out)
    g, dl = a.gamma, a.delta
    if a.tune:
        (w, g, dl), base = tune(a.out, pages_of(a.tune))
        json.dump(dict(gamma=g, delta=dl, model=MODEL, tuned_on=pages_of(a.tune), wer_before=round(base, 4), wer_after=w), open(a.save, "w"), indent=1)
    elif g is None and os.path.exists(a.save):
        c = json.load(open(a.save)); g, dl = c["gamma"], c["delta"]
    if g is not None:
        print("changed best readings:", apply(a.out, pages, g, dl), "gamma", g, "delta", dl)


if __name__ == "__main__":
    main()
