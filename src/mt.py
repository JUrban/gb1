"""German -> English for the pipeline, with a local model (no external service).

The translator is a local instruction-following LLM (default: the Qwen3-VL-8B
checkpoint that also reads the dictionary headwords) driven by the rules and
the glossary of transcription/TRANSLATION_GUIDE.md.  Every output paragraph is
checked structurally against its source:

  * every `$…$` formula and `¤` region is present, verbatim, the same number of times;
  * the number of `⟨…⟩` gaps is unchanged (nothing is invented for unread text);
  * the number of `[…?]` doubtful readings is unchanged.

A paragraph that fails is retried once; if it fails again the German is kept
and the paragraph is flagged `{MT failed check}` - an unchecked translation is
never passed on silently.

    python src/mt.py transcription/de/p085.md            # prints the translation
    python src/mt.py --eval                               # chrF against transcription/en (dev+test pages)
"""
from __future__ import annotations

import os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = "Qwen/Qwen3-VL-8B-Instruct"


def glossary() -> str:
    g = open(f"{ROOT}/transcription/TRANSLATION_GUIDE.md", encoding="utf-8").read()
    rows = re.findall(r"^\| (.+?) \| (.+?) \|$", g.split("## Glossary")[1], flags=re.M)
    return "\n".join(f"{a} = {b}" for a, b in rows if a != "German" and not set(a) <= set("-"))


SYSTEM = """You translate a German logician's private lecture notes (Göttingen 1929/30) into English.
The notes are terse and fragmentary. Translate faithfully and literally: fragment as fragment; add nothing, explain nothing, repair nothing.

Markup rules (strict):
- Copy every formula `$...$` character by character at the corresponding place. Never translate or change a formula. Copy `¤` unchanged.
- Copy `⟨…⟩` unchanged; it marks text that could not be read. Never guess what is missing.
- `[Wort?]` is a doubtful reading: translate inside the brackets and keep the question mark, e.g. `[word?]`.
- `~~…~~` (struck out), `_…_` (underlined), `[…]` (supplement): translate inside, keep the marks.
- `{Ed.: …}` copy unchanged.
- `[Fußnote:]` becomes `[Footnote:]`.
- zB = e.g.; dh = i.e.; bzw = resp.; usw = etc.

Terminology (German = English):
%s

Answer with the English translation of the paragraph only, on one line, nothing else."""


def feats(t: str):
    return (Counter(re.findall(r"\$[^$]*\$", t)), t.count("¤"), t.count("⟨…⟩"), len(re.findall(r"\[[^\]\[]*\?\]", t)),
            Counter(re.findall(r"\{Ed\.:[^}]*\}", t)))


class Translator:
    def __init__(self, model: str = MODEL, device: str = "cuda"):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        self.torch = torch
        self.proc = AutoProcessor.from_pretrained(model)
        self.proc.tokenizer.padding_side = "left"
        self.model = AutoModelForImageTextToText.from_pretrained(model, dtype=torch.bfloat16).to(device).eval()
        self.system = SYSTEM % glossary()
        self.device = device

    def _gen(self, paras, extra=""):
        msgs = [[{"role": "system", "content": [{"type": "text", "text": self.system}]},
                 {"role": "user", "content": [{"type": "text", "text": extra + p}]}] for p in paras]
        inp = self.proc.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, return_dict=True,
                                            return_tensors="pt", padding=True).to(self.device)
        with self.torch.no_grad():
            out = self.model.generate(**inp, max_new_tokens=int(inp["input_ids"].shape[1] * 0 + max(64, 3 * max(len(p) for p in paras) // 2)),
                                      do_sample=False)
        return [t.strip().replace("\n", " ") for t in self.proc.batch_decode(out[:, inp["input_ids"].shape[1]:], skip_special_tokens=True)]

    def translate_paragraphs(self, paras, bs=8):
        res, flags = [None] * len(paras), [""] * len(paras)
        order = sorted(range(len(paras)), key=lambda i: len(paras[i]))
        for s in range(0, len(order), bs):
            idx = order[s:s + bs]
            for i, t in zip(idx, self._gen([paras[i] for i in idx])):
                res[i] = t
        bad = [i for i in range(len(paras)) if feats(res[i]) != feats(paras[i])]
        for i in bad:                                           # one retry, alone, with a reminder
            t = self._gen([paras[i]], "Keep every $...$ formula, ⟨…⟩ and [..?] exactly as often as in the source.\n\n")[0]
            if feats(t) == feats(paras[i]):
                res[i] = t
            else:
                res[i], flags[i] = paras[i] + " {MT failed check}", "failed"
        return res, flags

    def translate(self, text: str) -> str:
        paras = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
        if not paras:
            return ""
        return "\n\n".join(self.translate_paragraphs(paras)[0])


def chrf(hyp: str, ref: str, n=6, beta=2.0) -> float:
    """Character n-gram F-score (chrF, Popović 2015), whitespace removed."""
    h, r = re.sub(r"\s+", "", hyp), re.sub(r"\s+", "", ref)
    ps, rs = [], []
    for k in range(1, n + 1):
        ch, cr = Counter(h[i:i + k] for i in range(len(h) - k + 1)), Counter(r[i:i + k] for i in range(len(r) - k + 1))
        ov = sum((ch & cr).values())
        if sum(ch.values()) and sum(cr.values()):
            ps.append(ov / sum(ch.values())); rs.append(ov / sum(cr.values()))
    if not ps:
        return 0.0
    p, r_ = sum(ps) / len(ps), sum(rs) / len(rs)
    return 0.0 if p + r_ == 0 else (1 + beta ** 2) * p * r_ / (beta ** 2 * p + r_)


def main():
    if sys.argv[1:2] == ["--eval"]:
        pages = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [30, 53, 89, 118, 25, 45, 64, 85, 91, 113]
        tr = Translator()
        tot, nfail, n = [], 0, 0
        os.makedirs(f"{ROOT}/data/mt_eval", exist_ok=True)
        for pg in pages:
            de = [p.strip() for p in re.split(r"\n\s*\n", open(f"{ROOT}/transcription/de/p{pg:03d}.md", encoding="utf-8").read().strip()) if p.strip()]
            en = [p.strip() for p in re.split(r"\n\s*\n", open(f"{ROOT}/transcription/en/p{pg:03d}.md", encoding="utf-8").read().strip()) if p.strip()]
            hyp, fl = tr.translate_paragraphs(de)
            open(f"{ROOT}/data/mt_eval/p{pg:03d}.md", "w", encoding="utf-8").write("\n\n".join(hyp) + "\n")
            nfail += sum(f != "" for f in fl); n += len(de)
            sc = chrf(" ".join(hyp), " ".join(en))
            tot.append(sc)
            print(f"p{pg:03d}: paragraphs {len(de)}  failed check {sum(f != '' for f in fl)}  chrF {sc:.3f}")
        print(f"mean chrF {sum(tot) / len(tot):.3f}; paragraphs failing the structural check {nfail}/{n}")
    else:
        tr = Translator()
        print(tr.translate(open(sys.argv[1], encoding="utf-8").read()))


if __name__ == "__main__":
    main()
