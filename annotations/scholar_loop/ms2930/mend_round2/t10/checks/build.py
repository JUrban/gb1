"""Copies the programs of the proof into checks/ and adds K13, K14 (run once)."""
s = open("proof/checks/run_all.py").read()
new = r'''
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
'''
i = s.rindex('print("%d of %d pass')
s = s[:i].rstrip("\n") + "\n" + new.strip("\n") + "\n" + s[i:]
s = s.replace("K12 is new.", "K12 is from the first mend, K13 and K14 from the second.")
open("checks/run_all.py", "w").write(s)
open("checks/conserv.py", "w").write(open("proof/checks/conserv.py").read())
a = open("proof/answer.md").read()
old = "So **I–IV with V 1 and V 2 still give no new formula in → alone**; the new ones"
assert a.count(old) == 1
a = a.replace(old, """Steps 1–5 for formulas with ¬. A derivation of F from I–IV, V 1, V 2 may also contain instances of I–IV with ¬ in them, so (c), (d) and steps 4 and 5 are needed for such formulas too. Let f₀ occur nowhere in the derivation, and let P be its variables together with f₀.

* Step 2: every member of every list still has the form c₁,…,cₖ ⇒ p with p in P. The induction has one new case, ¬X: the only member of T(¬X) is T(X) ⇒ f₀, and f₀ is in P.
* (c) uses only the clause of step 2 for ∨, whatever the lists T(X) and T(Y) are.
* (d) uses the clauses for → and ∨, and that a member z of T(Z) ends in some p in P, so that d_p is a member of T(X∨Y). This holds by the first point; for z ending in f₀ the member used is d_{f₀}.
* Step 4 for I–IV uses only (a)–(d) and the clauses for & and ∼, so all members of T(axiom instance) are derivable from I for instances with ¬ too. For V 1 and V 2 this was shown above.
* Step 5 is (b). So for every line X of the derivation all of T(X) is derivable from I. The last line F is built with → alone, and T(F) is F by step 2.

(K13: I–IV with parts containing ¬; without f₀ in P the translation of III 3 fails. K14: whole derivations.)

""" + old)
open("answer_v2.md", "w").write(a)
