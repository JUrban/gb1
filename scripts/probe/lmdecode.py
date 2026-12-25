"""End to end WITH context: word-trigram beam search over keys, then keys -> words.  python lmdecode.py RUNPATTERN...
C++ search of data/agents/decoder/fast.cpp with one more letter (V); the language model sees a key as the sum of its words (as htr.signs.Members does
for r1).  Same decoder settings (config/decoder.json) for every scheme: they were tuned for spelling.  Every line starts with an empty context."""
import ctypes as C, glob, json, math, os, re, sys
sys.path.insert(0, "/project/data/agents/probe")
import numpy as np
from collections import Counter
from items import bernays, OUT
from schemes import reduce_token, _TOK
from htr.charset import CHARS
from htr.decode import lexicon_words
from lm.ngram import Mix
from score import words_of, align, core
import editdistance
lib = C.CDLL(f"{OUT}/fast_v.so"); CB = C.CFUNCTYPE(C.c_double, C.c_int, C.c_int, C.c_int); lib.lex_new.restype = C.c_void_p
class Cfg(C.Structure):
    _fields_ = [(x, C.c_double) for x in "alpha beta obase ochar floor genpen bonus".split()] + [(x, C.c_int) for x in "beam maxc look dummy".split()]
A = CHARS[:30] + ["V"] + CHARS[30:]                                   # symbol i+1 of the search
OLD = [0] + [(CHARS + ["V"]).index(c) + 1 for c in A]                 # its column in the head's output
SENT = np.array([0] + [c in ".!?:;" for c in A], np.uint8)
P = lambda a: a.ctypes.data_as(C.c_void_p)
class Search:
    def __init__(self, lm, words, scheme):
        self.lm = lm; self.mem = {}
        for w in words:
            self.mem.setdefault(reduce_token(w, scheme) if w.isalpha() else w, []).append(w)
        self.uni = {k: max(v, key=lambda w: lm.logp(w, ())) for k, v in self.mem.items()}
        W = sorted(k for k in self.mem if re.fullmatch("[a-zäöüV]+", k)); N = len(W); LET = {c: i for i, c in enumerate(A[1:31])}
        self.tok = W + [None] + A; self.tok += [None] * (N + 100 - len(self.tok)) + ["<s>", "<unk>"]
        self.s = np.array([LET[c] for w in W for c in w], np.uint8); self.n = np.array([len(w) for w in W], np.int32); g = np.zeros(N, np.uint8)
        self.cb = CB(lambda a, b, w: self.logp(self.tok[w], (self.tok[a], self.tok[b])))
        self.p = lib.lex_new(N, P(self.s), P(self.n), P(g), self.cb)
        u = np.array([self.logp(w, ()) for w in W]); lib.lex_ahead(C.c_void_p(self.p), P(u), P(self.s), P(self.n), C.c_double(lm.logp("<unk>", ())))
        self.S, self.U = N + 100, N + 101
        b = json.load(open("/project/config/decoder.json"))["best"]; self.temp = b["temp"]
        self.c = Cfg(b["alpha"], b["beta"], b["oov_base"], b["oov_char"], math.log(1e-3), 0, 0, b["beam"], b["max_chars"], 1, 0)
    def logp(self, k, ctx):
        c = tuple(self.uni.get(x, x) for x in ctx); m = self.mem.get(k)
        if not m: return self.lm.logp(k, c)
        return self.lm.logp(m[0], c) if len(m) == 1 else math.log(sum(math.exp(self.lm.logp(w, c)) for w in m))
    def expand(self, text):
        beams = [(0.0, ("<s>", "<s>"), [])]
        for t in re.findall(r"[a-zäöüV]+|[^a-zäöüV\s]|\s+", text):
            if t.isspace(): beams = [(s, c, o + [t]) for s, c, o in beams]; continue
            beams = sorted(((s + self.lm.logp(w, c), (c[-1], w), o + [w]) for s, c, o in beams for w in self.mem.get(t, [t])), key=lambda b: -b[0])[:8]
        return "".join(beams[0][2])
    def decode(self, lp):
        lp = lp[:, OLD] * self.temp; lp = lp - np.logaddexp.reduce(lp, axis=1, keepdims=True); lp = np.ascontiguousarray(lp, np.float32); T, V = lp.shape; M = 8; cap = T + 1
        tx = np.zeros((M, cap), np.uint8); tl = np.zeros(M, np.int32); am = np.zeros(M); lm = np.zeros(M); cx = np.zeros((M, 2), np.int32)
        n = lib.decode(C.c_void_p(self.p), C.byref(self.c), P(lp), T, V, P(SENT), self.S, self.S, M, cap, P(tx), P(tl), P(am), P(lm), P(cx))
        R = ["".join(A[x - 1] for x in tx[i, :tl[i]]) for i in range(n)]
        R = [r for r in R if not r.endswith(" ")] or R                 # as final_space = false
        return self.expand(R[0].strip()) if R else ""
if __name__ == "__main__":
    I = bernays(); names = sorted({os.path.basename(f)[:-5] for p in sys.argv[1:] for f in glob.glob(f"{OUT}/runs/{p}.json")})
    os.makedirs(f"{OUT}/decoded", exist_ok=True)
    todo = [json.load(open(f"{OUT}/runs/{n}.json")) for n in names if not os.path.exists(f"{OUT}/decoded/{n}.json")]
    for k, s in sorted({(r["fold"], r["scheme"]) for r in todo}):
        d = f"/project/models/cv/lmb_f{k}"; S = Search(Mix.load(f"{d}/lm.pkl"), lexicon_words(d, 20000), s)
        for r in [r for r in todo if (r["fold"], r["scheme"]) == (k, s)]:
            Z = np.load(f"{OUT}/runs/{r['name']}.npz"); cnt = Counter(m.group(2) for i in r["train_items"] for t in I[i]["text"].split() for m in [_TOK.match(t)] if m)
            words, lines, rd = [], [], {}
            for i in Z.files:
                ref = " ".join(I[int(i)]["text"].split()); h = S.decode(Z[i].astype(np.float64)); rd[i] = h
                R, H = ref.split(), h.split(); al = align(R, H); lines.append([int(i), editdistance.eval(R, H), len(R), editdistance.eval(ref, h), len(ref)])
                words += [[int(i), w, cnt[w], int(al[j] is not None and core(H[al[j]]) == w)] for j, w in words_of(ref)]
            json.dump(dict({x: r[x] for x in r if x not in ("read", "train_items")}, words=words, lines=lines, read=rd), open(f"{OUT}/decoded/{r['name']}.json", "w"), ensure_ascii=False)
            print(r["name"], "WER", round(sum(l[1] for l in lines) / sum(l[2] for l in lines), 3), "words right", round(np.mean([w[3] for w in words]), 3), "never", round(np.mean([w[3] for w in words if w[2] == 0] or [0]), 3), flush=True)
