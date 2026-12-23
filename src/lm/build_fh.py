"""Lexicon and language model for the Faulhaber diaries (the second hand), in the format of build.py.

  python src/lm/build_fh.py  ->  models/lm_fh/lm.pkl, lexicon.json, info.json

Domain text: the edition's transcription of every scan that is not in the check set (scan number
divisible by 8; `fh_export.is_dev`).  The check scans' text tunes the interpolation weights and
is never part of the model.  General part as for the manuscript: frequency list and the wiki sample.
"""
import json, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/src")
from htr.charset import normalize  # noqa: E402
from lm.build import sentences  # noqa: E402
from lm.ngram import KN, Mix, perplexity  # noqa: E402
from fh_export import is_dev  # noqa: E402

ROOT = "/project"


def main(out=f"{ROOT}/models/lm_fh", general_vocab=250000):
    os.makedirs(out, exist_ok=True)
    dom, dev = [], []
    for e in json.load(open(f"{ROOT}/data/fh/entries.json", encoding="utf-8")):
        for s, p in zip(e["scans"], e["pages"]):
            text = " ".join(l["text"] for l in p if l["text"])
            (dev if is_dev(s[len("scans/"):-4]) else dom).extend(sentences(text))
    wiki = []
    wp = f"{ROOT}/data/ext/dewiki/articles.jsonl"
    if os.path.exists(wp):
        for ln in open(wp, encoding="utf-8"):
            try:
                wiki += sentences(json.loads(ln)["text"])
            except Exception:
                pass
    print(f"sentences: diaries {len(dom)} ({sum(map(len, dom))} tok)  wiki {len(wiki)} ({sum(map(len, wiki))})  check {len(dev)} ({sum(map(len, dev))})")
    uni = Counter()
    for ln in open(f"{ROOT}/data/ext/freq/de_full.txt", encoding="utf-8"):
        p = ln.split()
        if len(p) == 2 and p[1].isdigit():
            w = normalize(p[0])
            if w and re.fullmatch(r"[a-zäöü]+", w):
                uni[w] += int(p[1])
    gen = dict(uni.most_common(general_vocab))
    tot = sum(gen.values())
    unigram = {w: c / tot for w, c in gen.items()}
    lex = {}

    def add(words, src):
        for w in words:
            if re.fullmatch(r"[a-zäöü]+", w):
                lex.setdefault(w, set()).add(src)
    add((w for s in dom for w in s), "faulhaber")
    wc = Counter(w for s in wiki for w in s)
    add((w for w, c in wc.items() if c >= 2), "wiki")
    add(gen.keys(), "general")
    json.dump({w: sorted(s) for w, s in lex.items()}, open(f"{out}/lexicon.json", "w"), ensure_ascii=False)
    vocab = set(lex) | set(".,:;!?()-„“§/'=+&…¤") | {str(d) for d in range(10)}
    models, names = [KN(3).train(dom, vocab), KN(3).train(wiki, vocab)], ["faulhaber", "wiki"]
    best = None
    for a in [0.35, 0.5, 0.65, 0.8, 0.9]:
        for u in [0.05, 0.1, 0.2, 0.3]:
            w = [a * (1 - u), (1 - a) * (1 - u)]
            pp = perplexity(Mix(models, w, unigram, u), dev)
            if best is None or pp < best[0]:
                best = (pp, w, u)
    pp, w, u = best
    Mix(models, w, unigram, u).save(f"{out}/lm.pkl")
    dw = [t for s in dev for t in s if re.fullmatch(r"[a-zäöü]+", t)]
    oov = sum(t not in lex for t in dw) / max(1, len(dw))
    print("check perplexity %.1f  weights %s  unigram %.2f  lexicon %d  check words %d, not in lexicon %.1f%%"
          % (pp, dict(zip(names, [round(x, 3) for x in w])), u, len(lex), len(dw), 100 * oov))
    json.dump(dict(dev_perplexity=pp, weights=w, unigram_weight=u, names=names, lexicon=len(lex), oov_check=round(oov, 4)), open(f"{out}/info.json", "w"))
    json.dump(dict(best=dict(alpha=0.9, beta=1.5, beam=96, general_top=60000)), open(f"{out}/decoder.json", "w"))


if __name__ == "__main__":
    main()
