"""Checks behind answer.md.  The calculus below is chosen by the reader; the pages give none."""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.dont_write_bytecode = True
from logic import subst, taut, mp, _f

SCHEMES = ["A -> (B -> A)",
           "(A -> (B -> C)) -> ((A -> B) -> (A -> C))",
           "(~B -> ~A) -> (A -> B)",
           "A -> (~A -> B)"]


def same(s, t):
    return _f(s) == _f(t)


def check_figure(fig, extra=()):
    """A figure is a list of (formula, justification).  Finite test: one pass over the rows."""
    for i, (f, j) in enumerate(fig):
        if j[0] == "ax":
            if not same(f, subst(SCHEMES[j[1]], j[2])):
                return False
        elif j[0] == "extra":
            if f not in extra:
                return False
        elif j[0] == "mp":
            a, b = j[1], j[2]
            if not (0 <= a < i and 0 <= b < i):
                return False
            if not mp(fig[a][0], fig[b][0], f):
                return False
        else:
            return False
    return bool(fig)


def report(n, ok, text):
    print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {text}")


# K01: whether a given figure is a proof is decided by one pass over its rows
S = {"A": "p", "B": "(p -> p)", "C": "p"}
fig = [(subst(SCHEMES[1], S), ("ax", 1, S)),
       (subst(SCHEMES[0], {"A": "p", "B": "(p -> p)"}), ("ax", 0, {"A": "p", "B": "(p -> p)"})),
       ("(p -> (p -> p)) -> (p -> p)", ("mp", 1, 0)),
       ("p -> (p -> p)", ("ax", 0, {"A": "p", "B": "p"})),
       ("p -> p", ("mp", 3, 2))]
try:
    ok = check_figure(fig) and not check_figure(fig[:3] + fig[4:])
except Exception as e:
    ok = False
    print(e)
report(1, ok, "proof test accepts a five-row figure and rejects it with one row removed")

# K02: the two forms of consistency give each other (given a proof of N, i.e. 0 = 0)
F, N = "p", "n"
S3 = {"A": F, "B": "~" + N}
pair = [(F, ("extra",)), ("~" + F, ("extra",)),
        (subst(SCHEMES[3], S3), ("ax", 3, S3)),
        (f"~{F} -> ~{N}", ("mp", 0, 2)),
        ("~" + N, ("mp", 1, 3))]
ok = (check_figure(pair, extra=(F, "~" + F)) and taut("A -> (~A -> B)")
      and _f("~" + N) == ("not", _f(N)))
report(2, ok, "from figures for F and ~F a figure for ~N follows by scheme and detachment; N with ~N is such a pair")

# K03: conditions 1 and 2 alone do not give a consistency proof
ax = ("p", "~p")
ok = (check_figure([("p", ("extra",))], extra=ax) and check_figure([("~p", ("extra",))], extra=ax))
report(3, ok, "finite axioms p, ~p and finite rules: two one-row figures end in contradictory formulas")

# K04: for the chosen propositional calculus (not the lecture's) the task can be carried out
ok = all(taut(s) for s in SCHEMES)
for a, b in itertools.product([False, True], repeat=2):
    if a and ((not a) or b) and not b:
        ok = False
ok = ok and all(not (v and (not v)) for v in (False, True))
report(4, ok, "schemes take only the value true, detachment keeps it, F and ~F are never both true")
