"""Referee's own checks; no code of the first reader is imported.  Formulas: 'A' | ('~',x) | (op,x,y), op in '>', 'v', '/'."""
import os, re, itertools as it, random
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.join(HERE, "..")
cnt = 0
def J(ok, msg):
    global cnt; cnt += 1; print(f"J{cnt:02d} {'PASS' if ok else 'FAIL'} {msg}")
def parse(s):
    toks = re.findall(r"[A-Z]\d*|->|[~()v/]", s); assert "".join(toks) == s.replace(" ", ""), s
    p = 0
    def go():
        nonlocal p
        t = toks[p]; p += 1
        if t == "~": return ("~", go())
        if t != "(": return t
        a = go(); o = toks[p]; p += 1; b = go(); assert toks[p] == ")"; p += 1
        return ({"->": ">"}.get(o, o), a, b)
    r = go(); assert p == len(toks), s
    return r
def sub(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, m) for x in f[1:])
def vars_(f): return {f} if isinstance(f, str) else set().union(*map(vars_, f[1:]))
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == "~": return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return (not a or b) if f[0] == ">" else (a or b) if f[0] == "v" else not (a and b)
def taut(f):
    l = sorted(vars_(f)); return all(val(f, dict(zip(l, r))) for r in it.product((0, 1), repeat=len(l)))
neg = {">": lambda a: ("~", a), "v": lambda a: ("~", a), "/": lambda a: ("/", a, a)}
imp = {">": lambda a, b: (">", a, b), "v": lambda a, b: ("v", ("~", a), b), "/": lambda a, b: ("/", a, ("/", b, b))}
def det(op, M, m):                       # the page's rule for each calculus; None if it does not apply
    if op == ">" and M[0] == ">" and M[1] == m: return M[2]
    if op == "v" and M[0] == "v" and M[1] == ("~", m): return M[2]
    if op == "/" and M[0] == "/" and M[1] == m and M[2][0] == "/": return M[2][2]
def goals(op):
    i, n = imp[op], neg[op]; A, B, C = "ABC"
    return [i(A, i(B, A)), i(i(A, i(B, C)), i(i(A, B), i(A, C))), i(i(n(B), n(A)), i(A, B))]
AX = {   # typed by me from the photograph of page 16
 "long": (">", ["(((A->(B->A))->(((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))->T))->(U->T))"]),
 "Lukasiewicz": (">", ["((A->B)->((B->C)->(A->C)))", "(A->(~A->B))", "((~A->A)->A)"]),
 "Nicod": ("/", ["((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))"]),
 "Whitehead-Russell": ("v", ["(~(A v A) v A)", "(~A v (B v A))", "(~(A v B) v (B v A))", "(~(~A v B) v (~(C v A) v (C v B)))"])}
AX = {k: (o, [parse(x) for x in l]) for k, (o, l) in AX.items()}
J(all(taut(a) for o, l in AX.values() for a in l), "the nine axioms, typed from the photograph, are identical")
# --- the written proofs, reread as text
txt = open(os.path.join(TOP, "proof/checks/proofs.txt"), encoding="utf8").read()
for part in txt.split("== ")[1:]:
    head, *ls = part.strip("\n").split("\n"); name = head.split(":")[0]; op, axs = AX[name]; F = {}; got = {}; ok = True
    for l in ls:
        m = re.match(r"\s+([KSN]) is line (\d+)$", l)
        if m: got[m[1]] = F[int(m[2])]; continue
        no, f, how = re.match(r"(\d+)\. (.*?)   \[(.*)\]$", l).groups(); no = int(no); f = parse(f)
        if how.startswith("axiom"): g = f if f in axs else None
        elif "detached" in how: a, b = map(int, re.match(r"(\d+), detached with (\d+)$", how).groups()); g = det(op, F[a], F[b])
        else:
            a, r = how.split(", put ", 1); m = dict(x.split(":=") for x in re.split(r", (?=[A-Z]\d*:=)", r))
            g = sub(F[int(a)], {k: parse(v) for k, v in m.items()})
        ok &= g == f and no == len(F) + 1; F[no] = f
    J(ok and [got[k] for k in "KSN"] == goals(op), f"proofs.txt, {name}: {len(F)} lines follow by the page's rule, and end in K, S, N")
# --- my own replay of section 2 steps 1-5, by unification-free instances
N = lambda a, b: ("/", a, b); pi = lambda d: N(d, N(d, d)); Sg = lambda a, b, e: N(N(e, b), N(N(a, e), N(a, e)))
nic = AX["Nicod"][1][0]
def nax(a, b, c, d, e): return sub(nic, dict(A=a, B=b, C=c, D=d, E=e))
def r1(p, W, d="D"): return det("/", nax(p[1], p[2][1], p[2][2], d, W), p)
def r2(p, d):                            # V/(P/W) => (W/pi d)/V
    V, (P, W) = p[1], p[2][1:]; q = r1(nax(P[1], P[2][1], P[2][2], d, "E"), W); return det("/", r1(q, V), p)
def st3(a, b, c, e, d): return r2(nax(a, b, c, d, e), d)
s3 = st3("A", "B", "C", "E", "D"); D1 = "X"; S1 = Sg("D", "D", "Y"); P0 = N("A", N("B", "C"))
s4 = r2(st3(P0, S1, pi(D1), "E", "D"), "D"); s5 = st3("D", "D", "D", "Y", D1)
J(s3 == N(N(Sg("A", "B", "E"), pi("D")), P0) and s5 == N(N(S1, pi(D1)), pi("D")) and det("/", s4, s5) == pi("D"), "Nicod, steps 1-5 of answer.md recomputed as worded: D/(D/D)")
# --- own completeness procedure: only ->, ~ from K,S,N ; / and v reached by bridges
KK, SS, NN = goals(">"); I_ = imp[">"]
class T:
    __slots__ = "f",
    def __init__(s, f): s.f = f
def k(a, b): return T(sub(KK, dict(A=a, B=b)))
def s_(a, b, c): return T(sub(SS, dict(A=a, B=b, C=c)))
def n_(a, b): return T(sub(NN, dict(A=a, B=b)))
def mp(M, m):
    assert M.f[0] == ">" and M.f[1] == m.f; return T(M.f[2])
def bind(h, body):                       # own deduction theorem: body is a function of a proof tree
    def tr(t):                           # tree: ('h',f) | ('t',T) | ('m',a,b)
        if t[0] == "h" and t[1] == h: return ("t", mp(mp(s_(h, I_(h, h), h), k(h, I_(h, h))), k(h, h)))
        if t[0] == "m" and has(t): return ap(ap(("t", s_(h, fo(t[2]), fo(t)), ), tr(t[1])), tr(t[2]))
        return ap(("t", k(fo(t), h)), t)
    def has(t): return t == ("h", h) if t[0] == "h" else t[0] == "m" and (has(t[1]) or has(t[2]))
    return tr(body)
def fo(t): return t[1] if t[0] == "h" else t[1].f if t[0] == "t" else fo(t[1])[2]
def ap(a, *bs):
    for b in bs:
        assert fo(a)[1] == fo(b); a = ("t", mp(a[1], b[1])) if a[0] == b[0] == "t" else ("m", a, b)
    return a
n1 = lambda a: ("~", a)
def dne(x):                              # proof tree of A from x: ~~A
    a = fo(x)[1][1]; return ap(("t", n_(n1(n1(a)), a)), efq(x, n1(n1(n1(a)))), x)
def efq(x, b):                           # from x: ~A   the formula A -> b
    na = fo(x); return ap(("t", n_(na[1], b)), ap(("t", k(na, n1(b))), x))
def dni(x):
    a = fo(x); h = n1(n1(n1(a))); return ap(("t", n_(a, n1(n1(a)))), bind(h, dne(("h", h))), x)
def contra(p, nb):                       # from p: a->b and ~b : ~a
    a, b = fo(p)[1:]; h = n1(n1(a)); q = bind(h, dni(ap(p, dne(("h", h))))); return ap(("t", n_(n1(b), n1(a))), q, nb)
def cases(p, q):                         # a->c, ~a->c : c
    a, c = fo(p)[1:]; h = n1(c); t0 = I_("A", "A"); tt = bind("A", ("h", "A"))
    b = bind(h, ap(efq(("h", h), n1(t0)), ap(q, contra(p, ("h", h))))); return ap(("t", n_(t0, c)), b, tt)
def prove(f):
    L = sorted(vars_(f))
    def ev(g, v):
        if isinstance(g, str): return ("h", g if v[g] else n1(g))
        if g[0] == "~": return dni(ev(g[1], v)) if val(g[1], v) else ev(g[1], v)
        a, b = g[1:]
        if not val(a, v): return efq(ev(a, v), b)
        if val(b, v): return ap(("t", k(b, a)), ev(b, v))
        h = g; return contra(bind(h, ap(("h", h), ev(a, v))), ev(b, v))
    def go(i, v):
        if i == len(L): return ev(f, v)
        return cases(bind(L[i], go(i+1, {**v, L[i]: 1})), bind(n1(L[i]), go(i+1, {**v, L[i]: 0})))
    r = go(0, {}); return r[0] == "t" and r[1].f == f
def forms(k_, L):
    by = [list(L)]
    for s in range(1, k_+1): by.append([n1(x) for x in by[s-1]] + [(">", x, y) for i in range(s) for x in by[i] for y in by[s-1-i]])
    return [f for b in by for f in b]
fs = forms(3, "ABC"); tt = [f for f in fs if taut(f)]
J(all(prove(f) for f in tt), f"own Kalmar procedure from K, S, N alone: all {len(tt)} identical formulas in A, B, C with at most 3 connectives (of {len(fs)})")
J(prove(AX["long"][1][0]) and all(prove(a) for a in AX["Lukasiewicz"][1]), "the same procedure proves the long formula and Lukasiewicz's three from K, S, N")
def refused(f):
    try: return not prove(f)
    except AssertionError: return True
J(all(refused(f) for f in fs if not taut(f) and len(vars_(f)) < 3), "it yields nothing for the formulas in one or two letters that are not identical")
# --- bridges for the original signs
A, B = "AB"; idn = lambda a: sub(pi("D"), {"D": a}); ng = neg["/"]; im = imp["/"]
sw = r1(idn(A), B)                                                     # B/A -> A/B
def nm(M, m): r = det("/", M, m); assert r; return r
def flip(p): return nm(sub(sw, {A: p[2], B: p[1]}), p)
def ch(p, r): return nm(r1(p, ng(r[2][1])), flip(r))                   # a->b, b->c / a->c
dn2 = flip(idn(ng(B))); dn1 = nm(r1(flip(idn(ng(ng(B)))), B), idn(B)); dn1 = flip(dn1)      # ~~B->B, B->~~B
f1 = ch(r1(dn2, A), sub(sw, {A: A, B: ng(ng(B))})); f2 = ch(r1(dn1, A), sub(sw, {A: A, B: B}))
J(dn2 == im(ng(ng(B)), B) and dn1 == im(B, ng(ng(B))) and f1 == im(N(A, B), im(A, ng(B))) and f2 == im(im(A, ng(B)), N(A, B)),
  "Nicod: A/B -> (A->~B) and its converse derived from the axiom alone, so the translation covers every stroke formula")
W = AX["Whitehead-Russell"][1]; io = imp["v"]
def wm(M, m): r = det("v", M, m); assert r; return r
def pre(D, p): return wm(sub(W[3], {A: p[1][1], B: p[2], "C": D}), p)
def wc(p, q): return wm(pre(p[1], q), p)
def pe(a, b): return sub(W[2], {A: a, B: b})
wid = wc(sub(W[1], {B: A}), W[0]); wd1 = wm(pe(n1(n1(A)), n1(A)), sub(wid, {A: n1(A)}))
wd2 = wm(pe(A, n1(n1(n1(A)))), wm(pre(A, sub(wd1, {A: n1(A)})), wm(pe(n1(A), A), wid)))
g1 = wc(wc(pe(A, B), pre(B, wd1)), pe(B, n1(n1(A)))); g2 = wc(wc(pe(n1(n1(A)), B), pre(B, wd2)), pe(B, A))
J(wd2 == io(n1(n1(A)), A) and g1 == io(("v", A, B), io(n1(A), B)) and g2 == io(io(n1(A), B), ("v", A, B)),
  "Whitehead-Russell: A v B -> (~A->B) and its converse derived from the four")
# --- attempts to refute: finite matrices
def ev3(f, v, op, no):
    if isinstance(f, str): return v[f]
    return no[ev3(f[1], v, op, no)] if f[0] == "~" else op[ev3(f[1], v, op, no)][ev3(f[2], v, op, no)]
def comp(f, L):
    def c(g):
        if isinstance(g, str): return g
        return f"n[{c(g[1])}]" if g[0] == "~" else f"o[{c(g[1])}][{c(g[2])}]"
    asg = "for " + ",".join(L) + ("" if len(L) > 1 else ",") + f" in X({len(L)})"
    return eval(f"lambda o,n,d: all({c(f)} in d {asg})", {"X": lambda r: PR[r]})
PR = {r: list(it.product(range(3), repeat=r)) for r in range(1, 9)}
def mats():
    rows = list(it.product(range(3), repeat=3))
    for d in ((0,), (0, 1)):
        for o in it.product(rows, repeat=3): yield o, d
gn = [comp(g, sorted(vars_(g))) for g in goals("/")]; cn = comp(nic, sorted(vars_(nic)))
al = bad = 0
for o, d in mats():
    if any(a in d and o[a][o[b][c]] in d and c not in d for a, b, c in PR[3]): continue
    if cn(o, None, d): al += 1; bad += not all(g(o, None, d) for g in gn)
J(al > 0 and not bad, f"three-valued stroke tables with the page's rule: {al} satisfy Nicod's formula, none of them refutes K, S or N")
lg = AX["long"][1][0]; cl = comp(lg, ["U", "T", "A", "B", "C", "P", "Q", "R"]); gi = [comp(g, sorted(vars_(g))) for g in goals(">")]
al = bad = seen = 0
for o, d in mats():
    if any(a in d and o[a][b] in d and b not in d for a, b in PR[2]): continue
    for n in PR[3]:
        seen += 1
        if cl(o, n, d): al += 1; bad += not all(g(o, n, d) for g in gi)
J(al > 0 and not bad, f"three-valued tables for ->, ~ closed under detachment ({seen}): {al} satisfy the long formula, none refutes K, S or N")
# --- the limits of lemma (a)
J(not taut(I_(A, B)) and taut(im(im("H", N("X", N("Y", "Z"))), im(im("H", "X"), im("H", "Z")))) ,
  "lemma (a) needs a limit: A gives B by substitution, yet A->B is not identical; (H->X/(Y/Z)),(H->X) => (H->Z) is sound but S covers Y=Z only")
