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
    "search ends for each P false at one k<400; its length k is unbounded over these P. So the step is refused only if 'there is' asks more than an unbounded search")

# K10 where the formal derivation of pages 78-79 is transfinite
say("K10", holds(f"~{EN} -> {ALL}", decidable=True) and holds(f"~{ALL} -> ~~{EN}", decidable=True) and not holds(f"~~{EN} -> {EN}", decidable=True)
    and not holds(f"~{EN} -> {ALL}"),
    "decided A: the derivation p78 r-end/p79 passes up to not-not-(Ea)not-A; only dropping that double negation is refused")
sys.exit(0 if all(OUT) else 1)
