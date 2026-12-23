"""Plain-text corpora for the language model, from the expert transcription.

  data/lm/bernays_1927.txt        the earlier lecture "Mathematische Logik 1927?" (same author,
                                  same subject; NOT part of the manuscript we read)
  data/lm/bernays_2930.jsonl      the 1929/30 transcription, one record per transcription block
                                  with its page numbers, so that held-out pages can be excluded

Text is normalised exactly like recogniser targets (htr.charset.normalize):
lower case, ß->ss, formulas as the placeholder ¤.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texparse import tokenize_block, parse  # noqa: E402
from htr.charset import normalize  # noqa: E402

ROOT = "/project"


def toks_to_text(toks) -> str:
    parts = []
    for t in toks:
        if t["k"] in ("gap", "note"):
            parts.append("\n")          # break the context at gaps
            continue
        if t.get("ed"):
            continue
        parts.append("¤" if t["k"] == "m" else t["t"])
    s = " ".join(parts)
    s = re.sub(r" +([,.;:!?)“])", r"\1", s)
    s = re.sub(r"([(„]) +", r"\1", s)
    s = re.sub(r"(¤ *)+", "¤ ", s)
    return "\n".join(normalize(x) for x in s.split("\n") if normalize(x))


def main():
    os.makedirs(f"{ROOT}/data/lm", exist_ok=True)
    src = open(f"{ROOT}/PB-MathLog27-30.tex", encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(src) if l.strip().startswith(r"\section*{Mathematische Logik 1927?}"))
    b = next(i for i, l in enumerate(src) if l.strip().startswith(r"\section*{Mathematische Logik 1929/30}"))
    body = "\n".join(src[a + 1:b])
    # page markers of the 1927 lecture ("\Npar\n2.\n\npar") are not text
    body = re.sub(r"\\Npar\s*\n\s*\(?\d{1,3}\.?\)?\s*\n", "\n", body)
    paras = re.split(r"\\[nN]par\b", body)
    out = []
    for p in paras:
        t = toks_to_text(tokenize_block(p))
        if t:
            out.append(t)
    open(f"{ROOT}/data/lm/bernays_1927.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
    n27 = sum(len(x.split()) for x in out)
    blocks = parse(f"{ROOT}/PB-MathLog27-30.tex")
    with open(f"{ROOT}/data/lm/bernays_2930.jsonl", "w", encoding="utf-8") as f:
        n = 0
        for bl in blocks:
            t = toks_to_text(bl["tokens"])
            n += len(t.split())
            f.write(json.dumps(dict(pages=bl["pages"], text=t), ensure_ascii=False) + "\n")
    print("1927 lecture: words", n27, " 1929/30: words", n)


if __name__ == "__main__":
    main()
