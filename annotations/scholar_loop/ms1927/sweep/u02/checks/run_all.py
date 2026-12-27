"""R017.  All relations on domains of 1..3 elements are run.  That is enough for the universal
statements: a countermodel to a statement in a, b, c from universal premises stays a countermodel
when cut down to the elements a, b, c (argument in answer.md)."""
import itertools

def models(nmax=3):
    for n in range(1, nmax + 1):
        D = range(n)
        pairs = [(x, y) for x in D for y in D]
        for bits in itertools.product((False, True), repeat=len(pairs)):
            yield D, dict(zip(pairs, bits))

def all2(D, p): return all(p(x, y) for x in D for y in D)
def all3(D, p): return all(p(x, y, z) for x in D for y in D for z in D)

def irr(D, R): return all(not R[x, x] for x in D)
def trans(D, R): return all3(D, lambda x, y, z: not (R[x, y] and R[y, z]) or R[x, z])
def comp(D, R): return all2(D, lambda x, y: x == y or R[x, y] or R[y, x])
def asym(D, R): return all2(D, lambda x, y: not (R[x, y] and R[y, x]))
def exactly_one(D, R): return all2(D, lambda x, y: [R[x, y], x == y, R[y, x]].count(True) == 1)

def valid(premises, concl):
    """True if every model of the premises satisfies concl; also requires that a model exists."""
    found = False
    for D, R in models():
        if all(p(D, R) for p in premises):
            found = True
            if not concl(D, R):
                return False
    return found

def strict(D, L):
    return {(x, y): L[x, y] and x != y for x in D for y in D}

refl = lambda D, L: all(L[x, x] for x in D)
anti = lambda D, L: all2(D, lambda x, y: not (L[x, y] and L[y, x]) or x == y)
total = lambda D, L: all2(D, lambda x, y: L[x, y] or L[y, x])
LEQ = [refl, anti, trans, total]

def first_forms_agree():
    """For an ordered set: 'no x of S is below m'  <=>  'm is below every other x of S'.
    Checked for one pair (m, x); both sides are conjunctions over x of S, so this gives every S."""
    return valid([irr, trans, comp], lambda D, R: all2(D, lambda m, x: (not R[x, m]) == (x == m or R[m, x])))

def empty_has_no_first():
    S = []
    return not any(True for m in S)

checks = [
    ("K01 1),2) from asymmetry+transitivity+comparability",
     lambda: valid([asym, trans, comp], irr) and valid([asym, trans, comp], trans)),
    ("K02 1) from 'exactly one of a<b, a=b, b<a'", lambda: valid([exactly_one], irr)),
    ("K03 1),2) for the strict part of a reflexive total order",
     lambda: valid(LEQ, lambda D, L: irr(D, strict(D, L))) and valid(LEQ, lambda D, L: trans(D, strict(D, L)))),
    ("K04 control: without antisymmetry 2) fails for the strict part",
     lambda: not valid([refl, trans, total], lambda D, L: trans(D, strict(D, L)))),
    ("K05 'first element' in both wordings agree in an ordered set", first_forms_agree),
    ("K06 the empty set has no first element (4 needs a non-empty set)", empty_has_no_first),
]

for name, f in checks:
    ident, text = name.split(" ", 1)
    print(ident, "PASS" if f() else "FAIL", text)
