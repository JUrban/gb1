"""Referee's own checks, page 31 r13-r16 (R080).  Shares no code with proof/checks.
A system on n elements is stored as n row masks; row[a] has bit b iff a->b is in the system."""
import itertools as I
import numpy as np

no = bad = 0
def J(ok, text):
    global no, bad
    no += 1; bad += not ok
    print(f"J{no:02d} {'PASS' if ok else 'FAIL'} {text}")

# ---------- small cases, straight from the definitions (sets of pairs, one rule application at a time)
def derive(S, loops):
    S = set(S)
    while True:
        new = next(((a, d) for (a, b) in S for (c, d) in S if b == c and (a, d) not in S and (loops or a != d)), None)
        if new is None: return frozenset(S)
        S.add(new)

def literal(R, n):
    "conditions (i), (ii) word for word"
    for k in range(3, n + 1):
        for t in I.permutations(range(n), k):
            if all((t[j - 1], t[j]) in R for j in range(k)): return True
    return any({(a, b), (b, a)} <= R and R & {(a, c), (c, a), (b, c), (c, b)} for a, b, c in I.permutations(range(n), 3))

def classes(R, n):
    return {a: frozenset([a] + [b for b in range(n) if (a, b) in R and (b, a) in R]) for a in range(n)}

def M_of(R, n):
    "M exactly as (alpha), (beta), (gamma) of part 2"
    K = classes(R, n); M = set()
    for x, y in R:
        if len(K[x]) == 2 and y in K[x] and x != y: M.add((x, y))
        if x == y and len(K[x]) == 1: M.add((x, y))
        if x != y and len(K[x]) == len(K[y]) == 1 and not any((x, z) in R and (z, y) in R for z in range(n) if z not in (x, y)): M.add((x, y))
    return M

def small(n, loops):
    P = [(a, b) for a in range(n) for b in range(n) if loops or a != b]
    gen, th, incl, mgen, core = {}, True, True, True, True
    for r in range(len(P) + 1):
        for S in I.combinations(P, r): gen.setdefault(derive(S, loops), []).append(frozenset(S))
    for R, G in gen.items():
        ind = [S for S in G if not any(p in derive(S - {p}, loops) for p in S)]
        L = literal(R, n)
        th &= (len(ind) > 1) == L and len(ind) >= 1
        inter = frozenset.intersection(*G)
        core &= (len(ind) == 1) == (derive(inter, loops) == R)
        if not L:
            M = M_of(R, n)
            incl &= all(M <= S for S in G); mgen &= derive(M, loops) == R and ind == [frozenset(M)]
    return len(gen), th, incl, mgen, core

for n, loops in ((3, True), (4, False)):
    c, th, incl, mgen, core = small(n, loops)
    w = f"{c} closed systems on {n} elements, a->a {'counted' if loops else 'not counted'}"
    J(th, "theorem, every subset listed, rule applied step by step: " + w)
    J(incl and mgen, "part 2: every axiom system contains M; M generates and is the only independent one: " + w)
    J(core, "unique independent system iff the common part of all axiom systems generates (used below): " + w)

# ---------- larger cases, vectorised
def closure(A):
    A = A.copy(); n = A.shape[1]
    for k in range(n):
        for i in range(n): A[:, i] |= A[:, k] * ((A[:, i] >> k) & 1)
    return A

def extend(A, loops):
    "all closed systems on n+1 elements from all on n (a restriction of a closed system is closed)"
    N, n = A.shape; out = []
    if not N: return A
    for inn in range(1 << n):                    # which old elements point to the new one
        for o in range(1 << (n + 1 if loops else n)):    # row of the new element
            B = np.concatenate([A | (np.array([(inn >> i & 1) << n for i in range(n)], np.uint8)), np.full((N, 1), o, np.uint8)], 1)
            ok = np.ones(N, bool)
            for i in range(n + 1):
                need = np.zeros(N, np.uint8)
                for k in range(n + 1): need |= B[:, k] * ((B[:, i] >> k) & 1)
                if not loops: need &= np.uint8(255 ^ (1 << i))
                ok &= (need & ~B[:, i]) == 0
            out.append(B[ok])
    return np.concatenate(out)

def many(A, loops):
    "True where more than one independent axiom system: the sentences not derivable from all others do not generate"
    N, n = A.shape; core = np.zeros_like(A)
    for a in range(n):
        for b in range(n):
            has = (A[:, a] >> b & 1) == 1
            if not has.any(): continue
            B = A[has]; B[:, a] &= np.uint8(255 ^ (1 << b))
            core[has, a] |= (((closure(B)[:, a] >> b) & 1) ^ 1) << b
    C = closure(core)
    if not loops:
        for i in range(n): C[:, i] &= np.uint8(255 ^ (1 << i))
    return (C != A).any(1)

def cond(A):
    "(i): x->y->z->x with x,y,z different (in a closed system a longer cycle contains one); (ii) word for word"
    N, n = A.shape; e = lambda a, b: (A[:, a] >> b & 1) == 1
    r = np.zeros(N, bool)
    for a, b, c in I.permutations(range(n), 3):
        r |= e(a, b) & e(b, c) & e(c, a)
        r |= e(a, b) & e(b, a) & (e(a, c) | e(c, a) | e(b, c) | e(c, b))
    return r

for loops, top, known in ((True, 5, 154303), (False, 6, 209527)):
    A = np.array([[0], [1]] if loops else [[0]], np.uint8)
    while A.shape[1] < top: A = extend(A, loops)
    m, c = many(A, loops), cond(A)
    J(len(A) == known and (m == c).all(), f"theorem, all {len(A)} closed systems on {top} elements, a->a {'counted' if loops else 'not counted'} ({int(m.sum())} with more than one)")

# ---------- the page's own sentence
def indep(R, n):
    R = derive(R, True); R_ = sorted(R)
    return [S for r in range(len(R_) + 1) for S in map(frozenset, I.combinations(R_, r))
            if derive(S, True) == R and not any(p in derive(S - {p}, True) for p in S)]
J(len(indep({(0, 1), (1, 0)}, 2)) == 1, "a<->b alone: a cycle, one independent axiom system (page's 'hinreichend' fails)")
J(len(indep({(0, 1), (1, 0), (0, 2)}, 3)) == 2 and len(classes(derive({(0, 1), (1, 0), (0, 2)}, True), 3)[0]) == 2,
  "a<->b, a->c: two independent axiom systems, no cycle of three ('notwendig' fails if n>=3)")
print(f"{no - bad} of {no} pass")
