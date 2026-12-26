import sys, os, itertools
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
from hertz import *
from hilbert import *
from logic import taut, matrix_taut, matrix_value, from_tex, parse, instance_of, subst
CL = []
def claim(f): CL.append(f); return f

# ------------------------------------------------------------------ page 38
@claim
def L01():
    fwd = [(0, k) for k in range(1, 5)]; back = [(k + 1, k) for k in range(1, 5) if k + 1 <= 4]
    drawn = [(0, 1), (0, 2), (0, 3), (0, 4), (2, 1), (3, 2), (4, 3)]
    return sorted(fwd + back) == sorted(drawn), "7 arrowheads drawn = 4 + 3 sentences with indices up to 4"
@claim
def L02():
    N = 24; b = base1(N)
    return all(der(S([k + n], k), b) for k in range(1, 12) for n in range(1, 13)), "all k<=11, n<=12 derivable"
def closed(one, und, N=6):
    """is the listed system the closed one?  one: sentences 1) as pairs; und: immediate inference applied to 1)"""
    b = base1(3 * N); bad = None
    for K in subsets(range(N + 1)):
        for c in range(N + 1):
            listed = c in K or (any((x, c) in one for x in K) if und else len(K) == 1 and (K[0], c) in one)
            if listed != der(S(K, c), b) and bad is None: bad = (K, c, "listed" if listed else "derivable, not listed")
    return bad
F1 = {(0, k) for k in range(1, 40)}; F2 = {(k + n, k) for k in range(1, 40) for n in range(1, 40)}
@claim
def L03():
    r = {(a, u): closed(F2 | (F1 if a else set()), u) for a in (0, 1) for u in (0, 1)}
    assert [k for k in r if r[k] is None] == [(1, 1)]
    return r[0, 0] is None, f"counterexample {r[0, 0]}; only with both repairs right (indices <= 6)"
@claim
def L04(): return closed(F1 | F2, 1) is None, f"with a_0->a_k right; without: {closed(F2, 1)}"
@claim
def L05():
    k0 = F1 | {(0, 0)} | {(k + n, k) for k in range(40) for n in range(1, 40)}
    n1 = F1 | {(k + 1, k) for k in range(1, 40)}
    return closed(F1 | F2, 1) is None and closed(k0, 1) and closed(n1, 1) and True, f"k,n>=1 right; k from 0 wrong {closed(k0, 1)[:2]}; n=1 alone wrong {closed(n1, 1)[:2]}"
@claim
def L06():
    return all(der(S([0], k), [S([0], k + l), S([k + l], k)]) for k in range(1, 40) for l in range(1, 40)), "one syllogism, k,l < 40"
def remain(sys, N, win):
    return {s for i, s in enumerate(sys) if max(s[0] | {s[1]}) <= win and indep(sys, i)}
N_, W_ = 24, 8
lin = [S([0], k) for k in range(1, N_ + 1)] + [S([k + l], k) for k in range(1, N_) for l in range(1, N_ - k + 1)]
@claim
def L07():
    want = {S([k + l], k) for k in range(1, W_) for l in range(1, W_ - k + 1)}; got = remain(lin, N_, W_)
    b = remain(base1(N_), N_, W_)
    return got == want, f"{len(want - got)} of {len(want)} are dependent, e.g. a_3->a_1; also not what is left of r02: {b == want}"
@claim
def L08():
    want = {S([k + 1], k) for k in range(1, W_)}
    return remain(lin, N_, W_) == want == remain(base1(N_), N_, W_), "with index 1: exactly these remain, from 1) and from r02 (indices <= 8)"
@claim
def L09():
    m = all(true(S([k + l], k), {0}) for k in range(1, 60) for l in range(1, 60)) and not true(S([0], 1), {0})
    return m, "the set {0} satisfies every a_{k+l}->a_k and not a_0->a_1"
@claim
def L10():
    return all(der(s, sys1(20)) for s in base1(20)) and all(der(s, base1(20)) for s in sys1(20)), "each system derives the other, k <= 20"
@claim
def L11():
    s = sys1(20); t = all(indep(s, i) for i in range(len(s)))
    m1 = all(true(x, range(k)) == (x != A(k)) for k in range(1, 20) for x in s)
    m2 = all(true(x, {k + 1}) == (x != D(k)) for k in range(1, 20) for x in s)
    return t and m1 and m2, "all 39 independent for k<=20; models {0..k-1} and {k+1}"
@claim
def L12():
    ok = all(A(k)[0] > S([0], k)[0] and A(k)[1] == k for k in range(2, 40)) and all(der(S([0], k), base1(41)) for k in range(2, 40))
    return ok, "for k>=2 it is a_0->a_k with premises added (k=1: nothing added)"
@claim
def L13(): return A(1) == S([0], 1) and A(2) == S([0, 1], 2), "r19 and r21 are the cases k=1 and k=2"

# ------------------------------------------------------------------ page 39
@claim
def L14():
    E = range(4); sent = [S(K, b) for K in subsets(E) for b in E]; sets = [set(M) for M in subsets(E)]
    triv = all(true(s, M) for s in sent if s[1] in s[0] for M in sets)
    im = all(true(S(s[0] | {x}, s[1]), M) for s in sent for x in E for M in sets if true(s, M))
    syl = all(true(S(s[0] | (t[0] - {s[1]}), t[1]), M) for s in sent for t in sent if s[1] in t[0] for M in sets if true(s, M) and true(t, M))
    return triv and im and syl, "trivial sentences true, both rules keep truth in all 16 sets of 4 elements"
@claim
def L15():
    # '-> a_k' read as a sentence without premises is true in M exactly if k is in M
    return all(true(S([], k), M) == (k in M) for M in map(set, subsets(range(5))) for k in range(5)), "both readings give the same condition: k in the set"
M5 = set(range(5))
@claim
def L16(): return true(S([0, 1, 2, 3, 4], 5), M5), "a_0...a_4->a_5 is false in {0,1,2,3,4} (premises in, 5 not)"
@claim
def L17(): return all(true(A(k), M5) for k in range(1, 5)), "a_0...a_{k-1}->a_k true for k=1,2,3,4"
@claim
def L18(): return all(k in M5 for k in range(1, 5)), "the conclusions 1..4 belong to the set"
@claim
def L19():
    return all(true(A(k), M5) and 5 in A(k)[0] for k in range(6, 200)) and all(5 not in A(k)[0] for k in range(1, 6)), "5 is a premise exactly for k>=6; all true (k<200)"
@claim
def L20(): return all(true(D(k), M5) for k in range(1, 200)), "true for k<200"
@claim
def L21(): return not true(A(5), M5), "false in the set"
@claim
def L22():
    s = sys1(20); i = s.index(A(5)); return indep(s, i), "not derivable from the others (k<=20), and by L17, L19-L21"
@claim
def L23():
    ok = all(true(x, {k + 1}) == (x != D(k)) for k in range(1, 40) for x in sys1(41)); return ok, "{k+1} violates a_{k+1}->a_k alone (not on the page)"
@claim
def L24(): return Fr(3, 4) < Fr(7, 8) and all(x in points(3) for x in (Fr(3, 4), Fr(7, 8))), "3/4 < 7/8, both of the form p/2^n"
@claim
def L25():
    P = points(5); ok = True
    for x, y in itertools.combinations(P, 2):
        z = (x + y) / 2; ok = ok and x < z < y and z in points(6) and der(S([x], y), [S([x], z), S([z], y)])
    return ok, "528 sentences (denominator <= 32), each a chain of two others over the midpoint"

# ------------------------------------------------------------------ page 40
def fs(s):
    p, c = s.split(">"); return S(map(Fr, p.split()), Fr(c))
R = {2: ["0>1"], 3: ["0 1>1/2", "1/2>1"], 4: ["0 1/2>1/4", "1/4>1/2", "1/2 1>3/4", "3/4>1"],
     6: ["0 1/4>1/8", "1/8>1/4", "1/4 1/2>3/8", "3/8>1/2"], 7: ["1/2 3/4>5/8", "5/8>3/4", "3/4 1>7/8", "7/8>1"]}
R = {k: [fs(x) for x in v] for k, v in R.items()}; page = sum(R.values(), [])
@claim
def L26(): return R[2] == level(0) and R[3] == level(1) and R[4] == level(2) and R[6] + R[7] == level(3), "1+2+4+8 sentences = the midpoint rule, in the same order"
@claim
def L27(): return all(any(x < s[1] for x in s[0]) for s in page), "each has a premise below the conclusion, so it comes from the order"
@claim
def L28(): return all(der(S([x], y), page) for x, y in itertools.combinations(points(3), 2)), "all 36 sentences a_x->a_y with denominators <= 8 derivable"
@claim
def L29():
    n = [sum(1 for M in map(set, subsets(points(3))) if [t for t in page if not true(t, M)] == [s]) for s in page]
    return all(n) and all(indep(page, i) for i in range(15)), "for each of the 15 some of the 512 sets violates it alone"
@claim
def L30():
    s = sys2(6); P = points(6); ok = True
    for (p, c) in s:
        if len(p) == 2: l, r = sorted(p); M = {l} | {x for x in P if x >= r}
        else: M = set(p)
        ok = ok and [t for t in s if not true(t, M)] == [(p, c)]
    s5 = sys2(5); ok2 = all(der(S([x], y), s5) for x, y in itertools.combinations(points(5), 2))
    return ok and ok2 and len(s) == 127, "continued to 1/64: 127 sentences, each violated alone by a set; complete to 1/32"
@claim
def L31(): return all(s[1].denominator == d or len(s[0]) == 1 and min(s[0]).denominator == d for r, d in ((3, 2), (4, 4), (6, 8), (7, 8)) for s in R[r]) and R[2][0][1].denominator == 1, "new denominators by rows: 1, 2, 4, 8, 8"
@claim
def L32(): return 1 + 2 + 4 + 8 == 1 + 4 + 8 + 2 == len(page), "drawn arrowheads 1+4+8+2 = intervals of length 1, 1/4, 1/8, 1/2"
def rule_from(ax_, label, prem, concl):
    g = list(prem); m = app(ax(label, ax_), ax("given", prem[0]), ax("given", prem[1])); return check(m, concl, [label], given=g)
def holds2(prem, c): return taut(f"({prem[0]}) & ({prem[1]}) -> ({c})")
@claim
def L33(): 
    return holds2(["A -> B", "A -> C"], "A -> B & C") and rule_from("(A -> B) -> ((A -> C) -> (A -> B & C))", "II3", ["A -> B", "A -> C"], "A -> B & C") > 0, "valid; from II 3) by two detachments"
@claim
def L34(): return holds2(["B -> A", "C -> A"], "B | C -> A") and rule_from("(B -> A) -> ((C -> A) -> (B | C -> A))", "III3", ["B -> A", "C -> A"], "B | C -> A") > 0, "valid; from III 3) by two detachments"
A_, B_, C_ = P("A"), P("B"), P("C")
def tgt(c="C"): return P(f"B | C -> ((B -> A) -> (({c} -> A) -> A))")
def proof25():
    b, c, a = v("b", B_), v("c", C_), v("a", A_); f, g = v("f", "B -> A"), v("g", "C -> A")
    return rule("disj", [lams([b, f, g], app(f, b)), lams([c, f, g], app(g, c))], tgt())
def proof24(p25):
    d, f, g = v("d", "B | C"), v("f", "B -> A"), v("g", ty(p25)[2][2][1]); return d, f, g, app(p25, d, f)
T24 = "(B -> A) -> ((C -> A) -> (B | C -> A))"
@claim
def L35():
    d, f, g = v("d", "B | C"), v("f", "B -> A"), v("g", "C -> A"); m = lams([f, g, d], app(proof25(), d, f, g))
    n = check(m, T24, I, ["disj"]); return n > 0, f"III 3) proved from I and the schema, {n} lines checked"
@claim
def L36(): return from_tex(r"$(B \seq A) \seq ((C \seq A) \seq (B \lor C \seq A))$") == T24 and taut(T24), "sign for sign III 3) of p. 22; a tautology"
RAW = r"B \lor C \seq \{(B \seq A) \seq ((C \lor C \seq A) \seq A))\}"
@claim
def L37():
    o = sum(RAW.count(x) for x in "({"); c = sum(RAW.count(x) for x in ")}"); fits = []
    for i, ch in enumerate(RAW):
        if ch == ")":
            t = RAW[:i] + RAW[i + 1:]
            try: f = parse(from_tex("$" + t + "$") or "?")
            except ValueError: continue
            if f not in fits: fits.append(f)
    good = [f for f in fits if taut(f)]
    return o == c, f"{o} opening, {c} closing; striking one ')' gives {len(fits)} formulas, {len(good)} a tautology"
@claim
def L38(): return taut(tgt("(C | C)")) and taut(tgt()), "tautology with C v C and with C (surplus bracket left out)"
def suff(c, schema):
    d, f, g = v("d", "B | C"), v("f", "B -> A"), v("g", "C -> A"); s = f"B | C -> ((B -> A) -> (({c} -> A) -> A))"
    x = ax("given", s)
    if schema:
        q = v("q", "C"); i = lam(q, q); e = v("e", f"{c}"); r = rule("disj", [i, i], f"{c} -> C"); g2 = lam(e, app(g, app(r, e)))
    else: g2 = g
    return check(lams([f, g, d], app(x, d, f, g2)), T24, I, ["disj"] if schema else [], given=[s])
@claim
def L39():
    a, b = suff("(C | C)", 1), suff("C", 0); return a > 0, f"III 3) follows with I and the schema (via CvC->C), {a} lines"
def twov(orr, f):
    t = {"imp": {(x, y): max(1 - x, y) for x in (0, 1) for y in (0, 1)}, "or": orr}; return matrix_taut(f, t, [1], [0, 1])
@claim
def L40():
    one = {(x, y): 1 for x in (0, 1) for y in (0, 1)}
    ref = twov(one, tgt("(C | C)")) is None and twov(one, T24) is not None
    b = suff("C", 0); return b > 0 and ref, f"with C->A III 3) follows by I alone ({b} lines); with CvC->A not by I alone (table v = always true)"

# ------------------------------------------------------------------ page 41
@claim
def L41(): n = check(proof25(), tgt(), I, ["disj"]); return n > 0, f"proved from I and the schema, {n} lines checked"
a, b = v("a", A_), v("b", B_)
def pAB(): return rule("conj2", [ax("I1", "A -> (B -> A)"), lams([a, b], b)], "A -> (B -> A & B)")
@claim
def L42():
    n = check(ax("I1", "A -> (B -> A)"), "A -> (B -> A)", I), check(lams([a, b], b), "A -> (B -> B)", I); return all(n), f"I 1) itself; A->(B->B) from I in {n[1]} lines"
@claim
def L43(): n = check(pAB(), "A -> (B -> A & B)", I, ["conj2"]); return n > 0, "instance of the schema: A, A', B, C := A, B, A, B"
@claim
def L44():
    x, f, g = v("x", A_), v("f", "A -> B"), v("g", "A -> C"); gv = "A -> (B -> A & B)"
    m = lams([f, g, x], app(ax("given", "B -> (C -> B & C)"), app(f, x), app(g, x)))
    n = check(m, SCH["II3"], I, given=[gv]); return n > 0, f"II 3) from it and I, {n} lines checked"
@claim
def L45(): return taut("(A -> (D -> B)) & (A -> (D -> C)) -> (A -> (D -> B & C))"), "valid"
V = "wfabc"
def tables(comm=True):
    I_, A2, O2 = {}, {}, {}; clash = []
    def put(t, k, val):
        if t.setdefault(k, val) != val: clash.append(k)
    for x in V:
        put(I_, (x, x), "w"); put(I_, ("f", x), "w")
        for y in V:
            if x != y and x != "f": put(I_, (x, y), y)
        put(A2, ("w", x), x); put(O2, (x, "f"), x); put(A2, (x, x), x); put(O2, (x, x), x); put(A2, ("f", x), "f"); put(O2, ("w", x), "w")
        for y in "abc":
            if x in "abc" and x != y: put(A2, (x, y), "f"); put(O2, (x, y), "w")
    if comm:
        for t in (A2, O2):
            for (x, y), z in list(t.items()): put(t, (y, x), z)
    return {"imp": I_, "and": A2, "or": O2}, clash
T, CLASH = tables()
val = lambda f, **k: matrix_value(f, k, T)
mt = lambda f: matrix_taut(f, T, ["w"], V)
@claim
def L46(): return not CLASH and all(len(T[k]) == 25 for k in T), "25 values each for ->, &, v; no pair given two values"
@claim
def L47(): return all(T["imp"][x, "w"] == "w" and T["imp"]["w", x] == x for x in V), "both follow from r17, r18 for all five values"
@claim
def L48():
    t, c = tables(False); return not c and T == tables()[0] and all(len(t[k]) < 25 for k in ("and", "or")), f"without it only {len(t['and'])} and {len(t['or'])} of 25 values are fixed for &, v"
# L49, L62, L63: nothing to compute (see ledger.tsv)
@claim
def L50():
    ok = all(mt(SCH[k]) is None for k in I); mpk = all(y == "w" for y in V if T["imp"]["w", y] == "w")
    return ok and mpk, "I 1)-4) always w; from w and w->y=w follows y=w"
@claim
def L51(): return all(mt(SCH[k]) is None for k in ("II1", "II2", "III1", "III2", "III3")), "always w"
def keeps(f1, f2, g, names):
    for t in itertools.product(V, repeat=len(names)):
        e = dict(zip(names, t))
        if val(f1, **e) == "w" == val(f2, **e) and val(g, **e) != "w": return e
@claim
def L52(): return keeps("A -> B", "A -> C", "A -> B & C", "ABC") is None and keeps("B -> A", "C -> A", "B | C -> A", "ABC") is None, "both schemata of p. 40 lead from w to w"
@claim
def L53(): r = mt(SCH["II3"]); x = val(SCH["II3"], A="w", B="a", C="b"); return r is not None and x == "f", f"value {x} for A,B,C = w,a,b"
@claim
def L54(): r = keeps("A -> (D -> B)", "A -> (D -> C)", "A -> (D -> B & C)", "ABCD"); return r is not None, f"not kept: {r}"
D1 = r"$(p\&(q \lor r)) \seq (p \&q) \lor (p\& r)$"; D2 = r"$(p\lor q) \& (p \lor r) \seq p \lor (q\& r)$"
D1, D2 = (from_tex(x) for x in (D1, D2))
@claim
def L55(): x = val(D1, p="a", q="b", r="c"); return x != "w", f"value {x} for p,q,r = a,b,c"
@claim
def L56(): x = val(D2, p="a", q="b", r="c"); return x != "w", f"value {x} for p,q,r = a,b,c"
@claim
def L57():
    def du(f):
        return ("imp", du(f[2]), du(f[1])) if f[0] == "imp" else (({"and": "or", "or": "and"}[f[0]],) + tuple(map(du, f[1:])) if f[0] != "var" else f)
    return du(parse(D1)) == parse(D2), "& and v exchanged, implication turned round: sign for sign"
@claim
def L58():
    AX = I + ["II1", "II2", "II3", "III1", "III2", "III3"]; p, q, r = (P(x) for x in "pqr")
    def con(x, y): return ("and", x, y)
    def dis(x, y): return ("or", x, y)
    def pair(m, n):
        X, Y = ty(m), ty(n); t = v("t", X); return app(ax("II3", imp(imp(X, X), imp(imp(X, Y), imp(X, con(X, Y))))), lam(t, t), app(ax("I1", imp(Y, imp(X, Y))), n), m)
    def fst(m): X = ty(m); return app(ax("II1", imp(X, X[1])), m)
    def snd(m): X = ty(m); return app(ax("II2", imp(X, X[2])), m)
    def inl(m, Y): X = ty(m); return app(ax("III1", imp(X, dis(X, Y))), m)
    def inr(X, m): Y = ty(m); return app(ax("III2", imp(Y, dis(X, Y))), m)
    def case(d, f, g): t = ty(f)[2]; return app(ax("III3", imp(ty(f), imp(ty(g), imp(ty(d), t)))), f, g, d)
    h = v("h", parse(D1)[1]); x, y, z = v("x", p), v("y", q), v("z", r)
    m1 = lam(h, case(snd(h), lam(y, inl(pair(fst(h), y), con(p, r))), lam(z, inr(con(p, q), pair(fst(h), z)))))
    k = v("k", parse(D2)[1]); left = lam(x, inl(x, con(q, r)))
    m2 = lam(k, case(fst(k), left, lam(y, case(snd(k), left, lam(z, inr(p, pair(y, z)))))))
    n = check(m1, D1, AX), check(m2, D2, AX); return all(n), f"with II 3) both are provable from I-III ({n[0]} and {n[1]} lines checked)"
NEG = dict(zip(V, "fwbca")); R24 = ["A -> w_", "f_ -> A", "w_ -> A | ~A", "A & ~A -> f_"]
def ok24(neg):
    t = dict(T, **{"not": neg}); return [all(matrix_value(f, {"A": x, "w_": "w", "f_": "f"}, t) == "w" for x in V) for f in R24]
@claim
def L59(): return all(ok24(NEG)), "all four w for every A, with the negation of p. 42, r02"
@claim
def L60():
    n = [d for d in itertools.product(V, repeat=5) if all(ok24(dict(zip(V, d))))]
    return tuple("fwbca") in n and L50()[0] and L51()[0] and L52()[0] and L53()[0] and L55()[0] and L56()[0], f"the old values are untouched; {len(n)} negation tables would do, his is one"
@claim
def L61():
    c = [x for x in V if all(T["imp"][x, z] == "w" for z in (T["imp"]["a", "b"], T["imp"]["b", "a"]))]
    iv3 = [x for x in c if T["imp"][T["imp"]["a", "b"], T["imp"][T["imp"]["b", "a"], x]] == "w"]
    E = P("E"); Q = P("A -> B"); e, x, y = v("e", E), v("x", A_), v("y", B_)
    u, t = v("u", A_), v("t", Q)
    # E stands for A ~ (A -> B); g1, g2, g3 are IV 1)-3) for it
    def G(l, f): return ax("given", f)
    ab = app(ax("I2", "(A -> (A -> B)) -> (A -> B)"), app(G(1, "E -> (A -> (A -> B))"), e)); aa = app(G(2, "E -> ((A -> B) -> A)"), e, ab)
    both = rule("conj", [lam(e, aa), lam(e, app(ab, aa))], "E -> A & B")
    mk = app(G(3, "(A -> (A -> B)) -> (((A -> B) -> A) -> E)"), lam(u, lam(v("s", A_), y)), lam(t, x))
    n = check(lams([x, y], app(both, mk)), "A -> (B -> A & B)", I, ["conj"], given=["E -> (A -> (A -> B))", "E -> ((A -> B) -> A)", "(A -> (A -> B)) -> (((A -> B) -> A) -> E)"])
    return iv3 == [] and n > 0, f"no value of a~b satisfies IV; with IV the simple schema gives A->(B->A&B) ({n} lines)"

if __name__ == "__main__":
    for f in CL:
        r, t = f(); print(f"{f.__name__}\t{'PASS' if r else 'FAIL'}\t{t}")
