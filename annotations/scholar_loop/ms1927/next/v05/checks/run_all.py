"""Item page 065 r15. 'refused' = a Kripke countermodel (sound); 'none' = none among the small models (samples; the proofs are in answer.md)."""
import os, sys
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TOP, "units/n11/checks"))
from kripke import parse, counter, stip, heyting, models, force
A, E = "(all x. P(x))", "(ex x. P(x))"
P = parse
dn = lambda q: P(f"~~{q} -> {q}")
em = lambda q: P(f"~{q} | {q}")
bad = 0
def k(n, ok, txt):
    global bad; bad += not ok
    print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {txt}")
ref = lambda f, **kw: counter(f, **kw) is not None
D = dict(decidable=True)

k(1, all(ref(stip(em(q)), **D) for q in (A, E)), "stipulated opposites, P decided: both excluded middles refused")
k(2, all(not ref(stip(dn(q)), **D) for q in (A, E)), "stipulated opposites, P decided: no countermodel to either double negation (proof in answer.md)")
# the stipulated double negations have the shape Q x. ~~P(x), so K02 needs only ~~P(d) -> P(d), a consequence of P(d) | ~P(d)
k(3, stip(P("~~" + A)) == P("all x. ~~P(x)") and stip(P("~~" + E)) == P("ex x. ~~P(x)"), "stipulations unfold ~~all to all ~~, ~~ex to ex ~~")
n = ok = 0
for ups, top, imp in heyting(4):
    neg = lambda a: imp(a, frozenset())
    for a in ups:
        n += 1; ok += (a | neg(a) != top) or neg(neg(a)) <= a
k(4, n == ok, f"decided p gives ~~p -> p in all {n} cases tried")
k(5, all(not ref(P(f"~({x} & {y})"), **D) for x, y in ((A, "(ex x. ~P(x))"), (E, "(all x. ~P(x))"))), "stipulated opposites: law of contradiction, no countermodel")
k(6, ref(P(f"~{A} -> (ex x. ~P(x))"), **D), "refutable does not give the stipulated opposite of the general sentence: refused, P decided")
c = l = 0; same = True
for ups, top, imp in heyting(4):
    neg = lambda a: imp(a, frozenset()); c += 1
    x = all(a | neg(a) == top for a in ups); y = all(neg(neg(a)) <= a for a in ups); same &= x == y; l += not x
k(7, same and l > 0, f"ordinary negation, general laws: stand or fall together in {c} algebras, both fail in {l}")
k(8, not ref(dn(A), **D) and ref(dn(A)), "ordinary negation, struck r11: holds for decided P (samples; proof in answer.md), refused for arbitrary P")
k(9, ref(dn(E), **D), "ordinary negation, struck r14: refused, P decided")
k(10, ref(P(f"~(all x. ~P(x)) -> {E}"), **D) and not ref(P(f"~(ex x. ~P(x)) -> {A}"), **D), "only the inner negation stipulated: the existential case refused, the general case has no countermodel")
sys.exit(bad > 0)
