"""Page 31 r13-r16: independent axiom systems of a finite closed system of sentences a->b, and cycles.
A system is a set of pairs (a,b).  Convention B: a->a is a sentence like any other.  Convention A: a->a is not counted."""
import itertools as I, random, numpy as np

def rule(S):
    "closure under the Kettenschluss itself: a->b, b->c / a->c"
    S = set(S)
    while True:
        N = {(a, d) for a, b in S for c, d in S if b == c} - S
        if not N: return frozenset(S)
        S |= N
def paths(S):
    "all (a,b) with a path of length >= 1 from a to b in S"
    S = set(S); out = {}
    for a, b in S: out.setdefault(a, set()).add(b)
    R = set()
    for a in out:
        seen, todo = set(), list(out[a])
        while todo:
            x = todo.pop()
            if x not in seen: seen.add(x); todo += out.get(x, ())
        R |= {(a, x) for x in seen}
    return frozenset(R)
def cl(S, loops): return paths(S) if loops else frozenset(p for p in paths(S) if p[0] != p[1])
def field(R): return sorted({x for p in R for x in p})
def cls(R, a): return frozenset({a} | {b for b in field(R) if (a, b) in R and (b, a) in R})
def criterion(R):
    "theorem's condition, by classes of mutually connected elements"
    for a in field(R):
        C = cls(R, a)
        if len(C) >= 3 or len(C) == 2 and any((x in C) != (y in C) for x, y in R): return True
    return False
def criterion_literal(R):
    "the condition word for word: a cycle through k>=3 different elements, or a<->b and a further element c joined to a or b"
    F = field(R)
    for k in range(3, len(F) + 1):
        for t in I.permutations(F, k):
            if all((t[i], t[(i + 1) % k]) in R for i in range(k)): return True
    return any((a, b) in R and (b, a) in R and ({(a, c), (c, a), (b, c), (c, b)} & R) for a, b, c in I.permutations(F, 3))
def thin(S, loops):
    "drop superfluous sentences one after the other"
    S = set(S); R = cl(S, loops)
    for p in sorted(S):
        if cl(S - {p}, loops) == R: S.remove(p)
    return frozenset(S)
def independent(T, loops):
    return all(p not in cl(T - {p}, loops) for p in T)
def two_systems(R, loops):
    "the construction of part 1 of the proof"
    big = [C for C in {cls(R, a) for a in field(R)} if len(C) >= 3]
    if big:
        C = sorted(big[0]); m = len(C); out = []
        for H in ({(C[i], C[(i + 1) % m]) for i in range(m)}, {(C[(i + 1) % m], C[i]) for i in range(m)}):
            T = thin({p for p in R if not (p[0] in C and p[1] in C)} | H, loops)
            assert {p for p in T if p[0] in C and p[1] in C} == H
            out.append(T)
        return out
    for C in {cls(R, a) for a in field(R)}:
        if len(C) != 2: continue
        for s in (0, 1):                      # s=0: arrows leaving C, s=1: arrows entering C
            ext = lambda p, z: p[s] == z and p[1 - s] not in C
            if any(ext(p, z) for p in R for z in C):
                out = []
                for keep, drop in (sorted(C), sorted(C)[::-1]):
                    T = thin({p for p in R if not ext(p, drop)}, loops)
                    assert any(ext(p, keep) for p in T) and not any(ext(p, drop) for p in T)
                    out.append(T)
                return out
def minimum(R):
    "the set M of part 2: pairs of the 2-classes, loops outside them, sentences with nothing between"
    F = field(R); M = set()
    for a, b in R:
        C = cls(R, a)
        if len(C) == 2:
            if b in C and a != b: M.add((a, b))
        elif a == b or not any((a, z) in R and (z, b) in R for z in F if z not in (a, b)): M.add((a, b))
    return frozenset(M)
def proof_ok(R, loops):
    if criterion(R):
        T = two_systems(R, loops)
        return T[0] != T[1] and all(t <= R and cl(t, loops) == R and independent(t, loops) for t in T)
    M = minimum(R)
    # M generates R, and each member of M is missing from cl(R - {it}): it lies in every axiom system
    return cl(M, loops) == R and all(p not in cl(R - {p}, loops) for p in M)

bad = 0
def K(ok, text):
    global bad, no
    no += 1; bad += not ok
    print(f"K{no:02d} {'PASS' if ok else 'FAIL'} {text}")
no = 0

# --- all 65536 systems on 4 elements, a->a counted
P = [(a, b) for a in range(4) for b in range(4)]
sets = [frozenset(P[i] for i in range(16) if s >> i & 1) for s in range(1 << 16)]
ix = {p: i for i, p in enumerate(P)}
code = lambda S: sum(1 << ix[p] for p in S)
CL = [paths(S) for S in sets]; C = [code(R) for R in CL]
K(all(rule(sets[s]) == CL[s] for s in range(0, 1 << 16)), "Lemma 0: derivable by the Kettenschluss = joined by a path, all 65536 systems on 4 elements")
systems = {}
for s in range(1 << 16):
    if all(C[s ^ 1 << i] != C[s] for i in range(16) if s >> i & 1): systems.setdefault(C[s], []).append(s)
closed = [s for s in range(1 << 16) if C[s] == s]
K(len(closed) == 3994 and set(systems) == set(closed), f"{len(closed)} closed systems on 4 elements, each with at least one independent axiom system")
K(all(criterion(sets[s]) == criterion_literal(sets[s]) for s in closed), "condition by classes = condition word for word (4 elements)")
K(all((len(systems[s]) > 1) == criterion(sets[s]) for s in closed), "THEOREM, complete listing of all independent axiom systems, 4 elements, a->a counted")
K(all(proof_ok(sets[s], True) for s in closed), "constructions of the proof (two systems / the minimum M), same 3994 systems")
K(all(systems[s] == [code(minimum(sets[s]))] for s in closed if not criterion(sets[s])), "where the condition fails, M is the only independent axiom system")

# --- all 2^20 systems on 5 elements, a->a not counted
Q = [(a, b) for a in range(5) for b in range(5) if a != b]; qi = {p: i for i, p in enumerate(Q)}
S = np.arange(1 << 20, dtype=np.int64); X = S.copy()
while True:
    Y = X.copy()
    for a, b, c in I.permutations(range(5), 3): Y |= ((Y >> qi[a, b]) & (Y >> qi[b, c]) & 1) << qi[a, c]
    if (Y == X).all(): break
    X = Y
ind = np.ones(1 << 20, bool)
for i in range(20):
    has = (S >> i & 1) == 1; ind &= ~has | (X[S ^ (1 << i)] != X)
num = np.bincount(X[ind], minlength=1 << 20)
cl5 = [int(s) for s in np.nonzero(X == S)[0]]
dec = lambda s: frozenset(Q[i] for i in range(20) if s >> i & 1)
def crit5(R):   # without a->a the class test works unchanged
    return criterion(R)
K(len(cl5) == 6942 and all((num[s] > 1) == crit5(dec(s)) and num[s] >= 1 for s in cl5), f"THEOREM, complete listing, all {len(cl5)} closed systems on 5 elements, a->a not counted")
K(all(proof_ok(dec(s), False) for s in cl5), "constructions of the proof, same 6942 systems")

# --- larger systems: the constructions only
rnd = random.Random(31); cnt = [0, 0]; ok = True
for t in range(1500):
    n = rnd.randint(6, 9); d = rnd.choice((.04, .07, .1, .14))
    G = {(a, b) for a in range(n) for b in range(n) if rnd.random() < d}
    if t % 3 == 0: G = {(a, b) for a, b in G if 1 < a < b} | {(0, 1), (1, 0)}   # an isolated pair beside an order
    for loops in (True, False):
        R = cl(G, loops); cnt[criterion(R)] += 1; ok &= proof_ok(R, loops)
K(ok and min(cnt) > 300, f"constructions on random closed systems with 6 to 9 elements ({cnt[0]} without, {cnt[1]} with the condition): sample")

# --- the page's sentence
lst = lambda R: len(systems[code(rule(R))])
K(lst({(0, 1), (1, 0)}) == 1, "page's sufficient half refuted with n=2 allowed: a<->b alone has one independent axiom system")
r = {(0, 1), (1, 0), (0, 2)}
K(lst(r) == 2 and not any(len(cls(rule(r), a)) > 2 for a in range(3)), "page's necessary half refuted if n>=3 is demanded: a<->b, a->c has two, no cycle of three")
K(all(any(len(cls(sets[s], a)) > 1 for a in range(4)) for s in closed if len(systems[s]) > 1), "necessary half holds with n=2 allowed (4 elements)")
K(rule({(0, 1), (1, 2)}) == rule({(0, 1), (1, 2), (0, 2)}), "without 'independent': a->b,b->c and a->b,b->c,a->c are different systems for a cycle-free closed system")

# --- added after the referee: step 1(ii), "T has nothing from b outward, something from a outward".
# Not one order of thinning but every axiom system is tried, independent or not.
def links(closed, clo, dec, enc):
    """For every closed R under (ii) without (i), either direction of the link, either naming of the class {a,b}.
    clo[s] = code of the closure of s.  Returns [cases, axiom systems without b-sentences, those of them that have no
    a-sentence either, axiom systems without a-sentences, those of them without b-sentences, cases with none to thin]"""
    clo = np.asarray(clo); n = [0] * 6
    for r in closed:
        R = dec(r); F = field(R)
        if any(len(cls(R, x)) > 2 for x in F): continue
        two = [sorted(C) for C in {cls(R, x) for x in F} if len(C) == 2]
        gen = np.nonzero(clo == r)[0] if two else None
        for C in two:
            for s in (0, 1):                  # s=0: sentences leaving the class, s=1: entering it
                out = lambda z: enc({p for p in R if p[s] == z and p[1 - s] not in C})
                for a, b in (C, C[::-1]):
                    A, B = out(a), out(b)
                    if not A | B: continue
                    noB, noA = (gen & B) == 0, (gen & A) == 0
                    n[0] += 1; n[1] += int(noB.sum()); n[2] += int((noB & noA).sum())
                    n[3] += int(noA.sum()); n[4] += int((noA & noB).sum()); n[5] += not noB.any()
    return n
for name, n in (("4 elements, a->a counted", links(closed, C, lambda s: sets[s], code)),
                ("5 elements, a->a not counted", links(cl5, X, dec, lambda S: sum(1 << qi[p] for p in S)))):
    K(n[0] > 0 and n[1] > 0 and n[2] == 0 and n[5] == 0,
      f"step 1(ii), {name}: {n[0]} cases, all {n[1]} axiom systems without a sentence b->d keep some a->d")
    K(n[3] > 0 and n[4] == 0,
      f"referee's situation, {name}: all {n[3]} axiom systems with every a->d thinned away contain a b->d, which the step has dropped")
print(f"{no - bad} of {no} pass")
