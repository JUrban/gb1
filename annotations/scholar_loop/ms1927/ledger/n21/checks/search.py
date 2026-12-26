"""Search for the tables used in run_all.py: each of Russell's four remaining formulas is independent of the other three (0 designated)."""
import itertools, sys, time
def ok(name, O, N, V, d):
    I = lambda a, b: O[N[a]][b]
    if name == "taut": return all(I(O[a][a], a) in d for a in V)
    if name == "add": return all(I(a, O[b][a]) in d for a in V for b in V)
    if name == "perm": return all(I(O[a][b], O[b][a]) in d for a in V for b in V)
    if name == "sum": return all(I(I(b, c), I(O[a][b], O[a][c])) in d for a in V for b in V for c in V)
    if name == "mp": return all(not (I(a, b) in d) or b in d for a in d for b in V)
names = ["taut", "add", "perm", "sum"]
def tables(n):
    V = range(n)
    if n <= 3:
        for c in itertools.product(V, repeat=n * n):
            yield [c[i * n:i * n + n] for i in V]
    else:                                   # 0 absorbs, 1 neutral, commutative
        for x, y, z in itertools.product(V, repeat=3):
            yield [(0, 0, 0, 0), (0, 1, 2, 3), (0, 2, x, y), (0, 3, y, z)]
t0 = time.time(); found = {}
for n in (2, 3, 4):
    V = range(n)
    for O in tables(n):
        for N in itertools.product(V, repeat=n):
            if time.time() - t0 > 50: print(found, "time"); sys.exit()
            for d in ({0},):
                if not ok("mp", O, N, V, d): continue
                bad = [x for x in names if not ok(x, O, N, V, d)]
                if len(bad) == 1 and bad[0] not in found: found[bad[0]] = (n, [list(r) for r in O], list(N)); print(bad[0], found[bad[0]], flush=True)
    if len(found) == 4: break
# second pass: the same with associativity required to hold
print("with associativity:"); 
for n in (3, 4):
    V = range(n)
    gen = ([(0, 0, 0), (0, 1, 2), (0, 2, x)] for x in V) if n == 3 else tables(4)
    for O in gen:
        for N in itertools.product(V, repeat=n):
            I = lambda a, b: O[N[a]][b]
            if not ok("mp", O, N, V, {0}): continue
            bad = [x for x in names if not ok(x, O, N, V, {0})]
            if len(bad) == 1 and all(I(O[a][O[b][c]], O[b][O[a][c]]) == 0 for a in V for b in V for c in V) and ("a" + bad[0]) not in found:
                found["a" + bad[0]] = 1; print(bad[0], O, N)
