"""Referee's own checks (no code of the first reader).  Elements 0..n-1; a system is a bit mask over pairs.
Loop conventions: B = a->a is an ordinary sentence; F = a->a is free (trivial: derivable from nothing)."""
import itertools as I, random
import numpy as np

def chain(S):
    "closure by the Kettenschluss itself"
    S = set(S)
    while True:
        N = {(a, d) for a, b in S for c, d in S if b == c} - S
        if not N: return frozenset(S)
        S |= N

def has_long_cycle(R, n):
    "a simple cycle through at least 3 different elements, by search"
    def go(s, x, seen):
        for a, y in R:
            if a == x:
                if y == s and len(seen) >= 3: return True
                if y > s and y not in seen and go(s, y, seen | {y}): return True
        return False
    return any(go(s, s, {s}) for s in range(n))

def cond(R, n):
    "the theorem's condition word for word"
    if has_long_cycle(R, n): return True
    return any(a != b and (b, a) in R and any((a, c) in R or (c, a) in R or (b, c) in R or (c, b) in R
               for c in range(n) if c not in (a, b)) for a, b in R)

count = 0
def J(ok, text):
    global count; count += 1
    print(f"J{count:02d} {'PASS' if ok else 'FAIL'} {text}")

def listing5():
    "all 2^25 systems on 5 elements, a->a counted: Warshall on bit rows, then count independent systems per closure"
    n = 5; N = 1 << 25
    S = np.arange(N, dtype=np.int32)
    rows = [((S >> (5 * i)) & 31).astype(np.uint8) for i in range(n)]
    for k in range(n):
        for i in range(n):
            rows[i] |= rows[k] * ((rows[i] >> k) & 1)
    X = rows[0].astype(np.int32)
    for i in range(1, n): X |= rows[i].astype(np.int32) << (5 * i)
    del rows
    ind = np.ones(N, bool)
    for p in range(25):
        a = ind.reshape(-1, 2, 1 << p); x = X.reshape(-1, 2, 1 << p)
        a[:, 1, :] &= x[:, 1, :] != x[:, 0, :]
    num = np.bincount(X[ind], minlength=N)
    closed = np.nonzero(X == S)[0]
    bad = 0; multi = 0
    for s in closed.tolist():
        R = [(i // 5, i % 5) for i in range(25) if s >> i & 1]
        c = cond(set(R), 5)
        multi += c
        bad += not (num[s] >= 1 and (num[s] > 1) == c)
    J(bad == 0 and len(closed) == 154303, f"theorem, complete listing on 5 elements with a->a counted: {len(closed)} closed systems, {multi} with the condition, {bad} exceptions")

def small():
    "4 elements, the rule itself (not paths), both conventions; intersection of all axiom systems"
    n = 4
    for conv in ("B", "F"):
        P = [(a, b) for a in range(n) for b in range(n) if conv == "B" or a != b]
        def cl(S):
            if conv == "B": return chain(S)
            return frozenset(p for p in chain(set(S) | {(a, a) for a in range(n)}) if p[0] != p[1])
        sets = [frozenset(P[i] for i in range(len(P)) if m >> i & 1) for m in range(1 << len(P))]
        C = [cl(s) for s in sets]
        fam = {}
        for m, s in enumerate(sets):
            if all(C[m ^ 1 << P.index(p)] != C[m] for p in s): fam.setdefault(C[m], []).append(s)
        closed = [s for m, s in enumerate(sets) if C[m] == s]
        ok = all((len(fam[R]) > 1) == cond(R, n) for R in closed)
        J(ok, f"theorem on 4 elements, derivation by the rule, convention {conv}: {len(closed)} closed systems")
        ok = True
        for R in closed:
            if cond(R, n): continue
            cls = {a: {a} | {b for b in range(n) if (a, b) in R and (b, a) in R} for a in range(n)}
            M = set()
            for a, b in R:
                if len(cls[a]) == 2 and b in cls[a]:
                    if a != b: M.add((a, b))
                elif len(cls[a]) == 1 and len(cls[b]) == 1:
                    if a == b or not any((a, z) in R and (z, b) in R for z in range(n) if z not in (a, b)): M.add((a, b))
            ok &= fam[R] == [frozenset(M)] and frozenset.intersection(*fam[R]) == M
        J(ok, f"part 2: the set M of the proof is the only independent axiom system wherever the condition fails, convention {conv}")

def between_lemma():
    "the induction step: z between x and y => strictly fewer between x,z and z,y; all closed systems without the condition on 5, random on 6..10"
    def test(R, n):
        cls = {a: {a} | {b for b in range(n) if (a, b) in R and (b, a) in R} for a in range(n)}
        btw = lambda x, y: {z for z in range(n) if z not in (x, y) and (x, z) in R and (z, y) in R}
        k = 0
        for x, y in R:
            if x != y and len(cls[x]) == 1 and len(cls[y]) == 1:
                B = btw(x, y)
                for z in B:
                    k += 1
                    if not (len(cls[z]) == 1 and btw(x, z) <= B - {z} and btw(z, y) <= B - {z}): return -10**9
        return k
    rnd = random.Random(7); total = 0; used = 0
    for t in range(6000):
        n = rnd.randint(5, 10)
        G = {(a, b) for a in range(n) for b in range(n) if rnd.random() < rnd.choice((.05, .1, .2)) and (a < b or rnd.random() < .08)}
        R = chain(G)
        if cond(R, n): continue
        used += 1; total += test(R, n)
    J(total > 1000, f"lemma of the induction (fewer elements between) on {used} random closed systems without the condition, {total} instances")

def larger():
    "theorem on random closed systems with 6..8 elements and at most 16 sentences, all subsets listed (sample)"
    rnd = random.Random(11); done = 0; bad = 0; yes = 0
    while done < 120:
        n = rnd.randint(6, 8)
        G = {(rnd.randrange(n), rnd.randrange(n)) for _ in range(rnd.randint(3, 9))}
        R = sorted(chain(G))
        if len(R) > 14: continue
        done += 1
        ix = {p: i for i, p in enumerate(R)}
        C = []
        for m in range(1 << len(R)):
            C.append(chain([R[i] for i in range(len(R)) if m >> i & 1]))
        full = frozenset(R)
        num = sum(1 for m in range(1 << len(R)) if C[m] == full and all(C[m ^ 1 << i] != full for i in range(len(R)) if m >> i & 1))
        c = cond(set(R), n); yes += c
        bad += (num > 1) != c or num < 1
    J(bad == 0, f"theorem on {done} random closed systems with 6 to 8 elements ({yes} with the condition), all subsets listed: {bad} exceptions; sample")

def page():
    R = chain({(0, 1), (1, 0)}); P = sorted(R)
    gens = [set(c) for k in range(5) for c in I.combinations(P, k) if chain(c) == R]
    mins = [g for g in gens if not any(h < g for h in gens)]
    J(len(mins) == 1 and len(gens) > 1, f"a<->b alone: {len(mins)} independent axiom system, {len(gens)} axiom systems without 'independent' (page's sentence depends on that word)")

small(); between_lemma(); larger(); page(); listing5()
