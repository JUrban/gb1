"""Checks for answer_v2.md (R061); K01-K11 as handed in with answer.md, K12 is from the first mend, K13 and K14 from the second.  Run from the top of the folder."""
import itertools, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conserv import *
import conserv
from logic import taut
t0 = time.time(); n = [0]; bad = [0]
def K(ok, text):
    n[0] += 1; bad[0] += not ok; print("K%02d %s %s" % (n[0], "PASS" if ok else "FAIL", text))
v = lambda x: ("var", x)
A, B, C, D = map(v, "ABCD")
G14 = tuple(k for k in AXS if k[0] == "I")            # I, II, III, IV
G14V = G14 + ("V1", "V2", "V2b")

# K01 the judge
s = S(A, B, C); wrong = [mp(ax("I1", A=A, B=B), (imp(ax("I1", A=A, B=B)[0], B), "hyp")), (B, "mp", ax("I1", A=A, B=B), ax("I2", A=A, B=B)),
                         (imp(A, B), "ax", "I1", {"A": A, "B": B}), ax("II1", A=A, B=B)]
K(check(s, I) and s[0] == parse("(A->(B->C))->((A->B)->(A->C))") and all(check(w, I) is None for w in wrong)
  and all(taut(AXS[k]) for k in AXS), "S from I2, I3, I4 in %d lines; the judge refuses 4 wrong derivations; all axioms identical" % check(s, I))

# K02 pure formulas are not changed
def trees(k, at):
    if k == 0: return [v(a) for a in at]
    return [imp(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]
tr = Tr("ABC"); F = [f for k in range(6) for f in trees(k, "AB")]
K(all(tr.T(f) == [f] for f in F), "the translation leaves every pure -> formula unchanged (all %d in A, B up to 5 arrows)" % len(F))

# K03 the translated axioms are derivable from I
def group(names, P, parts):
    cnt = 0
    for name in names:
        need = sorted(variables(AX[name]))
        for t in itertools.product(parts, repeat=len(need)):
            sb = dict(zip(need, t)); T = Tr(P); r = T.axiom(name, sb)
            if [q[0] for q in r] != T.T(inst(AX[name], sb)) or not r or any(not pure(q[0]) or not check(q, I) for q in r): return None
            cnt += len(r)
    return cnt
parts = [parse(x) for x in ("A", "A -> B", "A & B", "A | B", "(A | B) & C", "(A & C) -> (B | C)", "A <-> B")]
c1 = group(G14, "ABC", parts)
K(c1, "I-IV, every schema with 7 kinds of parts in every combination: %s translated formulas, each derived from I" % c1)
c2 = group(("V1", "V2", "V2b"), ["A", "B", "C", FALSUM], parts + [parse("~A"), parse("~(A | ~B)")])
K(c2, "V1 and both forms of V2 likewise, a bar read as -> f0: %s formulas" % c2)
c3 = group(("III1", "III2", "III3"), "ABCDEF", [parse("A"), parse("(A & (B & C)) -> ((D | E) & F)")])
K(c3, "III again with 6 variables and longer lists: %s formulas" % c3)

# K06 whole derivations: normal proofs of pure formulas, with detours through II-IV (V1, V2) put in at random places
def prove(goal, ctx, d, detour):
    """a proof of the pure formula goal from the premises ctx (search to depth d) or None; detour() may bend any part"""
    hs, g = [], goal
    while g[0] == "imp": hs.append(g[1]); g = g[2]
    cx = ctx + hs
    if d == 0: return None
    for h in cx:
        args, t = [], h
        while t[0] == "imp": args.append(t[1]); t = t[2]
        if t != g: continue
        qs = []
        for x in args:
            q = prove(x, cx, d - 1, detour)
            if q is None: break
            qs.append(q)
        else: return lam(hs, detour(app(hyp(h), qs)))
    return None
def bend(rnd, kinds, left):
    def f(p):
        if not left[0] or rnd.random() < 0.4: return p
        left[0] -= 1; X = p[0]; E = imp(X, X); e = lam([X], hyp(X)); k = rnd.choice(kinds); Z = v(rnd.choice("ABC"))
        def pair(Y, y):                                # X & Y from p and y : Y
            return app(ax("II3", A=E, B=X, C=Y), [mp(p, ax("I1", A=X, B=E)), mp(y, ax("I1", A=Y, B=E)), e])
        if k == "and1": return mp(pair(E, e), ax("II1", A=X, B=E))
        if k == "and2":
            q = app(ax("II3", A=E, B=E, C=X), [mp(e, ax("I1", A=E, B=E)), mp(p, ax("I1", A=X, B=E)), e]); return mp(q, ax("II2", A=E, B=X))
        if k == "or1": Y = ("and", X, Z); return app(ax("III3", A=X, B=X, C=Y), [e, ax("II1", A=X, B=Z), mp(p, ax("III1", A=X, B=Y))])
        if k == "or2": Y = ("and", Z, X); return app(ax("III3", A=X, B=Y, C=X), [ax("II2", A=Z, B=X), e, mp(p, ax("III2", A=Y, B=X))])
        if k == "iff":
            Y = imp(E, X); q = app(ax("IV3", A=X, B=Y), [ax("I1", A=X, B=E), lam([Y], mp(e, hyp(Y)))])
            return mp(mp(mp(p, ax("I1", A=X, B=E)), mp(q, ax("IV2", A=X, B=Y))), lam([X], hyp(X))) if rnd.random() < .5 else mp(e, mp(p, mp(q, ax("IV1", A=X, B=Y))))
        nX = ("not", X)
        if k == "V2b": nn = ("not", nX); return mp(pair(nn, mp(p, ax("V2b", A=X))), ax("II1", A=X, B=nn))
        if k == "V1": Y = imp(("not", X), nX); return mp(pair(Y, mp(e, ax("V1", A=X, B=X))), ax("II1", A=X, B=Y))
        if k == "V2": Y = imp(imp(X, nX), nX); return mp(pair(Y, ax("V2", A=X)), ax("II1", A=X, B=Y))
    return f
def run(kinds, allowed, forms, seed):
    rnd = random.Random(seed); used, longest, num = set(), 0, 0
    for f in forms:
        left = [2]; g = prove(f, [], 5, bend(rnd, kinds, left))
        if g is None or left[0] == 2: continue
        if not check(g, allowed): return None
        r = reduce_to_I(g); k = check(r, I)
        if r[0] != f or not k: return None
        num += 1; used |= axioms_used(g); longest = max(longest, k)
    return num, used, longest
forms = [f for k in (1, 2, 3, 4) for f in trees(k, "AB")]
r = run(["and1", "and2", "or1", "or2", "iff"], G14, forms, 1)
K(r and r[0] > 100 and set(G14) <= r[1], "derivations in I-IV with detours, all axioms of I-IV used: %s, of different pure formulas up to 4 arrows; each turned into one from I of the same formula (longest %s lines)" % (r and r[0], r and r[2]))
r = run(["V1", "V2", "V2b", "or1", "iff"], G14V, forms[::2], 2)
K(r and r[0] > 60 and {"V1", "V2", "V2b"} <= r[1], "the same with V1, V2 in both forms: %s derivations (longest %s lines)" % (r and r[0], r and r[2]))

# K08 a chosen detour: B v C is formed and used, & and ~ too
P, Q = imp(A, D), imp(B, D); h = imp(imp(P, imp(Q, D)), C)
bv = ("or", A, B)
d3 = ax("III3", B=A, C=B, A=D)                                    # (A->D)->((B->D)->(AvB->D))
g = lam([P, Q, A], mp(mp(hyp(A), ax("III1", A=A, B=B)), app(d3, [hyp(P), hyp(Q)])))
cc = ("and", A, bv); w = lam([A], app(ax("II3", A=A, B=A, C=bv), [lam([A], hyp(A)), ax("III1", A=A, B=B)]))
g2 = lam([P, Q, A], mp(mp(mp(hyp(A), mp(hyp(A), w)), ax("II2", A=A, B=bv)), app(d3, [hyp(P), hyp(Q)])))
e = app(ax("IV3", A=cc, B=A), [ax("II1", A=A, B=bv), lam([A], mp(hyp(A), mp(hyp(A), w)))])
g3 = lam([P, Q, A], mp(mp(mp(hyp(A), mp(e, ax("IV2", A=cc, B=A))), ax("II2", A=A, B=bv)), app(d3, [hyp(P), hyp(Q)])))
out = [reduce_to_I(x) for x in (g, g2, g3)]
K(all(check(x, G14) and check(y, I) and x[0] == y[0] for x, y in zip((g, g2, g3), out)) and "III3" in axioms_used(g3) and "IV2" in axioms_used(g3),
  "three chosen detours through AvB, A&(AvB), A&(AvB)~A to %s: %s lines from I" % (show(g[0]), [check(y, I) for y in out]))

# K09 V3 is where it stops
W = {**{(a, "w"): "w" for a in "wuf"}, **{("w", a): a for a in "wuf"}, ("u", "u"): "w", ("f", "u"): "w", ("f", "f"): "w", ("u", "f"): "f"}
def val(f, a): return a[f[1]] if f[0] == "var" else W[val(f[1], a), val(f[2], a)]
def refuted(f):
    vs = sorted(variables(f)); return any(val(f, dict(zip(vs, t))) != "w" for t in itertools.product("wuf", repeat=len(vs)))
t3 = Tr(["A", FALSUM]).T(AX["V3"])
K(not any(refuted(AX[k]) for k in I) and all(W["w", y] != "w" for y in "uf") and len(t3) == 1 and refuted(t3[0]) and refuted(parse("((A->B)->A)->A")),
  "the table of r20-r22 keeps I and detachment and refutes the translation of V3, %s, and Peirce's formula" % show(t3[0]))
# K10 Peirce's formula from I-IV with V1, V3 : V3 is the only source of new formulas
nn = lambda x: ("not", ("not", x))
pq = imp(imp(A, B), A); na = ("not", A); nb = ("not", B)
def exf():   # A -> (~A -> B)
    x = mp(mp(hyp(na), ax("I1", A=na, B=nb)), ax("V1", A=nb, B=na))            # ~~A -> ~~B
    return lam([A, na], mp(mp(mp(hyp(A), ax("V2b", A=A)), x), ax("V3", A=B)))
to = lam([na], mp(hyp(na), ax("I1", A=na, B=A)))
ab = lam([na, A], app(exf(), [hyp(A), hyp(na)]))                               # ~A -> (A->B)
y = lam([na], mp(mp(hyp(na), ab), hyp(pq)))                                    # ~A -> A
pe = lam([pq], mp(mp(mp(mp(y, ax("V1", A=na, B=A)), lam([imp(na, nn(A))], mp(hyp(imp(na, nn(A))), ax("V2", A=na)))), ax("V3", A=A)), lam([A], hyp(A))))
K(check(pe, I + ("V1", "V2", "V2b", "V3")) and pe[0] == parse("((A->B)->A)->A"), "Peirce's formula from I, V1, V2, V3 in %s lines" % check(pe, I + ("V1", "V2", "V2b", "V3")))
# K11 with r12.1 as transcribed (A~C in place of A~B) the statement would be false
conserv.AX["IV3C"] = parse("(A -> B) -> ((B -> A) -> (A <-> C))")
aa = lam([A], hyp(A)); z = mp(app((inst(AX["IV3C"], {"B": A}), "ax", "IV3C", {"B": A}), [aa, aa]), ax("IV1", A=A, B=C))
K(check(z, G14 + ("IV3C",)) and z[0] == imp(A, C) and refuted(z[0]), "page 22 r12.1 as transcribed (A~C) would give A->C, a new and false formula: the statement needs A~B")
# K12 the mended step (V1, V2): T(X) = x1..xk, T(Y) = y1..yl with DIFFERENT VARIABLES as members, so each derivation serves, by
# substitution, every X, Y whose lists have these lengths; controls: V1 without its premise T(X->Y), and V3, are refuted for all lengths
def lists(k, l):
    T = Tr([FALSUM]); T.memo[A] = [v("x%d" % i) for i in range(k)]; T.memo[B] = [v("y%d" % i) for i in range(l)]; return T
f0 = v(FALSUM); ok, cnt, ctl = True, 0, 0
for k, l in itertools.product(range(1, 5), repeat=2):
    T = lists(k, l); xs, ys = T.T(A), T.T(B); nx, ny = chain(xs, f0), chain(ys, f0)
    want = {"V1": chain([chain(xs, y) for y in ys] + [ny], nx)}
    if l == 1: want.update(V2=imp(chain(xs, nx), nx), V2b=chain(xs, imp(nx, f0)))
    for name, w in want.items():
        r = T.axiom(name, {}); cnt += 1; ok &= len(r) == 1 and r[0][0] == w and T.T(AX[name]) == [w] and bool(check(r[0], I))
    if k + l < 7: ok &= refuted(imp(ny, nx)); ctl += 1
    if l == 1: ok &= all(refuted(z) for z in T.T(AX["V3"])); ctl += k
K(ok, "V1, V2 in both forms with lists of 1 to 4 variables for T(X), T(Y): %d derivations from I; %d controls refuted (V1 without T(X->Y); V3)" % (cnt, ctl))
# K13 the mended step ("So I-IV with V 1 and V 2 ..."): steps 2-4 for instances of I-IV whose parts contain bars
bars = [parse(x) for x in ("A", "~A", "~(A | ~B)", "~A | B", "~A & (B -> ~B)", "~A <-> B")]
PB = ["A", "B", "C", FALSUM]
def end(f):
    while f[0] == "imp": f = f[2]
    return f[1]
TB = Tr(PB); ends = all(end(z) in PB for name in G14 for t in itertools.product(bars, repeat=3) for z in TB.T(inst(AX[name], dict(zip("ABC", t)))))
c13 = group([k for k in G14 if k != "III3"], PB, bars); c13d = group(("III3",), PB, bars)
# the old gap: with f0 left out of P the clause for v has no member d_f0, and III 3 with Z = ~A is no longer translated into a theorem
nA = ("not", A); bad3 = inst(AX["III3"], {"A": nA, "B": nA, "C": nA})
class Tr0(Tr):
    def __init__(self, P): super().__init__(P); self.memo[nA] = [imp(A, v(FALSUM))]
without = Tr0(["A"]).T(bad3); withf = Tr(["A", FALSUM])
K(ends and c13 and c13d and any(refuted(z) for z in without) and all(check(q, I) for q in withf.axiom("III3", {"A": nA, "B": nA, "C": nA})),
  "I-IV with 6 kinds of parts, 5 of them with bars: every member ends in a variable of P; %s + %s (III3) formulas derived from I; control: without f0 in P the translation of III3 for ~A is refuted" % (c13, c13d))
# K14 whole derivations of pure formulas in which III 3 and II-IV are used with bars
E = imp(A, A); e = lam([A], hyp(A)); nB = ("not", B); nnA = ("not", nA); AB = ("and", A, B)
g1 = lam([A], app(ax("III3", A=E, B=nnA, C=nA), [mp(e, ax("I1", A=E, B=nnA)), mp(e, ax("I1", A=E, B=nA)),
                  mp(mp(hyp(A), ax("V2b", A=A)), ax("III1", A=nnA, B=nA))]))                      # A -> (A -> A) through ~~A v ~A
dm = app(ax("III3", A=("not", AB), B=nA, C=nB), [mp(ax("II1", A=A, B=B), ax("V1", A=AB, B=A)), mp(ax("II2", A=A, B=B), ax("V1", A=AB, B=B))])
def with_dm(p):                                          # p, joined by & with (~A v ~B) -> ~(A & B), then split off again
    X, Y = p[0], dm[0]; q = app(ax("II3", A=E, B=X, C=Y), [mp(p, ax("I1", A=X, B=E)), mp(dm, ax("I1", A=Y, B=E)), e]); return mp(q, ax("II1", A=X, B=Y))
gs = [g1, with_dm(e), with_dm(g1), with_dm(S(A, B, C))]; rs = [reduce_to_I(g) for g in gs]
K(all(check(g, G14V) and check(r, I) and pure(g[0]) and r[0] == g[0] for g, r in zip(gs, rs)) and dm[0] == parse("(~A | ~B) -> ~(A & B)"),
  "4 derivations of pure formulas through ~~A v ~A and (~A v ~B)->~(A&B): %s lines from I" % [check(r, I) for r in rs])
print("%d of %d pass, %.0f s" % (n[0] - bad[0], n[0], time.time() - t0)); sys.exit(bad[0] > 0)
