"""A small proof checker for statements about ARBITRARY normal sets.

Terms are rational functions with rational coefficients in variables that stand for positive rationals (class of pairs
under equality), for natural numbers from 0, or for magnitudes.  Propositions:
  in(S,t) ni(S,t)   t is / is not in the set S        lt le eq   between terms        sub(A,B)   A is part of B
A Ctx holds facts and one goal.  Facts enter only by the rules below; Err is raised when a step is not justified.
Arithmetic: b-a must equal  sum coef*prod(differences of facts) + rest,  coef and rest visibly positive (all coefficients
positive); eq-facts may have any coef.  With magnitudes every summand has degree 1 in them (ordered Q-vector space).
"""
import sympy as sp

class Err(Exception): pass
NAT, MAG = set(), set()          # names of naturals from 0 / of magnitudes; every other variable is a positive rational
_n = [0]
def fresh(p, kind=None):
    _n[0] += 1; v = sp.Symbol(f"{p}_{_n[0]}")
    if kind == "nat": NAT.add(v)
    if kind == "mag": MAG.add(v)
    return v
S_ = sp.sympify
def zero(x): return sp.cancel(sp.together(S_(x))) == 0
def nd(x):
    n, d = sp.fraction(sp.cancel(sp.together(S_(x)))); return sp.expand(n), sp.expand(d)
def _sign(p):                     # 1 positive, 0 nonnegative, None unknown
    if p == 0: return 0
    g = sorted(p.free_symbols, key=str)
    if not g: return 1 if p > 0 else None
    T = sp.Poly(p, *g).terms()
    if any(not c.is_Rational or c < 0 for _, c in T): return None
    return 1 if any(all(not (e and v in NAT) for e, v in zip(m, g)) for m, _ in T) else 0
def sign(x):
    n, d = nd(x)
    for s in (1, -1):
        if _sign(sp.expand(s * d)) == 1: return _sign(sp.expand(s * n))
    return None
def mdeg(x):                      # degree in magnitudes: 0, 1; Err if not homogeneous or a magnitude is divided by
    n, d = nd(x)
    if d.free_symbols & MAG: raise Err("division by a magnitude")
    m = sorted(n.free_symbols & MAG, key=str)
    if not m: return 0
    D = {sum(e) for e, _ in sp.Poly(n, *m).terms()}
    if D != {1}: raise Err("not linear in magnitudes")
    return 1

IN = lambda S, t: ("in", S, S_(t))
NI = lambda S, t: ("ni", S, S_(t))
LT = lambda a, b: ("lt", S_(a), S_(b))
LE = lambda a, b: ("le", S_(a), S_(b))
EQ = lambda a, b: ("eq", S_(a), S_(b))
SUB = lambda A, B: ("sub", A, B)
EX = lambda f: ("ex", f)          # there is a positive rational w with all of f(w)
NEG = {"in": "ni", "ni": "in"}
def neg(p):
    if p[0] in NEG: return (NEG[p[0]],) + p[1:]
    if p[0] == "lt": return LE(p[2], p[1])
    if p[0] == "le": return LT(p[2], p[1])
    raise Err("no negation")

# ---- sets: a symbol, or a definition  z in S  <->  there are w1..wk with conds(z,w)
sym = lambda n: ("sym", n)
Sum = lambda A, B: ("sum", A, B);     Prod = lambda A, B: ("prod", A, B)
Below = lambda a: ("below", S_(a));   E = Below(1)
Diff = lambda N, M: ("diff", N, M);   Inv = lambda M: ("inv", M)
Meas = lambda al, be: ("meas", al, S_(be));  Root2 = ("root2",)
DEFS = {
    "sum":   (2, lambda S, z, w: [IN(S[1], w[0]), IN(S[2], w[1]), EQ(z, w[0] + w[1])]),
    "prod":  (2, lambda S, z, w: [IN(S[1], w[0]), IN(S[2], w[1]), EQ(z, w[0] * w[1])]),
    "below": (0, lambda S, z, w: [LT(z, S[1])]),
    "diff":  (1, lambda S, z, w: [NI(S[2], w[0]), IN(S[1], w[0] + z)]),
    "inv":   (1, lambda S, z, w: [NI(S[1], w[0]), LT(z * w[0], 1)]),
    "meas":  (0, lambda S, z, w: [LT(z * S[1], S[2])]),
    "root2": (0, lambda S, z, w: [LT(z * z, 2)]),
}
PROVED = set()                    # names of the theorems accepted so far

class Ctx:
    def __init__(s, facts=(), goal=None): s.f = list(facts); s.goal = goal; s.done = False
    # -- looking up
    def same(s, p, q):
        if p[0] != q[0]: return False
        if p[0] in ("in", "ni"): return p[1] == q[1] and zero(p[2] - q[2])
        if p[0] in ("lt", "le", "eq"): return zero(p[1] - q[1]) and zero(p[2] - q[2])
        return p == q
    def has(s, p):
        if any(s.same(p, q) for q in s.f): return True
        if p[0] == "lt": return sign(p[2] - p[1]) == 1
        if p[0] == "le": return sign(p[2] - p[1]) in (0, 1) or s.has(LT(p[1], p[2]))
        if p[0] == "eq": return zero(p[2] - p[1])
        return False
    def need(s, *ps):
        for p in ps:
            if not s.has(p): raise Err(f"not available: {p}")
    def pos(s, t):
        if mdeg(t): raise Err("a magnitude is no member")
        s.need(LT(0, t))
    def normal(s, S):
        k = S[0]
        if k == "sym": return True
        if k in ("sum", "prod"): return f"normal {k}" in PROVED and s.normal(S[1]) and s.normal(S[2])
        if k == "inv": return "normal inv" in PROVED and s.normal(S[1])
        if k == "below": return "normal below" in PROVED and not (S[1].free_symbols & (MAG | NAT)) and sign(S[1]) == 1
        if k == "root2": return "normal root2" in PROVED
        if k == "meas": return "normal meas" in PROVED and all(sign(x) == 1 and mdeg(x) == 1 for x in S[1:])
        if k == "diff":
            return "normal diff" in PROVED and s.normal(S[1]) and s.normal(S[2]) and s.has(SUB(S[2], S[1])) and \
                any(q[0] == "in" and q[1] == S[1] and s.has(NI(S[2], q[2])) for q in s.f)
        return False
    def nrm(s, S):
        if not s.normal(S): raise Err(f"not known to be normal: {S}")
    # -- arithmetic
    def _arith(s, a, b, cert):
        a, b = S_(a), S_(b); rest = b - a; strict = False; deg = mdeg(b - a) if not zero(b - a) else None
        for c, *facts in cert:
            c = S_(c); t = c; st = True; iseq = False
            for p in facts:
                if p[0] not in ("lt", "le", "eq"): raise Err("not an arithmetic fact")
                s.need(p); t *= p[2] - p[1]; iseq |= p[0] == "eq"; st &= p[0] == "lt"
            degs = mdeg(c) + sum(mdeg(p[2] - p[1]) for p in facts)
            if deg is None: deg = degs
            if degs != deg: raise Err("degree in magnitudes")
            if not iseq:
                if sign(c) != 1 and not s.has(LT(0, c)): raise Err(f"coefficient not positive: {c}")
                strict |= st
            rest -= t
        if zero(rest): return 1 if strict else 0
        if cert and deg is not None and mdeg(rest) != deg: raise Err("degree in magnitudes")
        g = sign(rest)
        if g is None: raise Err(f"arithmetic: rest {sp.cancel(rest)}")
        return 1 if strict or g == 1 else 0
    def lt(s, a, b, *cert):
        if s._arith(a, b, cert) != 1: raise Err("not strict")
        s.f.append(LT(a, b)); return LT(a, b)
    def le(s, a, b, *cert): s._arith(a, b, cert); s.f.append(LE(a, b)); return LE(a, b)
    def eq(s, a, b, *cert):
        r = S_(b) - S_(a)
        for c, p in cert:
            if p[0] != "eq": raise Err("eq needs eq")
            s.need(p); r -= S_(c) * (p[2] - p[1])
        if not zero(r): raise Err("eq")
        s.f.append(EQ(a, b)); return EQ(a, b)
    def absurd(s, *cert):
        if cert:
            if s._arith(0, 0, cert) != 1: raise Err("no contradiction")
        elif not any(p[0] == "in" and s.has(NI(p[1], p[2])) for p in s.f): raise Err("no contradiction")
        s.done = True
    # -- normal sets, the four conditions of page 12 (sets of classes of equal pairs)
    def some(s, S, n="r"): s.nrm(S); v = fresh(n); s.f.append(IN(S, v)); return v
    def out(s, S, n="c"): s.nrm(S); v = fresh(n); s.f.append(NI(S, v)); return v
    def up(s, S, t, n="u"):
        s.nrm(S); s.need(IN(S, t)); v = fresh(n); s.f += [IN(S, v), LT(t, v)]; return v
    def down(s, S, a, b): s.nrm(S); s.pos(a); s.need(IN(S, b), LE(a, b)); s.f.append(IN(S, a))   # 4., and 3.+4. for =
    # -- definitions
    def intro(s, S, z, *w):
        k, c = DEFS[S[0]]
        if len(w) != k: raise Err("witnesses")
        for t in (z,) + w: s.pos(t)
        s.need(*c(S, S_(z), [S_(t) for t in w])); s.f.append(IN(S, z))
    def elim(s, S, z, *names):
        s.need(IN(S, z)); k, c = DEFS[S[0]]; w = [fresh(n) for n in (names or "abcd"[:k])]
        if len(w) != k: raise Err("names")
        s.f += c(S, S_(z), w); return w[0] if k == 1 else w
    def bysub(s, A, B, t): s.need(SUB(A, B), IN(A, t)); s.f.append(IN(B, t))
    # -- logic
    def have(s, p, proof):
        c = Ctx(s.f, p); proof(c); c.finish(); s.f.append(p); return p
    def split(s, p, yes, no):
        for q, f in ((p, yes), (neg(p), no)):
            c = Ctx(s.f + [q], s.goal); f(c); c.finish()
        s.done = True
    def witness(s, w):
        if s.goal[0] != "ex": raise Err("goal is not existential")
        s.pos(w); s.need(*s.goal[1](S_(w))); s.done = True
    def split_some(s, S, f, yes, no):
        """either some t in S has f(t), or no t in S has it"""
        t = fresh("t"); c = Ctx(s.f + [IN(S, t), f(t)], s.goal); yes(c, t); c.finish()
        c = Ctx(s.f + [("none", S, f)], s.goal); no(c); c.finish(); s.done = True
    def inst(s, S, f, t): s.need(("none", S, f), IN(S, t)); s.f.append(neg(f(S_(t))))
    def lemA(s, S, d):
        """some r in S with r+d not in S"""
        if "lemma A" not in PROVED: raise Err("lemma A")
        s.nrm(S); s.pos(d); r = fresh("r"); s.f += [IN(S, r), NI(S, r + d)]; return r
    def lemB(s, S, t):
        """some r in S with t*r not in S, for t > 1"""
        if "lemma B" not in PROVED: raise Err("lemma B")
        s.nrm(S); s.need(LT(1, t)); r = fresh("r"); s.f += [IN(S, r), NI(S, t * r)]; return r
    def finish(s):
        if s.done: return
        if s.goal[0] == "ex": raise Err("no witness given")
        s.need(s.goal)
    # -- natural numbers and the axiom of Archimedes for magnitudes
    def frac(s, x):
        """x = (u+1)/(v+1) with u, v natural from 0, for a positive rational x"""
        s.pos(x); u, v = fresh("u", "nat"), fresh("v", "nat"); s.f.append(EQ(x, (u + 1) / (v + 1))); return u, v
    def induct(s, P, at, base, step):
        c = Ctx(s.f, P(S_(0))); base(c); c.finish()
        k = fresh("k", "nat"); c = Ctx(s.f + [P(k)], P(k + 1)); step(c, k); c.finish()
        at = sp.expand(at)
        if at.free_symbols - NAT or sp.fraction(sp.together(at))[1] != 1 or _sign(at) is None: raise Err("not a natural number")
        s.f.append(P(at))
    def arch(s, a, b):
        """6a: a, b magnitudes, b > 0: some n >= 1 with a < n b"""
        if mdeg(a) != 1 or mdeg(b) != 1: raise Err("magnitudes")
        s.need(LT(0, b)); n = fresh("n"); s.f += [LT(a, n * b)]; return n

def theorem(name, hyps, goal, proof):
    c = Ctx(hyps, goal); proof(c); c.finish(); PROVED.add(name)
def subset(name, hyps, A, B, proof):
    z = fresh("z"); theorem(name, list(hyps) + [IN(A, z)], IN(B, z), lambda c: proof(c, z))
def normality(kind, S, hyps, some, out, up, down):
    """the four conditions; afterwards sets of this kind count as normal"""
    theorem(f"{kind} 1", hyps, EX(lambda w: [IN(S, w)]), some)
    theorem(f"{kind} 2", hyps, EX(lambda w: [NI(S, w)]), out)
    y = fresh("y"); theorem(f"{kind} 3", list(hyps) + [IN(S, y)], EX(lambda w: [IN(S, w), LT(y, w)]), lambda c: up(c, y))
    z = fresh("z"); y2 = fresh("y"); theorem(f"{kind} 4", list(hyps) + [IN(S, y2), LT(z, y2)], IN(S, z), lambda c: down(c, z, y2))
    PROVED.add(f"normal {kind}")
