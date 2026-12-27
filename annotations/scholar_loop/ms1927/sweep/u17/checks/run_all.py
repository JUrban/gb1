"""Checks for R164 and R168. Own evaluator only; no files are read."""
from itertools import product

B = (False, True)
def imp(x, y): return (not x) or y
results = []
def check(ok, text):
    results.append(ok)
    print("K%02d %s %s" % (len(results), "PASS" if ok else "FAIL", text))

# R164: the six formulas as read (page 076 r01-r04), all 8 assignments
six = [
    ("A&B->A", lambda a, b, c: imp(a and b, a)),
    ("A&B->B", lambda a, b, c: imp(a and b, b)),
    ("A->(B->A&B)", lambda a, b, c: imp(a, imp(b, a and b))),
    ("A->AvB", lambda a, b, c: imp(a, a or b)),
    ("B->AvB", lambda a, b, c: imp(b, a or b)),
    ("(A->C)->((B->C)->(AvB->C))", lambda a, b, c: imp(imp(a, c), imp(imp(b, c), imp(a or b, c)))),
]
for name, f in six:
    check(all(f(*v) for v in product(B, repeat=3)), "R164 " + name + " true in all 8 cases")

# R168: domains of 1..3 things. b(a,p) = P[a][p], a condition A without free a = Q[p]
def preds(n):
    for bits in product(B, repeat=n * n):
        yield [bits[i * n:(i + 1) * n] for i in range(n)]

ax1 = ax2 = r_all = r_ex = True
for n in (1, 2, 3):
    D = range(n)
    for P in preds(n):
        for p in D:
            column = [P[a][p] for a in D]
            for b in D:
                ax1 &= imp(all(column), column[b])
                ax2 &= imp(column[b], any(column))
        for Q in product(B, repeat=n):
            if all(imp(Q[p], P[a][p]) for a in D for p in D):
                r_all &= all(imp(Q[p], all(P[a][p] for a in D)) for p in D)
            if all(imp(P[a][p], Q[p]) for a in D for p in D):
                r_ex &= all(imp(any(P[a][p] for a in D), Q[p]) for p in D)
check(ax1, "R168 (a)Aa->Ab, 1-3 things, one parameter, all predicates")
check(ax2, "R168 Ab->(Ea)Aa, same range")
check(r_all, "R168 rule for (a) preserves truth in every such structure")
check(r_ex, "R168 rule for (Ea) preserves truth in every such structure")

# Without the condition on the free variable: two things, P true of the first only
P = (True, False)
prem = all(imp(P[a], P[a]) for a in range(2))
check(prem and not all(imp(P[a], all(P)) for a in range(2)),
      "R168 rule for (a) fails if a is free in the other side (2 things)")
check(prem and not all(imp(any(P), P[a]) for a in range(2)),
      "R168 rule for (Ea) fails if a is free in the other side (2 things)")

# Putting b for a where b is then caught by an operator: A(a) = (Eb) R(a,b), R = 'different'
R = lambda x, y: x != y
left = all(any(R(a, b) for b in range(2)) for a in range(2))
right = any(R(b, b) for b in range(2))
check(left and not right, "R168 (a)Aa->Ab fails if b is caught by an operator in A (2 things)")
print("passed", sum(results), "of", len(results))
