"""Referee's checks.  Own representation and evaluator; only J10 runs the first reader's program, to see what it refuses.
Formulas: ("p", name, args), ("n", f), ("&"|"v"|">"|"=", f, g), ("A"|"E", x, f).  Bound letters x y z, free letters a b c."""
import itertools, os, sys
n = 0
def J(ok, text):
    global n; n += 1; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {text}")
OPS = {"&": lambda p, q, m: p & q, "v": lambda p, q, m: p | q, ">": lambda p, q, m: (m ^ p) | q, "=": lambda p, q, m: m ^ p ^ q}
Q = ("A", "E"); BOUND = "xyzuvw"

# ---- 1. propositional: closure, hence contexts of any depth, in H and two side letters
M = 15; rows = list(itertools.product((0, 1), repeat=2))            # rows of (H, C); a context is its table on them
tab = lambda f: sum(f(*r) << i for i, r in enumerate(rows))
S = {tab(lambda h, c: h), tab(lambda h, c: c)}
while True:
    T = S | {M ^ s for s in S} | {o(s, t, M) for o in OPS.values() for s in S for t in S}
    if T == S: break
    S = T
val = lambda t, h, c: t >> rows.index((h, c)) & 1
J(all(val(t, x, c) == val(t, y, c) for t in S for x in (0, 1) for y in (0, 1) for c in (0, 1) if x == y) and len(S) == 16
  and any(val(t, 0, c) != val(t, 1, c) for t in S for c in (0, 1)),
  f"propositional contexts of every depth (closure reached: {len(S)} functions of H, C): (A~B) -> (K[A]~K[B]) is identical")

# ---- 2. the propositional cases, link by link, from exactly the lines they cite
def follows(prem, concl):
    return all(concl(*v) for v in itertools.product((0, 1), repeat=4) if all(p(*v) for p in prem))   # v = F1 G1 F2 G2
e1, e2 = (lambda f, g, h, k: f == g), (lambda f, g, h, k: h == k)
ok = follows([e1], lambda f, g, h, k: (1 - f) == (1 - g))
for o in (lambda p, q: p & q, lambda p, q: p | q):
    ok &= follows([e1], lambda f, g, h, k: o(f, h) == o(g, h)) and follows([], lambda f, g, h, k: o(g, h) == o(h, g))
    ok &= follows([e2], lambda f, g, h, k: o(h, g) == o(k, g)) and follows([], lambda f, g, h, k: o(k, g) == o(g, k))
im = lambda p, q: (1 - p) | q
ok &= follows([], lambda f, g, h, k: im(f, h) == ((1 - f) | h)) and follows([e1, e2], lambda f, g, h, k: im(f, h) == im(g, k))
ok &= follows([], lambda f, g, h, k: (f == h) == bool(im(f, h) & im(h, f))) and follows([e1, e2], lambda f, g, h, k: (f == h) == (g == k))
J(ok and not follows([e1], lambda f, g, h, k: (f & h) == (g & k)), "cases 2-6: every link follows from the line(s) it cites (control: one premise is not enough for &)")

# ---- 3. predicate contexts
def put(f, m):
    if f[0] == "p": return ("p", f[1], tuple(m.get(t, t) for t in f[2]))
    if f[0] in Q: return (f[0], f[1], put(f[2], {k: v for k, v in m.items() if k != f[1]}))
    return (f[0],) + tuple(put(g, m) for g in f[1:])
def letters(f):
    if f[0] == "p": return set(f[2])
    if f[0] in Q: return {f[1]} | letters(f[2])
    return set().union(*(letters(g) for g in f[1:]))
def formula(f, over=()):
    if f[0] == "p": return all(t not in BOUND or t in over for t in f[2])
    if f[0] in Q: return f[1] not in over and formula(f[2], over + (f[1],))
    return all(formula(g, over) for g in f[1:])
def has(f): return f[1] == "H" if f[0] == "p" else has(f[2]) if f[0] in Q else any(has(g) for g in f[1:])
def rep(k, X):                                                   # X has the displayed letter a; literal putting-in
    if k[0] == "p": return put(X, {"a": k[2][0]}) if k[1] == "H" else k
    if k[0] in Q: return (k[0], k[1], rep(k[2], X))
    return (k[0],) + tuple(rep(g, X) for g in k[1:])
# all structures with two things for R (two places) and Q (one place): 64, one bit each
STR = [(r, q) for r in range(16) for q in range(4)]; FULL = (1 << 64) - 1
RB = {(i, j): sum(1 << s for s, (r, q) in enumerate(STR) if r >> (2 * i + j) & 1) for i in (0, 1) for j in (0, 1)}
QB = {i: sum(1 << s for s, (r, q) in enumerate(STR) if q >> i & 1) for i in (0, 1)}
def ev(f, e):
    if f[0] == "p":
        v = [e[t] for t in f[2]]; return RB[v[0], v[1]] if f[1] == "R" else QB[v[0]]
    if f[0] == "n": return FULL ^ ev(f[1], e)
    if f[0] in Q:
        p, q = (ev(f[2], {**e, f[1]: i}) for i in (0, 1)); return p & q if f[0] == "A" else p | q
    return OPS[f[0]](ev(f[1], e), ev(f[2], e), FULL)
ENV = [{"a": i, "b": j} for i in (0, 1) for j in (0, 1)]
same = lambda f, g: all(ev(f, e) == ev(g, e) for e in ENV)
Hp = lambda t: ("p", "H", (t,)); R = lambda s, t: ("p", "R", (s, t))
def grow(fs, side):
    out = list(fs) + [("n", f) for f in fs] + [(o, f, g) for o in OPS for f in fs for g in side]
    out += [(q, x, put(f, {t: x})) for q in Q for t, x in (("a", "x"), ("b", "y"), ("a", "y")) for f in fs if x not in letters(f)]
    return list(dict.fromkeys(out))
base = [Hp("a"), Hp("b"), ("p", "Q", ("a",))]
K = [k for k in grow(grow(grow(base, base), base[:2]), base[:1]) if has(k)]
A = ("n", ("A", "z", ("n", R("z", "a")))); B = ("E", "x", R("x", "a"))   # provably equivalent; B has the bound letter x
assert same(A, B) and all(formula(k) for k in K)
good = [k for k in K if formula(rep(k, A)) and formula(rep(k, B))]; bad = [k for k in K if not formula(rep(k, B))]
J(len(good) > 1000 and all(same(rep(k, A), rep(k, B)) for k in good),
  f"theorem: {len(good)} contexts up to depth 3, A = not-(z)not-R(z,a), B = (Ex)R(x,a), results formulas: S, T agree in all structures of 2 things")
w = [k for k in bad if not same(rep(k, A), rep(k, B))]
J(len(w) > 0 and ("A", "x", Hp("x")) in w, f"of the {len(bad)} contexts where T is no formula, {len(w)} give S, T of different value: the condition on T is needed")

# ---- 4. step 7: 'x is not in G1(a), because a was put for x throughout K1(x)'
K1 = Hp("x"); K1a = put(K1, {"x": "c"}); G1a = rep(K1a, B); F1a = rep(K1a, A)
J("x" not in letters(K1a) and formula(F1a) and formula(G1a) and same(A, B) and "x" in letters(G1a),
  "step 7, the reason as given fails: K1(x) = H(x), a put for x throughout, F1(a), G1(a) formulas, F1(a)~G1(a) valid, yet x is in G1(a) = (Ex)R(x,a)")
xF, xG = ("A", "x", rep(K1, A)), ("A", "x", rep(K1, B))
ent = lambda f, g, e: ev(f, e) & (FULL ^ ev(g, e)) == 0
J(all(ent(xF, put(B, {"a": t}), e) for t in "ab" for e in ENV) and not all(ent(xF, xG, e) for e in ENV),
  "and it matters: (x)F1(x) -> G1(a) is valid there, the line the schema would give, (x)F1(x) -> (x)(Ex)R(x,x), is false in 2 things")
def nodes(k):
    if k[0] in Q: yield k; yield from nodes(put(k[2], {k[1]: "c" + k[1]}))
    elif k[0] != "p":
        for g in k[1:]: yield from nodes(g)
cnt = 0; ok = True
for k in good:
    for q in nodes(k):
        x = q[1]; ka = put(q[2], {x: "d"})
        for X in (A, B):
            cnt += 1; g = rep(ka, X)
            ok &= formula((q[0], x, rep(q[2], X))) and x not in letters(g) and formula(g) and put(rep(q[2], X), {x: "d"}) == g
J(ok and cnt > 1000, f"the gap closes: with K[A], K[B] formulas (hypothesis, p. 63 r21) x is in neither F1(a) nor G1(a), at all {cnt} quantifier places of those contexts")

# ---- 5. case 1: several letters put in at once, by single insertions (p. 63 r13)
X = R("a", "b"); sim = put(X, {"a": "b", "b": "a"})
J(put(put(X, {"a": "b"}), {"b": "a"}) != sim and put(put(put(X, {"a": "c"}), {"b": "a"}), {"c": "b"}) == sim,
  "case 1: putting b, a for a, b at once is got by single insertions through a new letter (not without one)")
# ---- 6. rule, not implication
Pa, Qa = R("a", "a"), ("p", "Q", ("a",))
imp = (">", ("=", Pa, Qa), ("=", ("A", "x", put(Pa, {"a": "x"})), ("A", "x", put(Qa, {"a": "x"}))))
J(any(ev(imp, e) != FULL for e in ENV), "behind a quantifier (A(a)~B(a)) -> ((x)A(x)~(x)B(x)) is not valid: the theorem is a rule for provable ~")
# ---- 7. the first reader's checker on the case the wording of step 7 misses
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "..", "proof", "checks"))
import calculus as C
r = C.derive(C.P("all x. H(x)"), C.P("ex y. R(y,a)"), C.P("ex x. R(x,a)"), ("a",))[0]
J(isinstance(r, str), f"the first reader's checker refuses the derivation in the clashing case ({r})")
