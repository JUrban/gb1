from common import *
V = [False, True]; PTS = list(itertools.product(V, repeat=3)); FUN = list(itertools.product(V, repeat=8))
GREEK = "alpha beta gamma delta epsilon zeta eta theta".split()

def clauses():
    "typed clauses of r02, r03: coefficient, signs of A, B, C (True = barred)"
    t = maths(15, 2) + maths(15, 3)
    return [(m[0], tuple("overline" in x for x in m[1:])) for m in
            re.findall(r"\(\\(\w+) \\vee (A|\\overline\{A\}) \\vee (B|\\overline\{B\}) \\vee (C|\\overline\{C\})\)", t)]
def cl(bar, v): return any(x != b for x, b in zip(v, bar))   # A v B v C with bars

def L25():
    # all eight clauses, coefficients = values of phi: every phi, and no other coefficients do
    good = True
    for f in FUN:
        phi = dict(zip(PTS, f))
        good &= all(all(phi[b] or cl(b, v) for b in PTS) == phi[v] for v in PTS)
    one = all(sum(not cl(b, v) for b in PTS) == 1 for v in PTS)
    return ok(good and one, "256 functions of 3 arguments: the 8-clause form gives phi; one clause decides at each place, so the coefficients are unique")
def L26():
    c = dict(clauses()); f, w = False, True
    got = {}
    for r in (4, 5, 6):
        m = re.search(r"\\varphi\(([fw]), ?([fw]), ?([fw])\) = \\(\w+)", row(15, r).replace("$", ""))
        got[m[4]] = tuple(x == "w" for x in m.groups()[:3])
    return ok(got == c and len(c) == 3, "alpha, beta, zeta: the clause false at the stated arguments is the typed one, 3 of 3")
def L27():
    last = clauses()[-1][0]; return ok(GREEK.index(last) + 1 == 8, f"last of 8 coefficients is {last}, letter no. {GREEK.index(last) + 1}; the 8th is {GREEK[7]}")
def L28():
    good = bad = True
    for f in FUN:
        phi = dict(zip(PTS, f))
        good &= all(all(cl(b, v) for b in PTS if not phi[b]) == phi[v] for v in PTS)
        bad &= all(all(cl(b, v) for b in PTS if phi[b]) == phi[v] for v in PTS)
    return ok(good, f"keeping the clauses with coefficient f gives phi, all 256; with w instead: {bad}")
def L29():
    first = his = True; uniq = True
    for f in FUN:
        phi = dict(zip(PTS, f))
        for b, c in itertools.product(V, V):
            p1, p2 = phi[False, b, c], phi[True, b, c]
            for a in V:
                first &= (p1 or (a and p2) or (not a)) == phi[a, b, c]
                his &= ((p1 or a) and (p2 or not a)) == phi[a, b, c]
            sol = [(x, y) for x in V for y in V if all(((x or a) and (y or not a)) == phi[a, b, c] for a in V)]
            uniq &= sol == [(p1, p2)]
    return ok(his and uniq, f"& before v: {first} (first formalisation); v before &: {his}, and psi1, psi2 are forced to be the values in r09, r10: {uniq}")
def L30():
    a = all(((x or False) and (y or True)) == x for x in V for y in V); b = all(((x or True) and (y or False)) == y for x in V for y in V)
    return ok(a and b, "A=f leaves psi1, A=w leaves psi2")
def L31():
    good = True
    for f in FUN:
        phi = dict(zip(PTS, f))
        good &= all(any(b == v for b in PTS if phi[b]) == phi[v] for v in PTS)
        good &= all(((phi[(True,) + v[1:]] and v[0]) or (phi[(False,) + v[1:]] and not v[0])) == phi[v] for v in PTS)
    return ok(good, "dual form (disjunction of the full conjunctions with coefficient w) gives phi, all 256; same for one variable")
fr = lambda t: re.sub(r"\\mathfrak\{(\w)\}", r"\1", t)
def frac(r):
    t = fr(maths(15, r)); t = t[len(r"\frac{"):-1]; d = 0
    for i, c in enumerate(t):
        d += (c == "{") - (c == "}")
        if d < 0: return parse(P(t[:i])), parse(P(t[i + 2:]))
def L32():
    f = parse(P(maths(15, 15))); return ok(taut(f) and f == parse(P(maths(14, 14))), "tautology, sign for sign p.14 r14")
def L33():
    f, g = parse(P(maths(15, 15))), parse(P(fr(maths(15, 16))))
    return ok(subst(f, {"A": "S", "B": "T"}) == g, "r15 with S for A, T for B is r16")
def L34():
    a, b = frac(17); return ok(mp(a, parse(P(fr(maths(15, 16)))), b), "detachment: upper line and r16 give the lower line")
def L35():
    (_, m), (a, b) = frac(17), frac(18); return ok(mp(a, m, b), "detachment: ~T and the lower line of r17 give ~S")

def L52():
    args = [re.search(r"\\varphi\((.*?)\)", row(15, r).replace("$", ""))[1].replace(" ", "").split(",") for r in (4, 5, 6, 8, 9, 10)]
    return ok(all(len(a) == 3 for a in args) and args[3] == ["A", "B", "C"], "phi has three arguments in r04-r06, r08-r10, and they are A, B, C in r08")
