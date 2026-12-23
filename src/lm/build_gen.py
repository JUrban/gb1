"""A general German lexicon and language model (not about logic, not a diary), in the format of build.py.

  python src/lm/build_gen.py  ->  models/lm_gen/lm.pkl, lexicon.json, info.json, decoder.json

For reading material whose subject is unknown: the readers and textbooks of the book collection.
Text: public-domain prose from Project Gutenberg (src/lm/fetch_gutenberg.py; the first 30,000 words
of each work, so that no single book dominates) and the wiki sample; unigrams from the frequency
list.  Every 40th sentence of the prose is kept out to tune the interpolation weights.
"""
import json, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.charset import normalize  # noqa: E402
from lm.build import sentences  # noqa: E402
from lm.fetch_gutenberg import read_corpus  # noqa: E402
from lm.ngram import KN, Mix, perplexity  # noqa: E402

ROOT = "/project"


def main(out=f"{ROOT}/models/lm_gen", per_work=30000, general_vocab=250000):
    os.makedirs(out, exist_ok=True)
    prose, dev, n = [], [], 0
    for t in read_corpus():
        t = " ".join(t.split()[2000: 2000 + per_work])       # skip title pages and prefaces
        for s in sentences(re.sub(r"(?<=[.!?]) ", "\n", t)):
            n += 1
            (dev if n % 40 == 0 else prose).append(s)
    wiki = []
    for ln in open(f"{ROOT}/data/ext/dewiki/articles.jsonl", encoding="utf-8"):
        try:
            wiki += sentences(json.loads(ln)["text"])
        except Exception:
            pass
    print(f"sentences: prose {len(prose)} ({sum(map(len, prose))} tok)  wiki {len(wiki)} ({sum(map(len, wiki))})  held out {len(dev)}")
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
    pc = Counter(w for s in prose for w in s)
    add((w for w, c in pc.items() if c >= 3), "prose")
    wc = Counter(w for s in wiki for w in s)
    add((w for w, c in wc.items() if c >= 2), "wiki")
    add(gen.keys(), "general")
    json.dump({w: sorted(s) for w, s in lex.items()}, open(f"{out}/lexicon.json", "w"), ensure_ascii=False)
    vocab = set(lex) | set(".,:;!?()-„“§/'=+&…¤") | {str(d) for d in range(10)}
    models, names = [KN(3).train(prose, vocab), KN(3).train(wiki, vocab)], ["prose", "wiki"]
    best = None
    for a in [0.5, 0.65, 0.8, 0.9]:
        for u in [0.05, 0.1, 0.2]:
            w = [a * (1 - u), (1 - a) * (1 - u)]
            pp = perplexity(Mix(models, w, unigram, u), dev[:3000])
            if best is None or pp < best[0]:
                best = (pp, w, u)
    pp, w, u = best
    Mix(models, w, unigram, u).save(f"{out}/lm.pkl")
    print("held-out perplexity %.1f  weights %s  unigram %.2f  lexicon %d" % (pp, dict(zip(names, [round(x, 3) for x in w])), u, len(lex)))
    json.dump(dict(dev_perplexity=pp, weights=w, unigram_weight=u, names=names, lexicon=len(lex)), open(f"{out}/info.json", "w"))
    json.dump(dict(best=dict(alpha=0.9, beta=1.5, beam=96, general_top=60000)), open(f"{out}/decoder.json", "w"))


if __name__ == "__main__":
    main()
