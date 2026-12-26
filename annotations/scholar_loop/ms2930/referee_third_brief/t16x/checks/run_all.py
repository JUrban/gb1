"""Referee's own checks; uses neither proof/checks nor tools/.
Formulas: ('p',name,args) prime; ('n',f); ('&','v','>','=',f,g); ('A'/'E',x,f).  Bound letters x,y,z; all others free."""
import itertools as it, random
n = 0
def J(ok, text):
    global n; n += 1; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {text}")
BO = "xyz"; OPS = {"&": lambda p, q: p and q, "v": lambda p, q: p or q, ">": lambda p, q: (not p) or q, "=": lambda p, q: p == q}
p = lambda nm, *a: ("p", nm, a)
def sub(f, m):
    if f[0] == "p": return ("p", f[1], tuple(m.get(t, t) for t in f[2]))
    if f[0] in "AE": return (f[0], f[1], sub(f[2], {k: v for k, v in m.items() if k != f[1]}))
    return (f[0],) + tuple(sub(g, m) for g in f[1:])
def lets(f):
    if f[0] == "p": return set(f[2])
    if f[0] in "AE": return {f[1]} | lets(f[2])
    return set().union(*map(lets, f[1:]))
def wff(f, sc=()):
    if f[0] == "p": return all(t in sc for t in f[2] if t in BO)
    if f[0] in "AE": return f[1] not in sc and wff(f[2], sc + (f[1],))
    return all(wff(g, sc) for g in f[1:])
def put(K, X, a=("a",)):
    """X(t) for every H(t), literally (no renaming)"""
    if K[0] == "p": return sub(X, dict(zip(a, K[2]))) if K[1] == "H" else K
    if K[0] in "AE": return (K[0], K[1], put(K[2], X, a))
    return (K[0],) + tuple(put(g, X, a) for g in K[1:])
def hasH(K): return K[1] == "H" if K[0] == "p" else any(hasH(g) for g in K[1:] if isinstance(g, tuple))
def ev(f, I, e, D):
    k = f[0]
    if k == "p": return I[f[1]][tuple(e[t] for t in f[2])]
    if k == "n": return not ev(f[1], I, e, D)
    if k == "A": return all(ev(f[2], I, {**e, f[1]: d}, D) for d in D)
    if k == "E": return any(ev(f[2], I, {**e, f[1]: d}, D) for d in D)
    return OPS[k](ev(f[1], I, e, D), ev(f[2], I, e, D))
def ar(f):
    if f[0] == "p": return {f[1]: len(f[2])}
    return {k: v for g in f[1:] if isinstance(g, tuple) for k, v in ar(g).items()}
def valid(f, N):
    a = ar(f); fr = sorted(t for t in lets(f) if t not in BO)
    for d in range(1, N + 1):
        D = range(d); tup = {k: list(it.product(D, repeat=v)) for k, v in a.items()}
        for vals in it.product(*[it.product((False, True), repeat=len(tup[k])) for k in a]):
            I = {k: dict(zip(tup[k], v)) for k, v in zip(a, vals)}
            if not all(ev(f, I, dict(zip(fr, e)), D) for e in it.product(D, repeat=len(fr))): return False
    return True
def layer(fs, qs=True):
    out = list(fs) + [("n", f) for f in fs] + [(o, f, g) for o in OPS for f in fs for g in fs]
    if qs: out += [(q, x, sub(f, {c: x})) for q in "AE" for c, x in (("a", "x"), ("b", "y")) for f in fs if x not in lets(f)]
    return list(dict.fromkeys(out))

# 1 propositional statement, all contexts
A, B, C, H = p("A"), p("B"), p("C"), p("H")
cs = [K for K in layer(layer([H, C], False), False) if hasH(K)]
J(all(valid((">", ("=", A, B), ("=", put(K, A), put(K, B))), 1) for K in cs), f"(A~B)->(K[A]~K[B]) identical for all {len(cs)} propositional contexts in H, C up to depth 2")

# 2 the statement with quantifiers, literal replacement of pairs that have bound letters of their own
R = lambda s, t: p("R", s, t)
A1 = ("n", ("A", "z", ("n", R("z", "a")))); B1 = ("E", "z", R("z", "a")); Bx = ("E", "x", R("x", "a"))
ks = [K for K in layer(layer([p("H", "a"), p("H", "b"), p("C", "a")])) if hasH(K)]
r = random.Random(5); pick = r.sample(ks, 1200)
J(valid(("=", A1, B1), 2) and all(wff(put(K, A1)) and wff(put(K, B1)) and valid(("=", put(K, A1), put(K, B1)), 2) for K in pick),
  f"not-(z)not-R(z,a) for (Ez)R(z,a): result valid in 1 and 2 things for a sample of {len(pick)} of the {len(ks)} contexts of depth up to 2")
one = r.sample([K for K in ks if "x" in lets(K)], 1200)
good = [K for K in one if wff(put(K, Bx))]; ill = [K for K in one if not wff(put(K, Bx))]
J(good and all(valid(("=", put(K, A1), put(K, Bx)), 2) for K in good), f"with (Ex)R(x,a) for B: valid for the {len(good)} sampled contexts where K[B] is a formula")
badn = sum(not valid(("=", put(K, A1), put(K, Bx)), 2) for K in ill)
J(badn > 0, f"and refuted for {badn} of the {len(ill)} where K[B] is no formula: the hypothesis on K[B] is needed")

# 3 an own checker and an own builder: propositional consequence, the two axioms, the two schemata, insertion
def primes(f, s):
    if f[0] in "pAE": s.add(f)
    else: [primes(g, s) for g in f[1:]]
    return s
def tv(f, v): return v[f] if f[0] in "pAE" else (not tv(f[1], v)) if f[0] == "n" else OPS[f[0]](tv(f[1], v), tv(f[2], v))
def conseq(ps, f):
    s = set(); [primes(g, s) for g in ps + [f]]; s = list(s)
    return all(tv(f, v) or not all(tv(g, v) for g in ps) for t in it.product((False, True), repeat=len(s)) for v in [dict(zip(s, t))])
def check(L, giv, goal, xcond=True):
    for i, (f, w) in enumerate(L):
        k = w[0]; ok = False
        if k == "giv": ok = f == giv
        elif k == "pc": ok = all(j < i for j in w[1]) and conseq([L[j][0] for j in w[1]], f)
        elif k == "ins": ok = w[1] < i and f == sub(L[w[1]][0], w[2]) and not any(t in BO for q in w[2].items() for t in q)
        elif k == "axA": ok = f[0] == ">" and f[1][0] == "A" and w[1] not in BO and f[2] == sub(f[1][2], {f[1][1]: w[1]})
        elif k == "axE": ok = f[0] == ">" and f[2][0] == "E" and w[1] not in BO and f[1] == sub(f[2][2], {f[2][1]: w[1]})
        elif k in ("scA", "scE") and w[1] < i:
            _, l, h = L[w[1]][0]; a, x = w[2:]; side, body = (l, h) if k == "scA" else (h, l)
            q = (k[2], x, sub(body, {a: x}))
            if a in lets(side): return f"a in side, line {i}"
            if xcond and x in lets(body): return f"x in body, line {i}"
            ok = f == ((">", side, q) if k == "scA" else (">", q, side))
        if not ok: return f"line {i}"
    return True if L[-1][0] == goal else "goal"
def build(K, X, Y, args=("a",)):
    L = [(("=", X, Y), ("giv",))]; c = [0]
    def add(f, w): L.append((f, w)); return len(L) - 1
    def go(K):
        F, G = put(K, X, args), put(K, Y, args); E = ("=", F, G)
        if not hasH(K): return add(E, ("pc", []))
        if K[0] == "p": return add(E, ("ins", 0, dict(zip(args, K[2]))))
        if K[0] not in "AE": return add(E, ("pc", [go(g) for g in K[1:]]))
        c[0] += 1; a = f"n{c[0]}"; q, x, k1 = K; k1 = sub(k1, {x: a}); i = go(k1); f1, g1 = put(k1, X, args), put(k1, Y, args); two = []
        for s, t, S, T in ((f1, g1, F, G), (g1, f1, G, F)):
            if q == "A": h = add((">", S, s), ("axA", a)); m = add((">", S, t), ("pc", [h, i])); two.append(add((">", S, T), ("scA", m, a, x)))
            else: h = add((">", t, T), ("axE", a)); m = add((">", s, T), ("pc", [h, i])); two.append(add((">", S, T), ("scE", m, a, x)))
        return add(E, ("pc", two))
    go(K); return L, ("=", put(K, X, args), put(K, Y, args))
def run(K, X, Y, args=("a",)): L, g = build(K, X, Y, args); return check(L, ("=", X, Y), g)
J(all(run(K, p("A", "a"), p("B", "a")) is True for K in ks), f"own derivation, own checker: all {len(ks)} contexts of depth up to 2 with H(a), H(b), C(a)")
def rnd(d, fr, bd):
    if d == 0: return p(r.choice("HHC"), r.choice(fr), r.choice(fr))
    k = r.choice("n&v>=AEAE" if bd else "n&v>=")
    if k == "n": return (k, rnd(d - 1, fr, bd))
    if k in "AE": return (k, bd[0], rnd(d - 1, fr + [bd[0]] * 2, bd[1:]))
    return (k, rnd(d - 1, fr, bd), rnd(r.randint(0, min(1, d - 1)), fr, bd))
rs = [K for K in (rnd(r.randint(4, 6), ["a", "b", "c"], ["x", "y", "z"]) for _ in range(400)) if hasH(K)]
J(all(run(K, p("A", "a", "b"), p("B", "a", "b"), ("a", "b")) is True for K in rs), f"the same for {len(rs)} random contexts of depth 4 to 6, H with two places")

# 4 the reason given in case 7
K1 = p("H", "x"); G1a = put(sub(K1, {"x": "n1"}), Bx)
J("x" not in lets(sub(K1, {"x": "n1"})) and "x" in lets(G1a), "case 7: K1(x)=H(x), B=(Ex)R(x,a): a new letter was put for x throughout K1(x), and x is still in G1(a)")
L = build(("A", "x", K1), A1, Bx)[0][:5]; g = L[4][0]; v = check(L, ("=", A1, Bx), g); w = check(L, ("=", A1, Bx), g, xcond=False)
J(L[4][1][0] == "scA" and v == "x in body, line 4" and w is True and not valid(g, 2), "there the schema is refused, and only because x is in G1(a); without that proviso (x)F1(x) -> (x)(Ex)R(x,x), false in 2 things, would come out")
J(all((not wff(put(("A", "x", k), Y))) or "x" not in lets(put(sub(k, {"x": "n1"}), Y)) for K in ks if K[0] in "AE" and K[1] == "x" for k in [K[2]] for Y in (B1, Bx, p("B", "a"))),
  "repair: whenever (x)K1(x)[B] is a formula, x is not in G1(a) (all contexts (x)K1, (Ex)K1 of the list, three B)")

# 5 case 3 and the condition
F1, F2, G1, G2 = (p(s) for s in ("F1", "F2", "G1", "G2")); e1, e2 = ("=", F1, G1), ("=", F2, G2)
l3 = ("=", ("&", F2, G1), ("&", G2, G1))
J(conseq([e2], l3) and not conseq([e1], l3), "case 3: the third link needs the second induction hypothesis F2~G2, not F1~G1")
J(not valid(("=", A, B), 1) and not valid((">", ("=", p("A", "a"), p("B", "a")), ("=", ("A", "x", p("A", "x")), ("A", "x", p("B", "x")))), 2),
  "without 'A~B provable' false; behind (x) no implication")
