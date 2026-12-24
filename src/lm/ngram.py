"""Word n-gram language model (interpolated Kneser-Ney, order <= 3) in plain Python,
plus linear interpolation of several models.  Small corpora, no external tools.

Tokens: lower-cased words, punctuation marks, the formula placeholder ¤,
<s>, </s>, <unk>.
"""
from __future__ import annotations

import math
import pickle
import re
from collections import Counter, defaultdict

TOK_RE = re.compile(r"[a-zäöü]+|[^\sa-zäöü]")


def tokenize(line: str):
    """Tokenise normalised text (see htr.charset.normalize)."""
    return TOK_RE.findall(line)


class KN:
    """Interpolated Kneser-Ney trigram."""

    def __init__(self, order=3, discount=0.75):
        self.n = order
        self.D = discount
        self.c = [Counter() for _ in range(order)]          # highest-order raw counts / lower-order continuation counts
        self.ctx_tot = [Counter() for _ in range(order)]     # sum of counts per context
        self.ctx_types = [Counter() for _ in range(order)]   # number of distinct continuations per context
        self.vocab = set()

    def train(self, sents, vocab=None, vocab_size=None):
        n = self.n
        raw = [Counter() for _ in range(n)]
        for s in sents:
            s = [w if (vocab is None or w in vocab) else "<unk>" for w in s]
            t = ["<s>"] * (n - 1) + s + ["</s>"]
            for i in range(n - 1, len(t)):
                for k in range(n):
                    raw[k][tuple(t[i - k:i + 1])] += 1
        # continuation counts for lower orders
        self.c[n - 1] = raw[n - 1]
        for k in range(n - 2, -1, -1):
            cc = Counter()
            for g in self.c[k + 1] if k + 1 < n - 1 else raw[k + 1]:
                cc[g[1:]] += 1
            self.c[k] = cc
        for k in range(n):
            for g, v in self.c[k].items():
                self.ctx_tot[k][g[:-1]] += v
                self.ctx_types[k][g[:-1]] += 1
        self.vocab = {g[0] for g in self.c[0]}
        # vocab_size: size of the vocabulary shared by all components of a mixture.  With each component's own size the
        # probabilities of a component sum to far more than 1 over the lexicon (every word it never saw got 1/2000).
        self.V = vocab_size or len(self.vocab) + 1
        return self

    def p(self, w, ctx=()):
        """P(w | ctx) with ctx = tuple of up to n-1 previous tokens."""
        ctx = tuple(ctx)[-(self.n - 1):] if self.n > 1 else ()
        return self._p(w, ctx)

    def _p(self, w, ctx):
        k = len(ctx)
        if k == 0:
            tot = self.ctx_tot[0][()]
            if tot == 0:
                return 1.0 / self.V
            cnt = self.c[0].get((w,), 0)
            lam = self.D * self.ctx_types[0][()] / tot
            return max(cnt - self.D, 0) / tot + lam / self.V
        tot = self.ctx_tot[k].get(ctx, 0)
        lower = self._p(w, ctx[1:])
        if tot == 0:
            return lower
        cnt = self.c[k].get(ctx + (w,), 0)
        lam = self.D * self.ctx_types[k][ctx] / tot
        return max(cnt - self.D, 0) / tot + lam * lower


class Mix:
    """Linear interpolation of models; unknown words get a floor via a unigram table."""

    def __init__(self, models, weights, unigram=None, uni_weight=0.0):
        self.models, self.w = models, weights
        self.uni = unigram or {}
        self.uw = uni_weight
        self.cache = {}

    def logp(self, w, ctx=()):
        key = (w, tuple(ctx[-2:]))
        v = self.cache.get(key)
        if v is None:
            p = sum(wt * m.p(w, ctx) for m, wt in zip(self.models, self.w))
            p += self.uw * self.uni.get(w, 0.0)
            v = math.log(max(p, 1e-12))
            if len(self.cache) < 2_000_000:
                self.cache[key] = v
        return v

    def sent_logp(self, toks):
        ctx = ["<s>", "<s>"]
        lp = 0.0
        for w in toks + ["</s>"]:
            lp += self.logp(w, tuple(ctx))
            ctx = [ctx[1], w]
        return lp

    def save(self, path):
        c, self.cache = self.cache, {}
        pickle.dump(self, open(path, "wb"), protocol=4)
        self.cache = c

    @staticmethod
    def load(path):
        return pickle.load(open(path, "rb"))


def perplexity(model, sents):
    lp = n = 0
    for s in sents:
        lp += model.sent_logp(s)
        n += len(s) + 1
    return math.exp(-lp / max(n, 1))
