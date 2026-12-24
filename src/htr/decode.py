"""CTC prefix beam search with a word lexicon and an n-gram language model.

The optical model proposes; the lexicon and language model only rank what the
optical model supports (HANDOFF: "context can rank sign-supported candidates;
it cannot substitute for sign evidence").  Every hypothesis keeps its optical
score separately from its language score, so both are reported.

Output per line: n-best list with scores, and a per-token confusion list
(alternatives with posterior probabilities).
"""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

from htr.charset import ITOS

NEG = -1e30
LETTERS = set("abcdefghijklmnopqrstuvwxyzäöü")


def lse(a, b):
    if a < b:
        a, b = b, a
    if b <= NEG / 2:
        return a
    return a + math.log1p(math.exp(b - a))


class Lexicon:
    def __init__(self, words, general=()):
        """general: the words that are known only from the general frequency list (no domain source)."""
        self.words = set(words)
        self.general = set(general) & self.words
        pre = set()
        for w in self.words:
            for i in range(1, len(w) + 1):
                pre.add(w[:i])
        self.prefixes = pre
        self.best = None

    def set_lookahead(self, lm):
        """best[prefix] = highest unigram log-probability of a word that starts with the prefix."""
        if self.best is None:
            best = {}
            for w in self.words:
                u = lm.logp(w, ())
                for i in range(1, len(w) + 1):
                    q = w[:i]
                    if best.get(q, -1e9) < u:
                        best[q] = u
            self.best = best
            self.unk = lm.logp("<unk>", ())
        return self


# The language model is trained on text split into sentences after . ! ? : ; so that in its counts such a
# mark is always followed by the end of the sentence.  Carrying (word, ".") on as the context of the next
# word charged that word about 5 nats (log P(die | formel .) = -8.0 against -3.1 at a sentence start), and
# the decoder dropped sentence marks to avoid it.  Found by the code audit of 24 Dec 2026; SENT_RESET = False
# restores the old behaviour.
SENT_END = ".!?:;"
SENT_RESET = True


def close_ctx(ctx):
    """Context handed to the next line: a new sentence if the line ended with a sentence mark."""
    return ("<s>", "<s>") if SENT_RESET and ctx[1] in SENT_END else ctx


class Decoder:
    def __init__(self, lm, lexicon: Lexicon, alpha=0.6, beta=1.5, beam=32, oov_base=-8.0, oov_char=-1.5,
                 char_floor=math.log(1e-3), max_chars=5, lookahead=False, gen_pen=0.0, final_space=True, temp=1.0):
        self.lm, self.lex = lm, lexicon
        self.temp = temp                # optical log-probabilities are multiplied by this (< 1: less trust in the recogniser's certainty)
        self.gen_pen = gen_pen          # added to the score of a word that no domain source knows (<= 0)
        self.final_space = bool(final_space)    # False: a reading may not end in a space (see decode)
        self.lookahead = bool(lookahead)
        if self.lookahead:
            lexicon.set_lookahead(lm)
        self.alpha, self.beta, self.beam = alpha, beta, beam
        self.oov_base, self.oov_char = oov_base, oov_char
        self.char_floor, self.max_chars = char_floor, max_chars
        self.members = None             # sign-level scheme: htr.signs.Members (keys -> words), set by load_decoder

    # --- prefix state: (lm_score, n_tokens, ctx(tuple of 2), partial, partial_is_oov)
    def _finish_word(self, st):
        lm, nt, ctx, part, oov = st
        if not part:
            return st
        if part in self.lex.words and not oov:
            lm += self.alpha * self.lm.logp(part, ctx)
            if self.gen_pen and part in self.lex.general:
                lm += self.gen_pen
            ctx = (ctx[1], part)
        else:
            if not oov:      # valid prefix but not a word
                lm += self.oov_base + self.oov_char * len(part)
            lm += self.alpha * self.lm.logp("<unk>", ctx)
            ctx = (ctx[1], "<unk>")
        return (lm + self.beta, nt + 1, ctx, "", False)

    def _extend(self, st, prev_char, c):
        lm, nt, ctx, part, oov = st
        if c in LETTERS:
            part2 = part + c
            if oov:
                return (lm + self.oov_char, nt, ctx, part2, True)
            if part2 in self.lex.prefixes:
                return (lm, nt, ctx, part2, False)
            return (lm + self.oov_base + self.oov_char * len(part2), nt, ctx, part2, True)
        if c == " ":
            if prev_char in (None, " "):
                return None
            st = self._finish_word(st)
            if SENT_RESET and prev_char in SENT_END:      # the sentence is over: the next word starts a new one
                return (st[0], st[1], ("<s>", "<s>"), st[3], st[4])
            return st
        st = self._finish_word(st)
        lm, nt, ctx, _, _ = st
        lm += self.alpha * self.lm.logp(c, ctx) + self.beta
        return (lm, nt + 1, (ctx[1], c), "", False)

    def ctx_after(self, text: str, ctx=("<s>", "<s>")):
        """Language-model context after a known text (e.g. the transcribed line that
        precedes an untranscribed one)."""
        st, prev = (0.0, 0, tuple(ctx), "", False), None
        if self.members is not None:
            from htr.signs import reduce_text
            text = reduce_text(text)
        for c in text:
            s2 = self._extend(st, prev, c)
            if s2 is not None:
                st, prev = s2, c
        return close_ctx(self._finish_word(st)[2])

    def _ahead(self, st):
        """What an unfinished word is expected to gain when it is finished (used for pruning only):
        the language-model score of the likeliest word with this prefix, and the word bonus."""
        if st is None or not st[3]:
            return 0.0
        u = self.lex.unk if st[4] else self.lex.best.get(st[3], self.lex.unk)
        return self.alpha * u + self.beta

    def _extend_piece(self, st, prev_char, piece):
        """Extend a prefix state by one CTC symbol (a character or a multi-letter unit)."""
        for c in piece:
            st = self._extend(st, prev_char, c)
            if st is None:
                return None
            prev_char = c
        return st

    def decode(self, lp: np.ndarray, ctx=("<s>", "<s>"), nbest=20):
        """lp: (T, V) log-probabilities. Returns list of dict(text, score, am, lm) sorted by score.

        Prefixes are nodes of a trie over CTC symbols (node 0 = empty), so multi-letter
        units and single characters are handled alike."""
        if self.temp != 1.0:
            lp = lp * self.temp
            lp = lp - np.logaddexp.reduce(lp, axis=1, keepdims=True)     # a constant per frame: only char_floor sees it
        T, V = lp.shape
        parent, sym, child = [-1], [0], {}
        info = [(0.0, 0, tuple(ctx), "", False)]
        la = [0.0]
        lastch = [None]
        beam = {0: (0.0, NEG)}
        order = np.argsort(-lp[:, 1:], axis=1)[:, : self.max_chars] + 1
        for t in range(T):
            row = lp[t]
            cands = [int(ci) for ci in order[t] if row[ci] > self.char_floor]
            rb = float(row[0])
            new = defaultdict(lambda: [NEG, NEG])
            for node, (pb, pnb) in beam.items():
                ptot = lse(pb, pnb)
                n = new[node]
                n[0] = lse(n[0], ptot + rb)
                last = sym[node]
                if node:
                    n[1] = lse(n[1], pnb + float(row[last]))
                st = info[node]
                for ci in cands:
                    p = (pb if ci == last else ptot) + float(row[ci])
                    if p <= NEG / 2:
                        continue
                    nn = child.get((node, ci))
                    if nn is None:
                        piece = ITOS[ci]
                        nn = len(parent)
                        child[(node, ci)] = nn
                        parent.append(node); sym.append(ci)
                        info.append(self._extend_piece(st, lastch[node], piece))
                        la.append(self._ahead(info[-1]) if self.lookahead else 0.0)
                        lastch.append(piece[-1])
                    if info[nn] is None:
                        continue
                    n2 = new[nn]
                    n2[1] = lse(n2[1], p)
            scored = sorted(((lse(v[0], v[1]) + info[k][0] + la[k], k) for k, v in new.items()), reverse=True)[: self.beam]
            beam = {k: tuple(new[k]) for _, k in scored}
        # A reading that ends in a space says "another word follows here" without naming it.  Its text is
        # listed without the space, so it used to win with the score of a line it does not contain, over
        # the readings that do name the last word.  No training target ends in a space.
        if not self.final_space:
            beam = {k: v for k, v in beam.items() if lastch[k] != " "} or beam
        out = []
        for node, (pb, pnb) in beam.items():
            st = self._finish_word(info[node])
            am = lse(pb, pnb)
            ps, k = [], node
            while k > 0:
                ps.append(ITOS[sym[k]]); k = parent[k]
            out.append(dict(text="".join(reversed(ps)).strip(), am=am, lm=st[0], score=am + st[0], ctx=close_ctx(st[2])))
        out.sort(key=lambda d: -d["score"])
        if self.members is not None:     # keys -> words (the language model chooses among words written alike)
            for d in out:
                d["keys"] = d["text"]
                d["text"] = self.members.expand(d["text"], ctx)
        # the same text can be reached by different symbol sequences: keep the best
        seen, res = {}, []
        for d in out:
            if d["text"] in seen:
                continue
            seen[d["text"]] = 1
            res.append(d)
        return res[:nbest]


DEFAULTS = dict(alpha=0.6, beta=1.5, beam=32, oov_base=-8.0, oov_char=-1.5, general_top=None, gen_pen=0.0)


def general_only(lm_dir: str):
    import json
    return {w for w, src in json.load(open(f"{lm_dir}/lexicon.json")).items() if src == ["general"]}


def lexicon_words(lm_dir: str, general_top=None, freq_list="/project/data/ext/freq/de_full.txt"):
    """Words of the lexicon.  `general_top` keeps, of the words that are known only from the
    general frequency list, the N most frequent (None = all); words from the manuscript's
    domain (Bernays transcriptions, logic articles, dictionary) are always kept."""
    import json
    lex = json.load(open(f"{lm_dir}/lexicon.json"))
    if general_top is None:
        return set(lex)
    rank = {}
    for i, ln in enumerate(open(freq_list, encoding="utf-8")):
        q = ln.split()
        if len(q) == 2:
            rank.setdefault(q[0].lower().replace("ß", "ss"), i)
    return {w for w, src in lex.items() if src != ["general"] or rank.get(w, 10 ** 9) < general_top}


def decoder_settings(lm_dir: str, **override):
    """Tuned settings (config/decoder.json, written by src/htr/tune.py; a decoder.json next to the
    language model takes precedence) over the defaults; explicit values win."""
    import json, os
    kw = dict(DEFAULTS)
    f = f"{lm_dir}/decoder.json"
    if not os.path.exists(f):
        f = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "config", "decoder.json")
    if os.path.exists(f):
        kw.update({k: v for k, v in json.load(open(f)).get("best", {}).items() if k in kw or k in ("max_chars", "char_floor", "lookahead", "final_space", "temp")})
    kw.update({k: v for k, v in override.items() if v is not None})     # None = "not given"; for all words pass general_top=10**9
    return kw


def load_decoder(lm_dir: str, **override):
    from lm.ngram import Mix
    kw = decoder_settings(lm_dir, **override)
    top = kw.pop("general_top", None)
    from htr.charset import signs_on
    if signs_on():
        from htr.signs import Members, reduce_word
        mem = Members(Mix.load(f"{lm_dir}/lm.pkl"), lexicon_words(lm_dir, top))
        gen = general_only(lm_dir)
        dec = Decoder(mem, Lexicon(mem.keys(), {k for k, v in mem.members.items() if all(w in gen for w in v)}), **kw)
        dec.members = mem
        return dec
    return Decoder(Mix.load(f"{lm_dir}/lm.pkl"), Lexicon(lexicon_words(lm_dir, top), general_only(lm_dir)), **kw)


def confusion(nbest, temperature=1.0, max_alts=4):
    """Token-level alternatives of the 1-best from the n-best list.
    Returns list of (token, posterior, [(alt, posterior), ...])."""
    import difflib
    if not nbest:
        return []
    sc = np.array([d["score"] for d in nbest]) / temperature
    post = np.exp(sc - sc.max()); post /= post.sum()
    best = nbest[0]["text"].split()
    slots = [defaultdict(float) for _ in best]
    for d, p in zip(nbest, post):
        hyp = d["text"].split()
        sm = difflib.SequenceMatcher(a=best, b=hyp, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1):
                    slots[i1 + k][best[i1 + k]] += p
            elif tag == "replace":
                if i2 - i1 == j2 - j1:
                    for k in range(i2 - i1):
                        slots[i1 + k][hyp[j1 + k]] += p
                else:
                    alt = " ".join(hyp[j1:j2])
                    for k in range(i1, i2):
                        slots[k][alt if k == i1 else "∅"] += p
            elif tag == "delete":
                for k in range(i1, i2):
                    slots[k]["∅"] += p
            # insertions are attached to no slot
    out = []
    for w, s in zip(best, slots):
        alts = sorted(((a, q) for a, q in s.items() if a != w), key=lambda x: -x[1])[:max_alts]
        out.append((w, float(s.get(w, 0.0)), [(a, float(q)) for a, q in alts if q > 0.02]))
    return out
