"""Referee's own checks for R017 (none of the first reader's code is used).
A relation on 0..n-1 is a list of rows; row a is the bit mask of all b with a<b."""
import itertools, math

def rels(n):
    return itertools.product(range(1 << n), repeat=n)

def has(R, a, b): return R[a] >> b & 1
def irr(R): return not any(has(R, a, a) for a in range(len(R)))
def trans(R):
    n = len(R)
    return all(R[b] & ~R[a] == 0 for a in range(n) for b in range(n) if has(R, a, b))
def comp(R):
    n = len(R)
    return all(has(R, a, b) or has(R, b, a) for a in range(n) for b in range(a))
def asym(R):
    n = len(R)
    return not any(has(R, a, b) and has(R, b, a) for a in range(n) for b in range(n))
def tricho(R):
    n = len(R)
    return all(has(R, a, b) + (a == b) + has(R, b, a) == 1 for a in range(n) for b in range(n))
def refl(R): return all(has(R, a, a) for a in range(len(R)))
def anti(R):
    n = len(R)
    return not any(has(R, a, b) and has(R, b, a) for a in range(n) for b in range(a))
def strict(R): return tuple(r & ~(1 << a) for a, r in enumerate(R))

N = 4
ALL = {n: list(rels(n)) for n in range(1, N + 1)}
F1 = {n: {R for R in ALL[n] if irr(R) and trans(R) and comp(R)} for n in ALL}
POSET = {n: [R for R in ALL[n] if irr(R) and trans(R)] for n in ALL}

def subsets(n): return range(1, 1 << n)
def elems(S, n): return [x for x in range(n) if S >> x & 1]
def least(R, S):          # the m in S that is below every other element of S
    return [m for m in elems(S, len(R)) if S & ~(R[m] | 1 << m) == 0]
def minimal(R, S):        # the m in S with nothing of S below it
    n = len(R)
    return [m for m in elems(S, n) if not any(has(R, x, m) for x in elems(S, n))]
def ax4(R): return all(least(R, S) for S in subsets(len(R)))

def segment(R, h):        # closed downwards
    n = len(R)
    return all(h >> b & 1 for a in elems(h, n) for b in range(n) if has(R, b, a))
def wo_by_segments(R):    # lecture page 100: what lies outside a proper segment is {b : a=b or a<b}
    n = len(R); full = (1 << n) - 1
    return all(any(full & ~h == (R[a] | 1 << a) for a in range(n))
               for h in range(full) if segment(R, h))

def j01():
    return all(len(F1[n]) == math.factorial(n) for n in F1)
def j02():
    return all({R for R in ALL[n] if asym(R) and trans(R) and comp(R)} == F1[n]
               == {R for R in ALL[n] if tricho(R) and trans(R)} for n in ALL)
def j03():
    return all({strict(R) for R in ALL[n] if refl(R) and anti(R) and trans(R) and
                all(has(R, a, b) or has(R, b, a) for a in range(n) for b in range(n))} == F1[n] for n in ALL)
def j04():
    R = (0b11, 0b11)      # 0 and 1 each <= the other
    T = strict(R)
    return refl(R) and trans(R) and not anti(R) and has(T, 0, 1) and has(T, 1, 0) and not has(T, 0, 0)
def j05():
    R = (0b010, 0b100, 0b001)
    return tricho(R) and not trans(R)
def j06():
    return all(least(R, S) == minimal(R, S) for n in F1 for R in F1[n] for S in subsets(n))
def j07():
    return any(least(R, S) != minimal(R, S) for R in POSET[2] for S in subsets(2))
def j08():
    ok = all(wo_by_segments(R) == ax4(R) for n in POSET for R in POSET[n])
    vals = {ax4(R) for n in POSET for R in POSET[n]}
    return ok and vals == {True, False}
def j09():                # the element that closes the step: h = all x below every s of S
    for n in F1:
        for R in F1[n]:
            for S in subsets(n):
                h = sum(1 << x for x in range(n) if S & ~R[x] == 0)
                out = (1 << n) - 1 & ~h
                if not segment(R, h) or h & S or least(R, out) != least(R, S): return False
    return True
def j10():                # cutting down keeps the premises (used for "three elements suffice")
    for R in F1[4]:
        for k in (1, 2, 3):
            for D in itertools.combinations(range(4), k):
                Q = tuple(sum(1 << j for j, y in enumerate(D) if has(R, x, y)) for x in D)
                if Q not in F1[k]: return False
    return True

CHECKS = [
    ("J01", "irreflexive+transitive+comparable: exactly n! relations on n = 1..4", j01),
    ("J02", "asymmetry form and exactly-one form give the same relations, n = 1..4", j02),
    ("J03", "strict parts of reflexive total orders are the same relations, n = 1..4", j03),
    ("J04", "explicit two-element case: without antisymmetry 2) fails for the strict part", j04),
    ("J05", "control: exactly-one alone does not give 2) (three-cycle)", j05),
    ("J06", "both wordings of 'first' agree for every set S in every order, n = 1..4", j06),
    ("J07", "control: without comparability the two wordings differ", j07),
    ("J08", "well-ordering as on page 100 <=> 4), all irreflexive transitive relations, n = 1..4", j08),
    ("J09", "the segment below S and its first outside element, as in report.md, n = 1..4", j09),
    ("J10", "orders on 4 elements cut down to 1..3 elements stay orders", j10),
]
for ident, text, f in CHECKS:
    print(ident, "PASS" if f() else "FAIL", text)
