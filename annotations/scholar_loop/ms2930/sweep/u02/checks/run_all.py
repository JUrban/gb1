"""Checks for R287 (page 122, r11-r15, struck variant). Run with python -I -B checks/run_all.py"""
import itertools, math


def models(n, two_way=True, total=True, irrefl=False):
    """All Y on {0..n-1} satisfying the formula of r11-r15, every relation and every pair U,V tried."""
    D = range(n)
    preds = list(itertools.product((False, True), repeat=n))
    # (U)(V) with the premise: U, V non-empty, (x)(U(x) ~ not V(x))
    divs = [(U, V) for U in preds for V in preds
            if any(U) and any(V) and all(U[x] == (not V[x]) for x in D)]
    out = []
    for bits in range(1 << (n * n)):
        Y = [[bool(bits >> (x * n + y) & 1) for y in D] for x in D]
        ok_count = (lambda k: k == 1) if total else (lambda k: k <= 1)
        if not all(ok_count(sum(Y[x])) for x in D):
            continue
        if not all(ok_count(sum(Y[y][x] for y in D)) for x in D):
            continue
        if irrefl and any(Y[x][x] for x in D):
            continue
        if all(any(Y[x][y] and ((U[x] and V[y]) or (two_way and V[x] and U[y]))
                   for x in D for y in D) for U, V in divs):
            out.append(Y)
    return out


def one_cycle(p):
    x, k = p[0], 1
    while x != 0:
        x, k = p[x], k + 1
    return k == len(p)


def is_cycle_rel(Y):
    n = len(Y)
    if not all(sum(r) == 1 for r in Y):
        return False
    p = [r.index(True) for r in Y]
    return sorted(p) == list(range(n)) and one_cycle(p)


def report(k, ok, text):
    print(f"K{k:02d} {'PASS' if ok else 'FAIL'} {text}")


N = (1, 2, 3, 4)
M = {n: models(n) for n in N}
counts = [len(M[n]) for n in N]
report(1, counts == [math.factorial(n - 1) for n in N] and all(is_cycle_rel(Y) for n in N for Y in M[n]),
       f"literal formula, n=1..4: models are the single n-cycles, counts {counts}")

ok = True
for n in range(1, 9):
    full = (1 << n) - 1
    for p in itertools.permutations(range(n)):
        crossing = all(any((S >> x & 1) != (S >> p[x] & 1) for x in range(n)) for S in range(1, full))
        ok &= crossing == one_cycle(p)
report(2, ok, "all permutations of n=1..8: every division is crossed exactly when there is one cycle")

# Z with Y(x,y) iff y = x+1. A division not crossed = a two-way infinite 0/1 word, equal at neighbours,
# containing both letters; such a word has a finite segment with both. Search all segments by their states.
start = {(a, a == 0, a == 1) for a in (0, 1)}
seen, todo = set(start), list(start)
while todo:
    last, z, o = todo.pop()
    for b in (0, 1):
        if b != last:
            continue  # neighbours in different classes would be a crossing
        s = (b, z or b == 0, o or b == 1)
        if s not in seen:
            seen.add(s)
            todo.append(s)
report(3, not any(z and o for _, z, o in seen),
       "countermodel Z, successor: no segment of any length has both classes and no crossing")

# One-way form (only U(x) & V(y)) on Z with U = {m >= 0}: an arrow from U to V needs m >= 0 and m+1 < 0.
# The truth of both depends only on the class m <= -2, m = -1, m >= 0; one member of each decides it.
report(4, not any((m >= 0) and not (m + 1 >= 0) for m in (-2, -1, 0)),
       "one-way form on Z: U = {m >= 0} has no arrow into V, so the successor does not satisfy it")

report(5, all(models(n, two_way=False) == M[n] for n in N),
       "n=1..4: one-way and two-way forms have the same models (they part only on infinite domains)")

ci = [len(models(n, irrefl=True)) for n in N]
report(6, ci == [0, 1, 2, 6], f"with the struck member (x) not Y(x,x), n=1..4: counts {ci}")

pm = models(3, total=False)
report(7, len(pm) == 8 and sum(is_cycle_rel(Y) for Y in pm) == 2,
       f"if F meant only 'at most one', n=3 would have {len(pm)} models, not only the 2 cycles")
