"""Build the lexicon and the interpolated language model.

  python src/lm/build.py [--heldout 25,45,...]  ->  models/lm/lm.pkl, models/lm/lexicon.json

In-domain text of the held-out pages (default: dev + test pages) is excluded,
so that recognition results on those pages are honest.
"""
import argparse, glob, itertools, json, math, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.charset import normalize, fix_typos  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402
from lm.ngram import KN, Mix, perplexity, tokenize  # noqa: E402

ROOT = "/project"


def sentences(text):
    out = []
    for ln in text.split("\n"):
        ln = fix_typos(normalize(ln))       # typing errors of the transcription (annotations/typos.tsv)
        if not ln:
            continue
        for s in re.split(r"(?<=[.!?:;])\s+", ln):
            t = tokenize(s)
            if t:
                out.append(t)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heldout", default=",".join(map(str, DEV_PAGES + TEST_PAGES)))
    ap.add_argument("--out", default=f"{ROOT}/models/lm")
    ap.add_argument("--general-vocab", type=int, default=250000)
    ap.add_argument("--weights-from", default=None,
                    help="info.json of an earlier build: take its interpolation weights instead of tuning them on the dev pages "
                         "(for the production model, which holds nothing out: --heldout '' --weights-from models/lm/info.json)")
    ap.add_argument("--more", action="append", default=[], metavar="NAME:DIR",
                    help="a further text component: a folder of plain-text files (e.g. logic:data/agents/logic_texts/text); "
                         "its trigram model joins the mixture and its words (seen twice or more) the lexicon")
    args = ap.parse_args()
    held = {int(x) for x in args.heldout.split(",") if x}
    os.makedirs(args.out, exist_ok=True)

    dom, dev = [], []
    for ln in open(f"{ROOT}/data/lm/bernays_2930.jsonl", encoding="utf-8"):
        r = json.loads(ln)
        if set(r["pages"]) & held:
            if set(r["pages"]) & set(DEV_PAGES):
                dev += sentences(r["text"])
            continue
        dom += sentences(r["text"])
    from sources27 import lecture_1927, without_1927, part_file
    dom27 = sentences(lecture_1927())
    wiki = []
    wp = f"{ROOT}/data/ext/dewiki/articles.jsonl"
    if os.path.exists(wp):
        for ln in open(wp, encoding="utf-8"):
            try:
                wiki += sentences(json.loads(ln)["text"])
            except Exception:
                pass
    print(f"sentences: 1929/30 {len(dom)} ({sum(map(len, dom))} tok)  1927 {len(dom27)} ({sum(map(len, dom27))})  wiki {len(wiki)} ({sum(map(len, wiki))})  dev {len(dev)}")

    # general unigram table
    uni = Counter()
    for ln in open(f"{ROOT}/data/ext/freq/de_full.txt", encoding="utf-8"):
        p = ln.split()
        if len(p) == 2 and p[1].isdigit():
            w = normalize(p[0])
            if w and re.fullmatch(r"[a-zäöü]+", w):
                uni[w] += int(p[1])
    gen = dict(uni.most_common(args.general_vocab))
    tot = sum(gen.values())
    unigram = {w: c / tot for w, c in gen.items()}

    # lexicon: word -> sources
    lex = {}
    def add(words, src):
        for w in words:
            if re.fullmatch(r"[a-zäöü]+", w):
                lex.setdefault(w, set()).add(src)
    add((w for s in dom for w in s), "b2930")
    add((w for s in dom27 for w in s), "b1927")
    wc = Counter(w for s in wiki for w in s)
    add((w for w, c in wc.items() if c >= 2), "wiki")
    add(gen.keys(), "general")
    rp = f"{ROOT}/data/ruess/pairs.jsonl"
    if os.path.exists(rp):
        add((normalize(r["word"]) for r in map(json.loads, open(rp, encoding="utf-8")) if r.get("grade") in ("A", "B") and r.get("word")), "ruess")
    json.dump({w: sorted(s) for w, s in lex.items()}, open(f"{args.out}/lexicon.json", "w"), ensure_ascii=False)
    print("lexicon", len(lex))

    vocab = set(lex) | set(".,:;!?()-„“§/'=+&…¤") | {str(d) for d in range(10)}
    m_dom = KN(3).train(dom + dom27, vocab, len(vocab) + 2)
    models, names = [m_dom], ["bernays"]
    if wiki:
        models.append(KN(3).train(wiki, vocab, len(vocab) + 2)); names.append("wiki")
    more = []
    for spec in args.more:
        nm, d = spec.split(":", 1)
        ss = []
        for f in sorted(glob.glob(os.path.join(d if os.path.isabs(d) else f"{ROOT}/{d}", "*.txt"))):
            ss += sentences(re.sub(r"(?<=[.!?;:]) ", "\n", open(f, encoding="utf-8", errors="replace").read()))
        more.append((nm, ss))
        print(f"more text {nm}: {len(ss)} sentences, {sum(map(len, ss))} tokens")
    if more:        # the vocabulary grows by the new components' words, so the earlier models are trained again on it
        for nm, ss in more:
            c = Counter(w for s_ in ss for w in s_)
            add((w for w, n in c.items() if n >= 2), nm)
        json.dump({w: sorted(s_) for w, s_ in lex.items()}, open(f"{args.out}/lexicon.json", "w"), ensure_ascii=False)
        print("lexicon with the further components", len(lex))
        vocab = set(lex) | set(".,:;!?()-„“§/'=+&…¤") | {str(d) for d in range(10)}
        m_dom = KN(3).train(dom + dom27, vocab, len(vocab) + 2)
        models, names = [m_dom], ["bernays"]
        if wiki:
            models.append(KN(3).train(wiki, vocab, len(vocab) + 2)); names.append("wiki")
        for nm, ss in more:
            models.append(KN(3).train(ss, vocab, len(vocab) + 2)); names.append(nm)
    if args.weights_from:
        wf = json.load(open(args.weights_from))
        mix = Mix(models, wf["weights"], unigram, wf["unigram_weight"])
        mix.save(f"{args.out}/lm.pkl")
        json.dump(dict(heldout=sorted(held), dev_perplexity=None, weights=wf["weights"], unigram_weight=wf["unigram_weight"], names=names,
                       lexicon=len(lex), weights_from=args.weights_from, with_1927=not without_1927(), part_1927=part_file()), open(f"{args.out}/info.json", "w"))
        print("weights taken from", args.weights_from, wf["weights"], wf["unigram_weight"])
        return
    # interpolation weights by grid search on dev perplexity
    best = None
    grid = [0.2, 0.35, 0.5, 0.65, 0.8]
    for a in grid:
        for u in [0.02, 0.05, 0.1, 0.2]:
            if len(models) == 2:
                ws = [[a * (1 - u), (1 - a) * (1 - u)]]
            elif len(models) == 1:
                ws = [[1 - u]]
            else:                                   # in-domain share a, the rest divided among the other components in tenths
                k = len(models) - 1
                parts = [p_ for p_ in itertools.product(range(11), repeat=k) if sum(p_) == 10]
                ws = [[a * (1 - u)] + [(1 - a) * (1 - u) * x / 10 for x in p_] for p_ in parts]
            for w in ws:
                pp = perplexity(Mix(models, w, unigram, u), dev)
                if best is None or pp < best[0]:
                    best = (pp, w, u)
    pp, w, u = best
    print("dev perplexity %.1f  weights %s  unigram %.2f" % (pp, dict(zip(names, [round(x, 3) for x in w])), u))
    for nm, m in zip(names, models):
        print("  alone:", nm, "%.1f" % perplexity(Mix([m], [0.95], unigram, 0.05), dev))
    mix = Mix(models, w, unigram, u)
    mix.save(f"{args.out}/lm.pkl")
    # OOV statistics of the dev pages against the lexicon
    dw = [t for s in dev for t in s if re.fullmatch(r"[a-zäöü]+", t)]
    oov = [t for t in dw if t not in lex]
    indom = set(w for s in dom + dom27 for w in s)
    print("dev words %d  OOV wrt lexicon %.1f%%  not in in-domain text %.1f%%" % (len(dw), 100 * len(oov) / len(dw), 100 * sum(t not in indom for t in dw) / len(dw)))
    print("OOV examples:", sorted(set(oov))[:40])
    json.dump(dict(heldout=sorted(held), dev_perplexity=pp, weights=w, unigram_weight=u, names=names, lexicon=len(lex), with_1927=not without_1927(), part_1927=part_file()),
              open(f"{args.out}/info.json", "w"))


if __name__ == "__main__":
    main()
