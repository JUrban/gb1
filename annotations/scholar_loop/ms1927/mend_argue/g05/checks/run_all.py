"""Checks for item g05.  Staged (Kripke) models from the ledger reader's program, plus models built here.
"no countermodel" always means: none with <= 3 stages (point, chain2, chain3, fork) and <= 3 things."""
import os, sys, itertools
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TOP, "units", "n11", "checks"))
from kripke import parse, counter, stip, force, models

ALL, EX = "(all x. P(x))", "(ex x. P(x))"
AN, EN = "(all x. ~P(x))", "(ex x. ~P(x))"
STEP = f"~{ALL} -> {EN}"
OUT = []

def say(k, ok, text):
    OUT.append(ok); print(f"{k} {'PASS' if ok else 'FAIL'} {text}")

def holds(s, **kw): return counter(s, **kw) is None

# K01 the step refused; its converse and the second law kept
say("K01", not holds(STEP, decidable=True) and holds(f"{EN} -> ~{ALL}") and holds(f"~{EX} -> {AN}") and holds(f"{AN} -> ~{EX}"),
    f"not-all -> one-not refused (P decided), model {counter(STEP, decidable=True)}; the other three implications of p63 r16-r18 have no countermodel")

# K02 with a domain that does not grow the step is never refused for decided P
say("K02", holds(STEP, decidable=True, constant=True) and holds(f"{ALL} | {EN}", decidable=True, constant=True)
    and not holds(f"{ALL} | {EN}", constant=True),
    "fixed domain and decided P: step and alternative have no countermodel; undecided P: alternative refused. The growing domain carries the refusal")

# K03 the page's weaker denial: 'the theorem cannot be set up' = (x)P not forced at the stage
A, NA, E, NNE = map(parse, (ALL, "~" + ALL, EN, "~~" + EN))
found = None
for name, up, D, I in models(decidable=True):
    if not force(A, 0, up, D, I, {}) and not any(force(f, 0, up, D, I, {}) for f in (NA, E, NNE)):
        found = (name, [sorted(d) for d in D], sorted(I["P"])); break
say("K03", found is not None, f"'not established' gives neither a refutation nor a counterexample, nor 'a counterexample is not excluded for good': {found}")

# K04 stipulated opposites
say("K04", holds(f"~({ALL} & {EN})") and holds(f"~({EX} & {AN})") and not holds(f"{EN} | {ALL}", decidable=True)
    and not holds(f"{AN} | {EX}", decidable=True) and holds(f"~~({EN} | {ALL})", decidable=True) and holds(f"~~({AN} | {EX})"),
    "each pair excludes itself; neither alternative holds (P decided); neither alternative refutable")

# K05 after the stipulations: the step is an identity, and double negation is trivial for decided P
s = stip(parse(STEP))
say("K05", s[1] == s[2] and all(counter(stip(parse(f"~~{F} -> {F}")), decidable=True) is None for F in (ALL, EX))
    and not holds(f"~~{EX} -> {EX}", decidable=True),
    "stipulated: step becomes F -> F, double negation no countermodel; plain denial: double negation of 'there is' refused")

# K06 basic forms (the first two from the struck list p62 r16-r20) have no countermodel
forms = [f"{ALL} -> ~{EN}", f"{EX} -> ~~{EX}", "(all x. (P(x) -> Q)) -> ((ex x. P(x)) -> Q)",
         "((all x. (Q -> P(x))) -> (Q -> all x. P(x)))", "(Q -> P1) -> ((P1 -> R) -> (Q -> R))",
         "(Q -> P1) -> (~P1 -> ~Q)", "Q -> ~~Q", "Q -> (~Q -> R)"]
import kripke
def count_prop(s):
    """propositional letters get every persistent set of stages"""
    f = parse(s)
    letters = [l for l in ("Q", "P1", "R") if l in s]
    for name, up, D, I in models(nmax=2):
        n = len(up)
        ups = [frozenset(w for w in range(n) if b >> w & 1) for b in range(2 ** n)]
        ups = [u for u in ups if all(v in u for w in u for v in up[w])]
        if "P(" not in s and I["P"]: continue
        for ch in itertools.product(ups, repeat=len(letters)):
            J = dict(I); J.update(zip(letters, ch))
            if not force(f, 0, up, D, J, {}): return name, D, J
    return None
bad = [s for s in forms if count_prop(s) is not None]
say("K06", not bad and count_prop("Q | ~Q") is not None and count_prop("~~Q -> Q") is not None,
    f"{len(forms)} basic forms of inference: no countermodel (2 things); excluded middle and double negation refused by the same search")

# K07 'numerals presented so far': stage n has 1..n.  Induction holds, the step fails - but so does 'every number has a successor'
def chain(N, P):
    up = [list(range(i, N)) for i in range(N)]; D = [frozenset(range(1, i + 2)) for i in range(N)]
    I = {"P": {(w, d) for w in range(N) for d in D[w] if P(d)}, "S": {(w, d, d + 1) for w in range(N) for d in D[w] if d + 1 in D[w]},
         "O": {(w, 1) for w in range(N)}}
    return up, D, I
IND = parse("(all o. (O(o) -> P(o))) & (all x. all y. (S(x,y) & P(x) -> P(y))) -> all x. P(x)")
SUC = parse("all x. ex y. S(x,y)")
N = 5
ind = all(force(IND, w, *chain(N, lambda d, b=b: b >> d & 1), {}) for b in range(0, 2 ** (N + 1), 2) for w in range(N))
u, D, I = chain(N, lambda d: d != 4)
say("K07", ind and force(NA, 0, u, D, I, {}) and not force(E, 0, u, D, I, {}) and not force(SUC, 0, u, D, I, {}),
    "stages 1..n (n<=5), all 32 decided P: induction holds; for P = 'not 4' stage 1 denies (x)P without a counterexample; but successor existence fails there, so this model is too strict")

# K08 the alternative is not decided by finitely many findings
def fooled(asked):          # a method that says 'all' for the property true everywhere after asking these numbers
    k = max(asked, default=0) + 1
    P, Q = (lambda n: True), (lambda n: n != k)
    return all(P(n) == Q(n) for n in asked) and not Q(k)
say("K08", all(fooled(range(1, n + 1)) for n in range(400)) and all(fooled(c) for r in range(5) for c in itertools.combinations(range(1, 9), r)),
    "any finite set of findings (1..n, n<400; all sets of <=4 numbers below 9) fits both 'all' and 'all but one later number'")

# K09 with the denial given, a search does find a counterexample, but no bound for it is given with the denial
def search(P):
    n = 1
    while P(n): n += 1
    return n
say("K09", all(search(lambda n, k=k: n != k) == k for k in range(1, 400)),
    "search ends for each P false at one k<400; its length k is unbounded over these P. (exceptions are given here, so that the search ends is not tested)")

# K10 where the formal derivation of pages 78-79 is transfinite
say("K10", holds(f"~{EN} -> {ALL}", decidable=True) and holds(f"~{ALL} -> ~~{EN}", decidable=True) and not holds(f"~~{EN} -> {EN}", decidable=True)
    and not holds(f"~{EN} -> {ALL}"),
    "decided A: the derivation p78 r-end/p79 passes up to not-not-(Ea)not-A; only dropping that double negation is refused")

# ---- added after the referee: S8, S9, S18 ----
UP2 = [[0, 1], [1]]
D2 = [frozenset({0}), frozenset({0, 1})]
FIRST = {"P": {(0, 0), (1, 0)}}      # S14: first a thing with P, later another without
MIRROR = {"P": {(1, 1)}}             # first a thing without P, later another with P
def at(s, w, I): return force(parse(s), w, UP2, D2, I, {})
SETTLED = "all x. (P(x) | ~P(x))"

say("K11", not at(EN, 0, FIRST) and not at(ALL, 0, FIRST) and not at(f"{EN} | {ALL}", 0, FIRST) and at(SETTLED, 0, FIRST)
    and not at(AN, 0, MIRROR) and not at(EX, 0, MIRROR) and not at(f"{AN} | {EX}", 0, MIRROR) and at(SETTLED, 0, MIRROR),
    "S8: in the model of S14 neither (Ex)not-P nor (x)P, in its mirror image neither (x)not-P nor (Ex)P, at the first stage; P settled in both")

say("K12", at(f"~~{EX}", 0, MIRROR) and not at(EX, 0, MIRROR) and not at(f"~{EX}", 0, MIRROR)
    and holds(f"~~{ALL} -> {ALL}", decidable=True),
    "S9, plain denial: in the mirror model not-not-(Ex)P holds and (Ex)P does not; for (x)P and settled P the same search finds no countermodel, so the failure is at 'there is'")

tw = {F: stip(parse(f"~~{F}")) for F in (ALL, EX)}
say("K13", tw[ALL] == parse("all x. ~~P(x)") and tw[EX] == parse("ex x. ~~P(x)")
    and all(counter(("iff", tw[F], parse(F)), decidable=True) is None for F in (ALL, EX))
    and counter(("imp", tw[EX], parse(EX))) is not None,
    "S9, stipulated opposites: twice gives (x)not-not-P and (Ex)not-not-P, equivalent to the statement for settled P; refused if P is not settled, so the condition is needed")

same, split = True, False
for ups, top, imp in kripke.heyting(4):
    neg = lambda a: imp(a, frozenset())
    lem, dn = all(a | neg(a) == top for a in ups), all(neg(neg(a)) <= a for a in ups)
    same &= lem == dn; split |= not lem
say("K14", same and split and at(f"~~({AN} | {EX})", 0, MIRROR) and holds(f"{AN} -> ~{EX}") and holds(f"~{EX} -> {AN}"),
    "struck p65 r19-r20: as general laws of plain denial excluded middle and double negation hold in the same orders of truth values (up to 4 points) and fail in some; (x)not-P is the plain denial of (Ex)P")

# K15: D = the denial, E = the search ends, T = 'there is'
rows = list(itertools.product((False, True), repeat=3))
both = all((not d) or t for d, e, t in rows if ((not d) or e) and ((not e) or t))
one = [any(d and not t for d, e, t in rows if c(d, e, t)) for c in (lambda d, e, t: (not d) or e, lambda d, e, t: (not e) or t)]
ends_now = any((0, x) not in FIRST["P"] for x in D2[0])
say("K15", both and all(one) and at(f"~{ALL}", 0, FIRST) and at(SETTLED, 0, FIRST) and not ends_now,
    "S18: (i) and (ii) together give the step, neither alone does; in the model of S14 (x)P is denied, P settled, and the search through the things present ends at no exception: (i) refused with no word of a bound")
sys.exit(0 if all(OUT) else 1)
