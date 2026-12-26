"""Runs every check of the ledger: python -I -B checks/run_all.py   (about half a minute)"""
import sys, os, json, itertools, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from prover import *
from ind import G
R = []
def check(i, what):
    def deco(f):
        try: r = f(); ok, note = r if isinstance(r, tuple) else (r, "")
        except Exception as e: ok, note = False, f"error {type(e).__name__}: {e}"
        R.append(i); print(f"L{i:02d}\t{'PASS' if ok else 'FAIL'}\t{what}{'; ' + note if note else ''}", flush=True)
        return f
    return deco
def T(i, where, *fs):
    @check(i, f"two-valued table, {where}")
    def _():
        bad = [(f, counter(f)) for f in fs if not taut(f)]
        return not bad, "" if not bad else f"fails for {bad[0][1]}"

# ---------- derivation tools
def rules(B): 
    s = lambda u, v: ((B, v), u)          # X->Y, Y->Z : X->Z
    return s
def fromKWCB(ax, K, W, C, B, CP, CL, DNE):
    """all the lemmas needed for the completeness proof (Kalmar), from these derived terms"""
    c = {"K": K, "W": W, "C": C, "B": B, "I": ap(W, K)}
    k = lambda t: compile_(t, c)
    DNI = k(L("a", ap(CL, ap(CP, ap("K", ".a")))))
    EFQ = k(L("n a", ap(DNE, ap(CP, ap("K", ".n"), ap(DNI, ".a")))))
    # case: from A->B and ~A->B to B
    case = k(L("f g", ap(DNE, ap(CL, L("n", ap(DNI, ap(".g", ap(CP, ".f", ".n"))))))))
    notimp = k(L("a n", ap(CP, L("h", ap(".h", ".a")), ".n")))
    S = k(L("x y z", ap(".x", ".z", ap(".y", ".z"))))
    P = k(L("h", ap(case, L("a", ".a"), L("n", ap(".h", ap(EFQ, ".n"))))))
    return {"A->(B->A)": K, "(A->(B->C))->((A->B)->(A->C))": S, "A->A": c["I"], "A->~~A": DNI, "~A->(A->B)": EFQ,
            "A->(~B->~(A->B))": notimp, "(A->B)->((~A->B)->B)": case, "((A->B)->A)->A": P}, c
def verify(ax, d):
    bad = [g for g, t in d.items() if not derives(t, ax, g)]
    return not bad, f"{len(d) - len(bad)} of {len(d)} derivations verified" + (f", failed {bad}" if bad else f", longest {max(size(t) for t in d.values())} detachments")

# SI
SI = {"a": "((A->B)->C)->(~A->C)", "b": "((A->B)->C)->(B->C)", "c": "(~A->C)->((B->C)->((A->B)->C))"}
def base_SI():
    a, b, c = "a", "b", "c"
    K = (b, b); K2 = (b, K)
    # a derivation of A->A found by search (condensed detachment, lightest formula first)
    I = (((((('a', 'c'), ((('c', ('b', ((('c', ('b', 'b')), ('a', ('c', ((('c', ('b', 'b')), ('a', 'b')), ((('c', ('b', 'b')), (('c', ('b', 'b')), ('a', 'b'))), (('c', ('b', 'b')), ('b', 'b'))))))), ((('c', ('b', 'b')), 'b'), ('a', ('c', ((('c', ('b', 'b')), ('a', 'b')), ((('c', ('b', 'b')), (('c', ('b', 'b')), ('a', 'b'))), (('c', ('b', 'b')), ('b', 'b')))))))))), ((('c', ('b', 'b')), 'b'), ('a', ('c', ((('c', ('b', 'b')), ('a', 'b')), ((('c', ('b', 'b')), (('c', ('b', 'b')), ('a', 'b'))), (('c', ('b', 'b')), ('b', 'b')))))))), ('a', 'b'))), ('b', 'b')), ('b', 'b')), 'b'), 'b')
    e = (a, I); e1 = (a, K); e2 = (a, K2)
    W = ap(c, e, I)
    EM = lambda f, g: ap(c, f, g, I)
    L3 = EM(ap(c, e, K2, (a, a)), W)
    B = ap(c, EM(e1, ap(c, e2, L3)), K2)
    asr = EM(e1, ap(c, e, K2))
    q = ap(B, B, asr); C = ap(B, (asr, q), q)
    return dict(K=K, W=W, C=C, B=B, CP=ap(c, K, L3), CL=ap(c, I, I), DNE=ap(c, L3, K, I))
SII = {"l1": "(A->B)->((B->C)->(A->C))", "l2": "A->(~A->B)", "l3": "(~A->A)->A"}
def base_SII():
    s = lambda u, v: (("l1", u), v)
    lk2 = s(s("l1", ("l1", "l2")), "l1")                       # (F->~P)->(((F->X)->Th)->(P->Th))
    lk3 = s("l2", lk2)
    lk4 = s(("l1", ap(lk3, "l3", "l3")), "l3")
    K = s(lk3, lk4)
    W = s("l1", s(("l1", s(s(K, lk2), lk4)), "l3"))
    asr = s(K, s("l1", W))
    C = s("l1", ("l1", asr)); B = (C, "l1")
    CCP = s(lk2, lk4)
    c = {"K": K, "W": W, "C": C, "B": B, "I": (W, K)}
    return dict(K=K, W=W, C=C, B=B, **from_ccp(c, CCP))
def from_ccp(c, CCP):
    k = lambda t: compile_(t, c); Tr = c["I"]
    EFQ = k(L("n a", ap(CCP, ap("K", ".n"), ".a")))
    DNE = k(L("n", ap(CCP, ap(EFQ, ".n"), Tr)))
    DNI = (CCP, DNE)
    CP = k(L("f", ap(CCP, L("x", ap(DNI, ap(".f", ap(DNE, ".x")))))))
    CL = k(L("f", ap(CCP, L("z", ap(EFQ, ap(".f", ap(DNE, ".z")), ap(DNE, ".z"))), Tr)))
    return dict(CP=CP, CL=CL, DNE=DNE)
SIII = {"K": "A->(B->A)", "S": "(A->(B->C))->((A->B)->(A->C))", "N": "(~A->~B)->(B->A)"}
def comb_from_KS():
    K, S = "K", "S"
    I = ap(S, K, K); B = ap(S, (K, S), K); W = ap(S, S, (K, I)); C = ap(S, ap(B, B, S), (K, K))
    return dict(K=K, W=W, C=C, B=B)
def base_SIII():
    c = comb_from_KS(); return dict(**c, **from_ccp({**c, "I": ap("S", "K", "K")}, "N"))
def comp(ax, base):
    d, c = fromKWCB(ax, **base); return verify(ax, d)

T(1, "p21 r02", "((A->B)->C)->(~A->C)")
T(2, "p21 r03, three formulas", *SI.values())
T(3, "p21 r04", "(~A->C)->((B->C)->((A->B)->C))")
check(4, "p21 r01-r04, S I complete: Kalmar's lemmas derived from S I")(lambda: comp(SI, base_SI()))
T(5, "p21 r06, three formulas", *SII.values())
T(6, "p21 r07 as read", "A->(~B->B)")
T(7, "p21 r08", "(~A->A)->A")
check(8, "p21 r01-r08, S II complete: Kalmar's lemmas derived from S II")(lambda: comp(SII, base_SII()))
T(9, "p21 r13", "A->(B->A)")
T(10, "p21 r14", SIII["S"])
T(11, "p21 r15", SIII["N"])
check(12, "p21 r13-r15, S III complete: Kalmar's lemmas derived from S III")(lambda: comp(SIII, base_SIII()))
T(13, "p21 r17-r19, three formulas", "A->(B->A)", "(A->B)->((B->C)->(A->C))", "((A->B)->A)->A")
@check(14, "p21 r16-r19, implication system complete: lemmas of the relative Kalmar proof derived")
def _():
    ax = {"K": "A->(B->A)", "l1": "(A->B)->((B->C)->(A->C))", "P": "((A->B)->A)->A"}
    s = lambda u, v: (("l1", u), v)
    W = s("l1", "P"); asr = s("K", s("l1", W)); C = s("l1", ("l1", asr)); B = (C, "l1")
    c = {"K": "K", "W": W, "C": C, "B": B, "I": (W, "K")}; k = lambda t: compile_(t, c)
    d = {"(A->(A->B))->(A->B)": W, "(A->(B->C))->(B->(A->C))": C, "(B->C)->((A->B)->(A->C))": B,
         "((B->G)->G)->(((A->B)->G)->G)": k(L("t h", ap(".t", L("b", ap(".h", ap("K", ".b")))))),
         "(A->G)->(((A->B)->G)->G)": k(L("f h", ap("P", L("k", ap(".h", L("a", ap(".k", ap(".f", ".a")))))))),
         "((A->G)->G)->((B->G)->((A->B)->G))": k(L("t f i", ap(".t", L("a", ap(".f", ap(".i", ".a")))))),
         "((A->G)->G)->((((A->G)->G)->G)->G)": k(L("u v", ap(".v", ".u")))}
    return verify(ax, d)

# ---------- page 22
KW = ("I1", "I2", "I3", "I4")
T(15, "p22 r02-r03 (A written over a cancelled C)", "A->(B->A)")
T(16, "p22 r04", G["I2"])
T(17, "p22 r05, formulas 1-3", G["I1"], G["I2"], G["I3"])
I4T = "(B->C)->((A->C)->(B->C))"
M = json.load(open(os.path.join(H, "matrices.json")))
def tabs(m): return {o: {(c[0] if len(c) == 2 else tuple(c[:-1])): c[-1] for c in r} for o, r in m["tab"].items()}
def sound(m):
    t = tabs(m)["imp"]; D = range(m["nd"]); return all(t[(x, y)] >= m["nd"] for x in D for y in range(m["n"]) if y >= m["nd"])
def separates(m, keep, bad):
    t = tabs(m); v = range(m["n"]); D = range(m["nd"])
    return sound(m) and all(matrix_taut(f, t, D, v) is None for f in keep) and matrix_taut(bad, t, D, v) is not None
@check(18, "p22 r05, formula 4 as read: independent of I.1-I.3, and I yields the syllogism?")
def _():
    dep = instance_of(I4T, G["I1"]); m = M["I4"]
    lost = separates(m, [G["I1"], G["I2"], G["I3"], I4T], G["I4"])
    return not dep and not lost, f"two-valued identity {taut(I4T)}, instance of I.1 {bool(dep)}, a {m['n']}-valued table refutes the syllogism {lost}"
T(19, "p22 r06", G["I4"])
T(20, "p22 r07-r08, four formulas", G["II1"], G["II2"], G["III1"], G["III2"])
T(21, "p22 r09, two formulas", G["II3"], G["III3"])
T(22, "p22 r10-r11", G["IV1"], G["IV2"])
T(23, "p22 r12 as read", "(A->B)->((B->A)->(A<->C))")
T(24, "p22 r13 as read", "(A|B)->(~B->~A)")
T(25, "p22 r14, both alternatives", "(A->~A)->~A", "A->~~A")
T(26, "p22 r15", "~~A->A")
def group(k): return k.rstrip("0123456789")
ORDER = ["I", "II", "III", "IV", "V"]
def load_extra():
    # I2 against I.1, I.3, I.4 : Lukasiewicz's three values; I3 against I.1, I.2, I.4; V1 on the four-element Boolean algebra
    luk = {"imp": {(x, y): max(0, y - x) for x in range(3) for y in range(3)}}
    i3 = {"imp": {(0,0):0,(0,1):1,(0,2):1,(1,0):0,(1,1):0,(1,2):2,(2,0):0,(2,1):0,(2,2):0}}
    # subsets of {1,2} as bits, true = 3 -> renumber true to 0 by complement
    b = lambda x: 3 - x
    f = lambda g: {(x, y): b(g(b(x), b(y))) for x in range(4) for y in range(4)}
    im = lambda x, y: (3 & ~x) | y
    v1 = {"imp": f(im), "and": f(lambda x, y: x & y), "or": f(lambda x, y: x | y), "iff": f(lambda x, y: im(x, y) & im(y, x)),
          "not": {x: b(0 if b(x) == 3 else 3 if b(x) in (0, 1, 2) else 0) for x in range(4)}}
    return luk, i3, v1
def sep2(t, n, keep, bad):
    mp_ok = all(t["imp"][(0, y)] != 0 for y in range(1, n))
    return mp_ok and all(matrix_taut(f, t, [0], range(n)) is None for f in keep) and matrix_taut(bad, t, [0], range(n)) is not None
luk, i3, v1 = load_extra()
@check(27, "p22 r18-r19, every axiom independent of its group and the earlier groups (tables)")
def _():
    bad = []
    for k in G:
        keep = [G[j] for j in G if j != k and ORDER.index(group(j)) <= ORDER.index(group(k))]
        ok = sep2(luk, 3, keep, G[k]) if k == "I2" else sep2(i3, 3, keep, G[k]) if k == "I3" else sep2(v1, 4, keep, G[k]) if k == "V1" else separates(M[k], keep, G[k])
        if not ok: bad.append(k)
    return not bad, f"{len(G) - len(bad)} of {len(G)} separated {bad or ''}"
AX5 = {"K": G["I1"], "B": G["I4"], "CP": G["V1"], "CL": G["V2"], "DNE": G["V3"]}
def from_K_B_V():
    K, B, CP, CL, DNE = "K", "B", "CP", "CL", "DNE"; s = rules(B)
    DNI = s(s(K, CP), CL); I = s(DNI, DNE)
    TD = lambda t: s(CP, s((B, (CP, (K, t))), s(CL, DNE)))      # for a theorem t of formula T: (T->W)->W
    MD = lambda v, t: s(v, TD(t))
    efq = s(s(s(K, CP), (B, DNE)), MD(B, DNI))
    EM = lambda f, g: (DNE, (CL, s(s((CP, g), f), DNI)))
    SW = lambda h: EM(s(efq, K), s(h, (B, K)))
    asr = SW(I); q = ap(B, B, asr); C = ap(B, (asr, q), q)
    W = compile_(L("f a", ap(DNE, ap(CP, L("n", ap(CL, L("x", ap(CP, ap(".f", ".x"), ".n")))), ap(DNI, ".a")))), {"K": K, "C": C, "B": B, "I": I})
    return I, efq, C, W
@check(28, "p22 r20-r21, I.2 derived from the other formulas")
def _():
    ax = {**AX5, "C": G["I3"]}
    K, B, CP, CL, DNE = "K", "B", "CP", "CL", "DNE"
    c = {"K": K, "C": "C", "B": B, "I": ap("C", K, K)}
    DNI = L("y", ap(CL, ap(CP, ap(K, ".y"))))
    W = compile_(L("f a", ap(DNE, ap(CP, L("n", ap(CL, L("x", ap(CP, ap(".f", ".x"), ".n")))), ap(CL, ap(CP, ap(K, ".a")))))), c)
    return derives(W, ax, G["I2"]), f"from I.1, I.3, I.4, V.1-V.3 in {size(W)} detachments"
@check(29, "p22 r20, 'only one dependency': is every formula but I.2 independent of all the others?")
def _():
    bad = []
    for k in G:
        if k == "I2": continue
        keep = [G[j] for j in G if j != k]
        ok = sep2(v1, 4, keep, G[k]) if k == "V1" else k in M and separates(M[k], keep, G[k])
        if not ok: bad.append(k)
    I, efq, C, W = from_K_B_V()
    return not bad, f"not separated: {bad}; I.3 derived from I.1, I.4, V: {derives(C, AX5, G['I3'])} ({size(C)} detachments), I.2 likewise: {derives(W, AX5, G['I2'])}"
@check(30, "p22 r14, with A->~~A in place of the second formula of V, I.2 no longer follows (table)")
def _():
    g = dict(G); g["V2"] = "A->~~A"; return separates(M["I2d"], [g[j] for j in g if j != "I2"], g["I2"]), "three values; the dependency of r20 belongs to the first alternative"

# ---------- page 23
I_AX = {"K": G["I1"], "W": G["I2"], "C": G["I3"], "B": G["I4"]}; IC = {"K": "K", "W": "W", "C": "C", "B": "B", "I": ("W", "K")}
def spine(f):
    a = []
    while f[0] == "imp": a.append(f[1]); f = f[2]
    return a, f
def premise_form(f): return all(x[0] == "var" for x in spine(f)[0])
def closure(ps):
    d = {}
    for i, p in enumerate(ps): d.setdefault(p, f".p{i}")
    ch = True
    while ch:
        ch = False
        for f in list(d):
            if f[0] == "imp" and f[1] in d and f[2] not in d: d[f[2]] = (d[f], d[f[1]]); ch = True
    return d
def proper(s):
    a, e = spine(parse(s)); return all(map(premise_form, a)) and e in closure(a)
@check(31, "p23 r15, the four formulas of I are proper implication formulas (the consequence got by detachment alone)")
def _(): return all(proper(G[k]) for k in KW), str([proper(G[k]) for k in KW])
def curry(ps, e):
    for p in reversed(ps): e = ("imp", p, e)
    return e
def derive_all(cases):
    n = 0
    for ps in cases:
        for e, t in closure(ps).items():
            term = compile_(L(" ".join(f"p{i}" for i in range(len(ps))), t), IC)
            if not instance_of(show(curry(ps, e)), show(typ(term, I_AX))): return False, show(curry(ps, e))
            n += 1
    return True, f"{n} formulas derived"
def nested(vs, m): return [curry([("var", x) for x in w[:-1]], ("var", w[-1])) for k in range(1, m + 2) for w in itertools.product(vs, repeat=k)]
@check(32, "p23 r12-r18 with p24 r02-r04, proper implication formulas derivable from I (sample)")
def _():
    random.seed(1); F = nested("ABC", 2); F2 = nested("ABCD", 3)
    return derive_all([p for k in (1, 2) for p in itertools.product(F, repeat=k)] + [[random.choice(F2) for _ in range(random.choice((3, 4)))] + [("var", x) for x in random.sample("ABCD", 2)] for _ in range(300)])
@check(33, "p23 r16 as read, brackets balanced?")
def _(): 
    s = r"\frP_1 \seq (\frP_2 \seq \dots \seq (\frP_t \seq \frP_k)"; return s.count("(") == s.count(")"), f"{s.count('(')} opened, {s.count(')')} closed"
def chain(k, last): return curry([("var", f"P{i}") for i in range(1, k + 1)], ("var", f"P{last}"))
@check(34, "p23 r16 as read (premises to t, consequence index k not bound by t)")
def _():
    bad = [(t, k) for t in range(2, 5) for k in range(1, 6) if not taut(show(chain(t, k)))]
    return not bad, f"no identity for (t,k) = {bad[:3]}"
@check(35, "p23 r16 with indices k, h, h <= k: derived from I for k up to 6")
def _(): return all(derives(compile_(L(" ".join(f"p{i}" for i in range(1, k + 1)), f".p{h}"), IC), I_AX, show(chain(k, h))) for k in range(1, 7) for h in range(1, k + 1))
check(36, "p23 r18, instance of I.1")(lambda: bool(instance_of("Ph->(Pk->Ph)", G["I1"])))
@check(37, "p23 r20-r22, more is derivable from I: arbitrary implicational premises")
def _():
    g = "((A->A)->B)->B"; t = compile_(L("h", ap(".h", L("a", ".a"))), IC)
    random.seed(2); F = nested("AB", 2); X = F + [("imp", x, y) for x in F for y in F[:6] if x[0] == "imp"]
    ok, n = derive_all([[random.choice(X), random.choice(X), random.choice(X)] for _ in range(300)])
    return derives(t, I_AX, g) and not proper(g) and ok, f"((A->A)->B)->B derived and not proper; {n} from arbitrary premises"

# ---------- page 24
w, f, u = "w", "f", "u"; V = (w, f, u)
imp = {}; clash = []
def put(t, k, x):
    if t.setdefault(k, x) != x: clash.append(k)
for A in V: put(imp, (A, w), w); put(imp, (w, A), A); put(imp, (A, A), w); put(imp, (f, A), w)
put(imp, (u, f), f)
con, dis = {}, {}
for A in V:
    put(con, (A, A), A); put(dis, (A, A), A); put(con, (A, w), A); put(dis, (A, f), A); put(con, (A, f), f); put(dis, (A, w), w)
nsym = (len(con), len(dis))
for t in (con, dis):
    for (a, b), x in list(t.items()): put(t, (b, a), x)
iff = {(a, b): con[(imp[(a, b)], imp[(b, a)])] for a in V for b in V}
TB = {"imp": imp, "and": con, "or": dis, "iff": iff}
check(38, "p24 r20-r22, the equations give a complete table of the implication without contradiction")(lambda: (len(imp) == 9 and not clash, f"{len(imp)} of 9 places, clashes {clash}"))
check(39, "p24 r23-r25, the equations give complete tables of & and v without contradiction")(lambda: (len(con) == len(dis) == 9 and not clash, f"{nsym} places given, the rest by commutativity"))
@check(40, "p24 r25-r26, all formulas of I-IV take w, detachment keeps w")
def _():
    bad = [k for k in G if group(k) != "V" and matrix_taut(G[k], TB, [w], V)]
    return not bad and imp[(w, f)] != w and imp[(w, u)] != w, f"~ taken as (A->B)&(B->A), since the page leaves its definition blank; {bad or 'thirteen formulas'}"
val = lambda s: matrix_value(s, {"w": w, "f": f, "u": u}, TB)
check(41, "p24 r27, the values one by one")(lambda: ([val(x) for x in ("((u->f)->u)->u", "(f->u)->u", "w->u", "u")] == [u] * 4 and imp[(u, f)] == f and imp[(f, u)] == w, "all four u"))
check(42, "p24 r17-r18, Peirce's formula: identity, and not derivable from I")(lambda: (taut("((A->B)->A)->A") and matrix_taut("((A->B)->A)->A", TB, [w], V) is not None, "refuted by the table of r20-r22"))
check(43, "p24 r28 first formula as read: takes the value of the example u v (u->f) by A=u, B=f; identity?")(lambda: (taut("A|(A|B)") and bool(instance_of("u|(u->f)", "A|(A|B)")), f"identity {taut('A|(A|B)')}"))
check(44, "p24 r28, the values; the formula with -> is an identity and not derivable from I-IV")(lambda: (val("u|(u->f)") == val("u|f") == u and taut("A|(A->B)") and matrix_taut("A|(A->B)", TB, [w], V) is not None, "u, u, u"))
FULL = {**I_AX, "CP": G["V1"], "CL": G["V2"], "DNE": G["V3"], **{k: G[k] for k in G if group(k) in ("II", "III", "IV")}}
def full(ax, CL):
    d, c = fromKWCB(ax, "K", "W", "C", "B", "CP", CL, "DNE"); k = lambda t: compile_(t, c)
    adj = k(L("a b", ap("II3", ap("K", ".a"), ap("K", ".b"), c["I"]))); efq = d["~A->(A->B)"]
    neg = lambda t: ("CP", t)
    d.update({"A->(B->A&B)": adj, "~A->~(A&B)": neg("II1"), "~B->~(A&B)": neg("II2"), "A->A|B": "III1", "B->A|B": "III2",
      "~A->(~B->~(A|B))": k(L("n m", ap(CL, L("o", ap(efq, ".n", ap("III3", c["I"], ap(efq, ".m"), ".o")))))),
      "A->(B->(A<->B))": k(L("a b", ap("IV3", ap("K", ".b"), ap("K", ".a")))),
      "~A->(~B->(A<->B))": k(L("n m", ap("IV3", ap(efq, ".n"), ap(efq, ".m")))),
      "A->(~B->~(A<->B))": k(L("a m", ap("CP", L("e", ap("IV1", ".e", ".a")), ".m"))),
      "~A->(B->~(A<->B))": k(L("n b", ap("CP", L("e", ap("IV2", ".e", ".b")), ".n")))})
    return d
check(45, "p24 r13-r15, I-V complete: Kalmar's lemmas for all five signs derived")(lambda: verify(FULL, full(FULL, "CL")))
@check(46, "p22 r14 'or also': the same with A->~~A as second formula of V")
def _():
    ax = {**FULL, "DNI": "A->~~A"}; del ax["CL"]
    CL = compile_(L("f", ap("CP", L("a", ap("CP", ap("K", ".a"), ap(".f", ".a"))), ap("DNI", ("W", "K")))), IC)
    return verify(ax, full(ax, CL))
@check(47, "p24 r08-r12, V brings new formulas in -> alone: Peirce's formula from I and V")
def _():
    ax = {k: FULL[k] for k in ("K", "W", "C", "B", "CP", "CL", "DNE")}
    return derives(fromKWCB(ax, *("K", "W", "C", "B", "CP", "CL", "DNE"))[0]["((A->B)->A)->A"], ax, "((A->B)->A)->A") and matrix_taut("((A->B)->A)->A", TB, [w], V) is not None
def prove(ctx, g, seen, d):
    if g[0] == "imp":
        x = f".h{d}"; t = prove(ctx if g[1] in ctx else {**ctx, g[1]: x}, g[2], seen, d + 1)
        return None if t is None else ("\\", x, t)
    key = (frozenset(ctx), g)
    if key in seen: return None
    for h, v in ctx.items():
        a, e = spine(h)
        for cut in range(len(a) + 1):
            if curry(a[cut:], e) == g:
                r = v
                for x in a[:cut]:
                    t = prove(ctx, x, seen | {key}, d)
                    if t is None: r = None; break
                    r = (r, t)
                if r is not None: return r
    return None
def upsets(n, le):
    S = [frozenset(s) for k in range(n + 1) for s in itertools.combinations(range(n), k) if all(y in s for x in s for y in range(n) if (x, y) in le or x == y)]
    top = frozenset(range(n)); i = lambda a, b: frozenset(x for x in range(n) if all(y not in a or y in b for y in range(n) if (x, y) in le or x == y))
    t = {"imp": {(a, b): i(a, b) for a in S for b in S}, "and": {(a, b): a & b for a in S for b in S}, "or": {(a, b): a | b for a in S for b in S}}
    t["iff"] = {(a, b): t["imp"][(a, b)] & t["imp"][(b, a)] for a in S for b in S}
    return t, top, S
@check(48, "p24 r06-r11, II-IV bring nothing new in -> alone: every formula in A, B with up to 4 arrows")
def _():
    frames = [(1, set()), (2, {(0, 1)}), (3, {(0, 1), (0, 2), (1, 2)}), (3, {(0, 1), (0, 2)}), (4, {(0, 1), (0, 2), (0, 3), (1, 3)}), (5, {(0, 1), (0, 2), (0, 3), (0, 4), (1, 3), (1, 4), (2, 4)}), (5, {(0, 1), (0, 2), (0, 3), (0, 4), (1, 3), (2, 4)})]
    alg = [upsets(*x) for x in frames]
    if any(matrix_taut(G[k], t, [top], S) for t, top, S in alg for k in G if group(k) != "V"): return False, "algebra wrong"
    lev = {0: [("var", "A"), ("var", "B")]}
    for n in range(1, 5): lev[n] = [("imp", x, y) for i in range(n) for x in lev[i] for y in lev[n - 1 - i]]
    der = ref = 0; und = []
    for n in lev:
        for g in lev[n]:
            t = prove({}, g, frozenset(), 0)
            if t is not None:
                if not derives(compile_(t, IC), I_AX, show(g)): return False, "derivation wrong " + show(g)
                der += 1
            elif any(matrix_taut(show(g), t, [top], S) for t, top, S in alg): ref += 1
            else: und.append(show(g))
    return not und, f"{der} derived from I, {ref} refuted in an algebra where I-IV hold, {len(und)} undecided {und[:2]}"
# repaired readings
T(49, "p21 r07 repaired", "A->(~A->B)")
check(50, "p22 r05 formula 4 repaired: independent of I.1-I.3 (four values)")(lambda: taut(G["I4"]) and separates(M["I4"], [G["I1"], G["I2"], G["I3"]], G["I4"]))
T(51, "p22 r12 repaired", G["IV3"])
T(52, "p22 r13 repaired", G["V1"])
