"""Context-free look-up of a key in the fold lexicon.  python lookup.py builds lex_f{0,1}.json (word, unigram log-prob) and prints ceilings."""
import ctypes as C, json, os, sys
sys.path.insert(0, "/project/data/agents/probe")
import numpy as np
from items import OUT
from schemes import SCHEMES, reduce_token, _TOK
lib = C.CDLL(f"{OUT}/near.so")
MUS = np.array([0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4], np.float32)
P = lambda a: a.ctypes.data_as(C.c_void_p)
enc = lambda s: s.encode("latin-1", "replace")

def lex_words(fold):
    f = f"{OUT}/lex_f{fold}.json"
    if not os.path.exists(f):
        from htr.decode import lexicon_words
        from lm.ngram import Mix
        d = f"/project/models/cv/lmb_f{fold}"
        lm = Mix.load(f"{d}/lm.pkl")
        W = [w for w in lexicon_words(d, 20000) if _TOK.match(w) and w.isalpha()]
        L = sorted(((w, lm.logp(w, ())) for w in W), key=lambda x: (-x[1], x[0]))
        json.dump(L, open(f, "w"), ensure_ascii=False)
    return json.load(open(f))

class Lookup:
    def __init__(self, fold, scheme):
        self.key2word, pen = {}, []
        for w, lp in lex_words(fold):               # descending probability: the first word of a key is its likeliest
            k = reduce_token(w, scheme)
            if k not in self.key2word:
                self.key2word[k] = w; pen.append(-lp)
        self.words = list(self.key2word.values())
        ks = [enc(k) for k in self.key2word]
        self.s = np.frombuffer(b"".join(ks), np.uint8); self.off = np.r_[0, np.cumsum([len(k) for k in ks])].astype(np.int32)
        self.pen = np.array(pen, np.float32); self.cache = {}

    def __call__(self, key):
        """[word for each mu]; mu = 0 is the look-up asked for: exact key, else nearest key, ties to the likeliest word"""
        if key not in self.cache:
            q = np.frombuffer(enc(key) or b" ", np.uint8); n = len(MUS)
            b = np.zeros(n, np.int32); sc = np.zeros(n, np.float32); d = np.zeros(n, np.int32)
            lib.nearest(len(self.words), P(self.s), P(self.off), P(self.pen), P(q), len(enc(key)), n, P(MUS), P(b), P(sc), P(d))
            self.cache[key] = [self.words[i] for i in b]
        return self.cache[key]

if __name__ == "__main__":
    from items import bernays
    B = bernays()
    for f in (0, 1):
        W = [m.group(2) for i in B if i["fold"] == f and not i["approx"] for t in i["text"].split() for m in [_TOK.match(t)] if m and len(m.group(2)) > 1]
        tr = {m.group(2) for i in B if i["fold"] != f for t in i["text"].split() for m in [_TOK.match(t)] if m}
        L = {w for w, _ in lex_words(f)}
        U = [w for w in W if w not in tr]
        print("fold", f, "lexicon", len(L), "letter words", len(W), "in lexicon", sum(w in L for w in W), "never in training", len(U), "of these in lexicon", sum(w in L for w in U))
        for s in SCHEMES:
            k = Lookup(f, s)
            g = lambda X, j: round(sum(k(reduce_token(w, s))[j] == w for w in X) / len(X), 3)
            print("  ", s, "keys", len(k.words), "ceiling with a perfect key: all", g(W, 0), "never", g(U, 0), "| mu .2", g(W, 4), g(U, 4))
