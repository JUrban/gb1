"""For each of the 17 formulas that depend on the other 19 (list of page 20 with the seven laws): a derivation from those 19."""
from prover import *
from base import prove, prove_any
B2 = lambda a, b: ("and", a, b)

class Der(Calc):
    """Calc without the axiom `drop`; where the prover asks to detach an equivalence with the dropped axiom, a derived rule
    is carried out instead, by genuine steps."""
    def __init__(s, drop):
        super().__init__({drop}); s.drop = drop; s.R = Replay(None, s); s.todo = {}; s.ident = None
        if drop == "r09":
            a = var("A"); t = s.mp(s.ax("idem", A=a), s.ax("r10", A=OR(a, a), B=a))
            t = s.R.toor(t); t = s.R.fwd_(t, s.lift(t, (2,), s.ax("idem", A=a))); s.ident = s.R.unimp(t, a, a)
        if drop == "r10":
            a = var("A"); n = NOT(NOT(a)); d = s.ax("dn", A=a)
            s.ident = s.mp(s.R.fwd(d), s.R.fwd(s.mp(d, s.ax("r17 imp left", A=n, B=a, C=a))))
    def sub(s, t, /, **m):
        assert t in s.th, "substitution into something that is not a theorem"
        f = subst(t, m); s.th.add(f); s.n += 1; return f
    def ax(s, name, **m):
        if name != s.drop or name not in RULE: return super().ax(name, **m)
        f = subst(AX[name], m); s.todo[f] = m; return f                  # not a theorem: only a request for the rule
    def mp(s, a, ab):
        if ab in s.todo and ab not in s.th:
            assert a in s.th and a == ab[1]
            r = RULE[s.drop](s, a, s.todo[ab]); assert r == ab[2] and r in s.th; return r
        return super().mp(a, ab)
    def refl(s, y):
        if s.ident: return s.sub(s.ident, A=y)
        assert y[0] == "or"; h = s.ax("comm", A=y[1], B=y[2])            # only while bootstrapping r09
        d = s.R.bwd(h); return s.mp(d, s.R.bwd(s.mp(h, s.ax("r17 imp left", A=y, B=h[2], C=y))))

Replay.fwd_ = lambda s, t, e: s.c.mp(t, s.fwd(e))
def r09(c, e, m): x, y = e[1:]; return c.mp(c.refl(y), c.R.bwd(c.mp(e, c.ax("r17 imp left", A=x, B=y, C=y))))
def r10(c, e, m): x, y = e[1:]; return c.mp(c.refl(x), c.R.fwd(c.mp(e, c.ax("r17 imp left", A=x, B=y, C=x))))
def r14(c, e, m):
    x, y = e[1:]; T = c.R.trans; nx, ny = NOT(x), NOT(y)
    g = lambda C: T(T(c.sym(c.ax("r13", A=x, B=C)), c.mp(e, c.ax("r17 imp left", A=x, B=y, C=C))), c.ax("r13", A=y, B=C))
    p = T(T(c.sym(c.ax("idem", A=nx)), g(nx)), c.ax("comm", A=ny, B=nx)); return T(p, T(g(ny), c.ax("idem", A=ny)))
def half(c, a, b): z = B2(a, b); return c.R.trans(c.sym(c.ax("dn", A=z)), c.lift(NOT(NOT(z)), (1,), c.ax("dm&", A=a, B=b)))
def conj(c, l, r, e, k):
    u = half(c, *l); v = half(c, *r); w = c.lift(u[2], (1, k), c.mp(e, c.ax("r14", A=e[1], B=e[2]))); return c.R.trans(c.R.trans(u, w), c.sym(v))
def r15(c, e, m): return conj(c, (e[1], m["C"]), (e[2], m["C"]), e, 1)
def r16(c, e, m): return conj(c, (m["C"], e[1]), (m["C"], e[2]), e, 2)
def orl(c, e, m):
    x, y, C = e[1], e[2], m["C"]
    return c.R.trans(c.R.trans(c.ax("comm", A=x, B=C), c.mp(e, c.ax("r17 or right", A=x, B=y, C=C))), c.ax("comm", A=C, B=y))
def orr(c, e, m):
    x, y, C = e[1], e[2], m["C"]
    return c.R.trans(c.R.trans(c.ax("comm", A=C, B=x), c.mp(e, c.ax("r17 or left", A=x, B=y, C=C))), c.ax("comm", A=y, B=C))
RULE = {"r09": r09, "r10": r10, "r14": r14, "r15": r15, "r16": r16, "r17 or left": orl, "r17 or right": orr}

def d_implication(name):           # r09 or r10: e -> u, u -> (t -> g), t  give  e -> g
    c = Der(name); a, b = var("A"), var("B"); z = b if name == "r09" else a
    p = c.ax("r17 imp left", C=z); u = p[2]; q = c.ax("r10" if name == "r09" else "r09", A=u[1], B=u[2]); t = c.refl(z)
    T = P("(e -> u) -> ((u -> (t -> g)) -> (t -> (e -> g)))"); prove(c, T)
    f = c.sub(T, e=p[1], u=u, t=t, g=q[2][2]); return c, c.mp(t, c.mp(q, c.mp(p, f)))
def d_congruence(name): c = Der(name); prove_any(c, AX[name]); return c, AX[name]
def d_law(name): c = derive(name, {"comm": 5, "dn": 4, "idem": 6, "dm&": 4, "dm|": 4}[name], 50); return c, AX[name]
def d_r15b(name): return lemma(AX[name], {name}, 6, 50), AX[name]
def d_r16b(name):
    c = Der(name); R = c.R; a, b = var("A"), var("B"); p = B2(a, b); go = lambda t, path, k, **m: R.fwd_(t, c.lift(t, path, c.ax(k, **m)))
    e = OR(p, NOT(p)); t = c.ax("r15b", A=p, B=e); t = R.fwd_(t, c.ax("idem", A=e))
    t = go(t, (), "comm", A=p, B=NOT(p)); t = go(t, (1,), "dm&", A=a, B=b); t = go(t, (), "assoc", A=NOT(a), B=NOT(b), C=p)
    h = c.lift(OR(NOT(a), imp(b, p)), (2,), c.ax("r13", A=b, B=p)); t = c.mp(t, R.bwd(h)); return c, R.unimp(t, a, imp(b, p))
LEM = ["~A|(A|B)", "~(A&B)|B", "~A|(A&(B|A))", "~(A&(B|A))|A"]
def d_lemma(f): return lemma(P(f), {"assoc"}, 6, 50), P(f)
def d_assoc(calcs):
    """from the four lemmas, themselves derived without assoc: the rule X -> Y / Z|X -> Z|Y, the chain inference, assoc"""
    c = Der("assoc"); R = c.R; L = [P(f) for f in LEM]
    for k, f in zip(calcs, L):
        assert "assoc" in k.without and f in k.th; c.th.add(f); c.n += k.n
        for x in k.used: c.used[x] = 1
    def S(t, z):
        x, y = t[1:]; w = OR(z, y); s1 = c.sub(L[0], A=z, B=y)
        ab = R.iff(R.unimp(c.sub(L[2], A=y, B=z), y, B2(y, w)), R.unimp(c.sub(L[3], A=y, B=z), B2(y, w), y))
        t = R.toor(t); t = R.fwd_(t, c.lift(t, (2,), ab)); t = R.fwd_(t, c.ax("dist", A=NOT(x), B=y, C=w))
        s2 = c.mp(t, R.unimp(c.sub(L[1], A=t[1], B=t[2]), t, t[2])); t = c.both(s1, s2)
        for k, q in ((1, NOT(z)), (2, NOT(x))): t = R.fwd_(t, c.lift(t, (k,), c.ax("comm", A=q, B=w)))
        t = c.mp(t, R.bwd(c.ax("dist", A=w, B=NOT(z), C=NOT(x)))); t = R.fwd_(t, c.ax("comm", A=w, B=t[2]))
        h = c.lift(OR(NOT(OR(z, x)), w), (1,), c.ax("dm|", A=z, B=x)); return R.unimp(c.mp(t, R.bwd(h)), OR(z, x), w)
    def syl(t, u): return R.unimp(c.mp(R.toor(t), S(u, NOT(t[1]))), t[1], u[2])
    def cm(x, y): return R.fwd(c.ax("comm", A=x, B=y))
    def orel(t, u):
        x, z, y = t[1], t[2], u[1]
        return syl(syl(syl(S(u, x), cm(x, z)), S(t, z)), R.fwd(c.ax("idem", A=z)))
    il = lambda x, y: R.unimp(c.sub(L[0], A=x, B=y), x, OR(x, y))
    ir = lambda x, y: syl(il(y, x), cm(y, x))
    A, B, C = map(var, "ABC"); l, r = AX["assoc"][1:]; ab, bc = l[1], r[2]
    f = orel(orel(il(A, bc), syl(il(B, C), ir(A, bc))), syl(ir(B, C), ir(A, bc)))
    b = orel(syl(il(A, B), il(ab, C)), orel(syl(ir(A, B), il(ab, C)), ir(ab, C)))
    return c, R.iff(f, b)
HOW = {"r09": d_implication, "r10": d_implication, "r15b": d_r15b, "r16b": d_r16b,
       **{k: d_congruence for k in ("r14", "r15", "r16", "r17 or left", "r17 or right", "r17 imp left", "r17 imp right")},
       **{k: d_law for k in ("dn", "dm&", "dm|", "comm", "idem")}}
def job(k):
    """(name, ok, number of steps, formulas used)"""
    import traceback
    try:
        if k in LEM: c, f = d_lemma(k); return k, f in c.th and "assoc" not in c.used, c.n, sorted(c.used), (c.th & {f}, c.used)
        c, f = HOW[k](k); return k, f == AX[k] and f in c.th and k in c.without and k not in c.used, c.n, sorted(c.used), None
    except Exception as e: return k, False, 0, [traceback.format_exc()[-600:]], None
