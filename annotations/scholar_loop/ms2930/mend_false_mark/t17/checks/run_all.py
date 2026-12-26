import sys, os, random, itertools
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
from kernel import *
import logic
bad = 0
def K(n, ok, txt):
    global bad; bad += not ok
    print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {txt}")
def refused(f, why):
    try: f(); return False
    except Refused as e: return str(e) == why
AT = lambda P, *t: ("at", P, t)
imp = lambda f, g: ("imp", f, g)

# --- K01, K02: the letter table. All steps act letter by letter, so equality for every letter is equality for every formula
def trace(part, l, u, v, a_occurs, x_occurs):
    c = "c!" if u != "a" and a_occurs else None
    t = [l]
    def m(d): t.append(d.get(t[-1], t[-1]))
    if c: m({"a": c})
    if u != "a": m({u: "a"})
    if v != "x" and x_occurs: m({"x": v} if part == "B" else {})
    before = t[-1]
    m({"a": "x"} if part == "B" else {})
    if c: m({c: "a"})
    if v != "x":
        for d in ([{"x": "z!"}, {v: "x"}, {"z!": v}] if x_occurs else [{"x": v}]): m(d if part == "B" else {})
    return before, t[-1]
fin = cond = True; n = 0
# The step x -> z! may touch only the outer x: true exactly if x is not in the B-part before the schema (cond).
for u, v, ao, xo in itertools.product("ab", "xy", (0, 1), (0, 1)):
    if v == "x" and xo: continue                 # excluded by "v not in B"
    if u == "a" and ao: continue                 # excluded by "u only at the argument place"
    LA = {"a", "b", "d", "x", "y", "z"} - {u} - (set() if ao else {"a"})
    LB = {"a", "b", "d", "x", "y", "z"} - {v} - (set() if ao or u == "a" else {"a"}) - (set() if xo else {"x"})
    for l in LA:
        b, e = trace("A", l, u, v, ao, xo); n += 1
        fin &= e == l; cond &= b != "a"
    for l in LB:
        b, e = trace("B", l, u, v, ao, xo); n += 1
        fin &= e == (v if l == u else l); cond &= (b == "a") == (l == u) and b != "x"
K(1, fin, f"letter table, {n} entries, all cases of u and v: the end is A -> (v)B(v), every other letter back in place")
K(2, cond, "same table at the schema: a not in A*, in B* only at the argument place, x not in B**")

# --- K03, K04: every formula of a bounded kind
def forms(q, k, inside, free, bnd, P1=True):
    """all formulas with exactly q quantifiers and k connectives (or, not)"""
    if q == 0 and k == 0:
        L = free + inside
        for s in L: yield AT("P", s)
        for s in L:
            for t in L: yield AT("R", s, t)
    if q:
        for v in bnd:
            if v not in inside:
                for o in (QUANT if len(inside) < 1 else ("ex",)):
                    for f in forms(q - 1, k, inside + (v,), free, bnd): yield (o, v, f)
    if k:
        for f in forms(q, k - 1, inside, free, bnd): yield ("not", f)
        for i in range(q + 1):
            for j in range(k):
                R = list(forms(q - i, k - 1 - j, inside, free, bnd))
                for f in forms(i, j, inside, free, bnd):
                    for g in R: yield ("or", f, g)
As = [AT("S"), AT("P", "a"), AT("P", "c"), ("all", "x", AT("R", "x", "a")), ("ex", "y", AT("R", "a", "y")),
      ("all", "x", ("ex", "y", AT("R", "x", "y")))]
def good(A, B, u="b", v="y"):
    r = []
    for dual in (False, True):
        d = derive(A, B, u, v, dual); r.append(d[-1][1] == goal(A, B, u, v, dual)); global steps; steps += len(d) - 1
    return all(r)
steps = 0; cnt = 0; ok = True
for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)):
    for B in forms(q, k, (), ("a", "b"), ("x", "z")):
        if "b" not in letters(B): continue
        for A in As: ok &= good(A, B); cnt += 1
K(3, ok, f"every B(b) with letters a,b,x,z and (quantifiers, connectives) up to (2,0),(1,1), six A: {cnt} pairs, both schemata, {steps} steps accepted")
def gen(r, d, free, bnd, inside=()):
    x = r.random()
    if d == 0 or x < .12:
        L = free + inside + inside; return AT("R", r.choice(L), r.choice(L)) if r.random() < .7 else AT("P", r.choice(L))
    if x < .55:
        o = [v for v in bnd if v not in inside]
        if o:
            v = r.choice(o); return (r.choice(QUANT), v, gen(r, d - 1, free, bnd, inside + (v,)))
    if x < .62: return ("not", gen(r, d - 1, free, bnd, inside))
    return (r.choice(BIN), gen(r, d - 1, free, bnd, inside), gen(r, d - 1, free, bnd, inside))
r = random.Random(66); steps = 0; ok = True; cnt = hx = ha = 0
for u, v in itertools.product("ab", "xy"):
    fa = tuple(t for t in "abd" if t != u); bb = tuple(t for t in "xyz" if t != v)
    for _ in range(1500):
        A = gen(r, 4, fa, ("x", "y", "z")); B = gen(r, 5, ("a", "b", "d"), bb)
        assert wf(A) and wf(B)
        cnt += 1; hx += "x" in letters(B); ha += "a" in letters(A) | letters(B); ok &= good(A, B, u, v)
K(4, ok, f"{cnt} random pairs of depth 4-5, all four cases of (u,v), {hx} with x in B, {ha} with a: {steps} steps accepted")

# --- K05: Lemma 2, renaming everywhere, every order of the quantifiers
ok = True; cnt = 0
for _ in range(1500):
    F = gen(r, 4, ("a", "b"), ("x", "z")); T = put(F, {"x": "y"}); ps = places(F, "x")
    for o in (itertools.permutations(ps) if len(ps) < 4 else [ps]):
        G = F
        for p in o: G = step(G, ("ren", p, "x", "y"))
        ok &= G == T; cnt += 1
K(5, ok, f"Lemma 2: y not in F, then x -> y quantifier by quantifier is legal in every order tried ({cnt}) and gives F[y for x]")

# --- K06-K11: what is needed
v2 = lambda s: logic.valid_upto(s, 2) is None
K(6, v2("P(b) -> P(b)") and not v2("P(b) -> (all y. P(y))"), "b also in A: P(b)->P(b) valid, P(b)->(y)P(y) has a countermodel")
K(7, v2("S | ~S -> (R(b,b) -> R(b,b))") and not v2("S | ~S -> (all y. (R(b,b) -> R(y,b)))"), "b also elsewhere in B(b): the result has a countermodel")
B = ("ex", "y", AT("R", "y", "b"))
K(8, not wf(goal(AT("S"), B)), "y in B(b): (y)B(y) would bind y twice, no formula")
def noc():
    F = imp(AT("R", "a"), ("or", AT("R", "a"), AT("R", "b"))); step(step(F, ("put", "b", "a")), ("all",))
K(9, refused(noc, "a in the antecedent") and v2("P(a) -> P(a) | P(b)") and not v2("P(a) -> (all x. P(x) | P(x))"),
  "without c for a the schema is refused, and forcing it gives a formula with a countermodel")
Bx = ("ex", "x", AT("R", "x", "a"))
K(10, refused(lambda: step(imp(AT("S"), Bx), ("all",)), "x in B(a)"), "cancelled row 22: with x bound in B*(a) the schema is refused before the exchange")
F = ("all", "x", ("ex", "y", AT("R", "y", "x")))
K(11, refused(lambda: step(F, ("ren", (), "x", "y")), "collision") and refused(lambda: step(F, ("ren", (2,), "y", "x")), "collision"),
  "page 62: with only the letters x, y no first renaming is legal, so the exchange needs a third letter (62 r10)")

# --- K12: renaming cannot be spared. Reading N: every (y)F false, all else as usual.
def drop(F):
    k = F[0]
    if k == "at": return F
    if k == "not": return ("not", drop(F[1]))
    if k in BIN: return (k, drop(F[1]), drop(F[2]))
    return ("and", AT("S"), ("not", AT("S"))) if F[:2] == ("all", "y") else (k, F[1], drop(F[2]))
def text(F):
    k = F[0]
    if k == "at": return F[1] + (f"({','.join(F[2])})" if F[2] else "")
    if k == "not": return f"~({text(F[1])})"
    if k in BIN: return f"(({text(F[1])}) {dict(imp='->', **{'and': '&', 'or': '|'})[k]} ({text(F[2])}))"
    return f"({k} {F[1]}. ({text(F[2])}))"
T = ("or", AT("P", "d"), ("not", AT("P", "d"))); Tb = ("or", AT("P", "b"), ("not", AT("P", "b")))
g = goal(T, Tb); com = True
for _ in range(1500):                            # N commutes with the rules other than renaming
    A, B = gen(r, 3, ("b", "d"), ("x", "y", "z")), gen(r, 3, ("a", "b", "d"), ("y", "z"))
    L = imp(A, B); com &= drop(step(L, ("all",))) == step(drop(L), ("all",)) and drop(step(L, ("put", "b", "d"))) == step(drop(L), ("put", "b", "d"))
    L = imp(B, A); com &= drop(step(L, ("ex",))) == step(drop(L), ("ex",))
K(12, com and v2(text(drop(imp(T, Tb)))) and not v2(text(drop(g))) and v2(text(g)),
  "renaming is indispensable: with every (y)F read as false the rules of 63 stay in force, the theorem fails")

# --- K13: the referee's mark on step 4. x bound in A* and (x) before B**(x) stand side by side, not one inside the other
def depths(F, over=()):
    """for every bound letter in an atom: how many quantifiers with it enclose the place; for a quantifier: 1 + those above it"""
    k = F[0]
    if k == "at": return [over.count(t) for t in F[2] if t in BOUND]
    if k == "not": return depths(F[1], over)
    if k in BIN: return depths(F[1], over) + depths(F[2], over)
    return [1 + over.count(F[1])] + depths(F[2], over + (F[1],))
r = random.Random(13); ok = True; cnt = 0
while cnt < 2000:
    A = gen(r, 4, ("a", "c", "d"), ("x", "y", "z")); B = gen(r, 4, ("a", "b", "d"), ("x", "z"))
    if "x" not in letters(A): continue
    for dual in (False, True):
        d = derive(A, B, dual=dual); i = next(i for i, (rule, _) in enumerate(d) if rule[0] in ("all", "ex"))
        s = 2 if dual else 1; L = d[i][1]
        ok &= "x" in letters(L[s]) and L[s] == d[i - 1][1][s] and L[3 - s][1] == "x" and set(depths(L)) == {1}
    cnt += 1
A, Bb = ("all", "x", AT("P", "x")), AT("P", "b")
line4 = derive(A, Bb)[2][1]                      # (x)P(x) -> (x)P(x), from the initial formula (x)P(x) -> P(b)
ok &= line4 == imp(A, A) and v2(text(imp(A, Bb))) and v2(text(line4))
page = imp(("all", "x", ("all", "y", AT("A", "x", "y"))), ("all", "y", ("all", "x", AT("A", "x", "y"))))
twice = ("all", "x", ("or", AT("P", "x"), ("all", "x", AT("P", "x"))))
ok &= wf(page) and set(depths(page)) == {1} and not wf(twice) and max(depths(twice)) == 2
K(13, ok, f"step 4 with x bound in A*: in {cnt} random pairs, both schemata, every bound letter of the line lies under exactly one quantifier with it, "
  "A* unchanged; so too in 62 r12; (x)(P(x) v (x)P(x)) is told apart")
sys.exit(bad > 0)
