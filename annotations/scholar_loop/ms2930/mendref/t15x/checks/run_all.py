"""Referee's own checks for page 31 r13-r16.  No code of the first reader is used.
A system on n elements is a tuple of n bit rows: bit b of row a is set iff a->b is in the system.
LOOPS=True: a->a is a sentence like any other.  LOOPS=False: a->a is never written down nor counted."""
import itertools as I
from math import factorial

no = bad = 0
def J(ok, text):
    global no, bad
    no += 1; bad += not ok
    print(f"J{no:02d} {'PASS' if ok else 'FAIL'} {text}")

def close(S, loops=True):
    "Warshall"
    S = list(S); n = len(S)
    for k in range(n):
        for a in range(n):
            if S[a] >> k & 1: S[a] |= S[k]
    return tuple(S) if loops else tuple(r & ~(1 << a) for a, r in enumerate(S))
def rule_close(S, loops=True):
    "the rule alone, one inference at a time; with loops=False an inference that would give a->a is not made"
    S = set(S); grown = True
    while grown:
        grown = False
        for (a, b), (c, d) in I.product(list(S), repeat=2):
            if b == c and (loops or a != d) and (a, d) not in S: S.add((a, d)); grown = True
    return frozenset(S)
pairs = lambda S: [(a, b) for a in range(len(S)) for b in range(len(S)) if S[a] >> b & 1]
def rows(P, n):
    S = [0] * n
    for a, b in P: S[a] |= 1 << b
    return tuple(S)
def without(S, p):
    S = list(S); S[p[0]] &= ~(1 << p[1]); return tuple(S)

def condition(R):
    "literal: distinct x,y,z in a cycle of R (a longer cycle of a closed system has such a triple); or x<->y and z joined"
    n = len(R); h = lambda a, b: R[a] >> b & 1
    for x, y, z in I.permutations(range(n), 3):
        if h(x, y) and h(y, z) and h(z, x): return True
        if h(x, y) and h(y, x) and (h(x, z) or h(z, x) or h(y, z) or h(z, y)): return True
    return False
def core(R, loops):
    "the sentences that lie in every axiom system: those not derivable from all the others"
    return [p for p in pairs(R) if not close(without(R, p), loops)[p[0]] >> p[1] & 1]
def unique(R, loops):
    """R has one independent axiom system iff its core generates R: every axiom system contains the core; if the core
    does not generate R, an independent S has a member p outside it, R-{p} generates R and thins to a second one."""
    return close(rows(core(R, loops), len(R)), loops) == R

def extend(R, loops):
    "all closed systems on n+1 elements whose restriction to the first n is R (R closed)"
    n = len(R); full = 1 << n
    Q = tuple(r | 1 << a for a, r in enumerate(R))
    ups = [B for B in range(full) if all(Q[b] & ~B == 0 for b in range(n) if B >> b & 1)]
    for A in range(full):                                  # A = elements with an arrow to the new one
        if any(R[x] & A and not A >> x & 1 for x in range(n)): continue
        for B in ups:                                      # B = elements the new one has an arrow to
            if loops: good = all(R[a] & B == B for a in range(n) if A >> a & 1)
            else: good = all(Q[a] & B == B for a in range(n) if A >> a & 1)
            if not good: continue
            new = tuple(R[a] | (A >> a & 1) << n for a in range(n))
            for l in ((0, 1) if loops and not A & B else (1,) if loops else (0,)):
                yield new + (B | l << n,)
def canon(R):
    "least image under all renamings, and the number of different images"
    n = len(R); P = pairs(R); im = set()
    for q in I.permutations(range(n)): im.add(rows([(q[a], q[b]) for a, b in P], n))
    return min(im), len(im)
def types(n, loops, start):
    "one closed system of every isomorphism type on n elements, and the number of labelled ones"
    seen = set(); out = []; total = 0
    for R in start:
        for X in extend(R, loops):
            if X in seen: continue
            c, k = canon(X); total += k if c not in seen else 0
            if c in seen: continue
            n_ = len(X); P = pairs(X)
            for q in I.permutations(range(n_)): seen.add(rows([(q[a], q[b]) for a, b in P], n_))
            out.append(c)
    return out, total

# 1. bare listing by the rule itself, up to 3 elements, both conventions
ok = ok2 = ok3 = True; count = 0
for loops in (True, False):
    for n in (1, 2, 3):
        U = [(a, b) for a in range(n) for b in range(n) if loops or a != b]
        by = {}; allsys = {}
        for m in range(1 << len(U)):
            S = frozenset(p for i, p in enumerate(U) if m >> i & 1); R = rule_close(S, loops)
            ok3 &= rows(R, n) == close(rows(S, n), loops)
            allsys.setdefault(R, []).append(S)
            if all(p not in rule_close(S - {p}, loops) for p in S): by.setdefault(R, []).append(S)
        for R in allsys:
            count += 1; r = rows(R, n); k = len(by.get(R, ()))
            ok &= k >= 1 and (k > 1) == condition(r)
            ok2 &= (k == 1) == unique(r, loops) and set(core(r, loops)) == set(frozenset.intersection(*allsys[R]))
J(ok, f"THEOREM by listing with the rule alone, all {count} closed systems on 1, 2, 3 elements, both conventions on a->a")
J(ok3, "derivable by the rule = joined by a path, same range, also when a->a may not be written down")
J(ok2, "test used below: 'one independent axiom system' = 'the sentences common to all axiom systems generate R', same range")

# 2. all closed systems up to isomorphism
T = {True: {1: [(0,), (1,)]}, False: {1: [(0,)]}}; lab = {}
for loops, top in ((True, 5), (False, 6)):
    for n in range(2, top + 1): T[loops][n], lab[loops, n] = types(n, loops, T[loops][n - 1])
J([lab[True, n] for n in (2, 3, 4, 5)] == [13, 171, 3994, 154303] and
  [lab[False, n] for n in (2, 3, 4, 5, 6)] == [4, 29, 355, 6942, 209527],
  "enumeration complete: labelled numbers of transitive relations and of preorders agree with the known ones")
th = lambda R, loops: unique(R, loops) != condition(R)
J(all(th(R, True) for n in T[True] for R in T[True][n]),
  f"THEOREM, all closed systems up to 5 elements, a->a counted ({len(T[True][5])} types on 5)")
J(all(th(R, False) for n in T[False] for R in T[False][n]),
  f"THEOREM, all closed systems up to 6 elements, a->a not counted ({len(T[False][6])} types on 6)")

# 3. steps of the proof, on the same types
ok = okM = okI = True; nM = nw = nH = nT = 0; okH = okT = True
for loops, top in ((True, 5), (False, 6)):
    for n in range(2, top + 1):
        for R in T[loops][n]:
            h = lambda a, b: R[a] >> b & 1
            cls = [frozenset([a] + [b for b in range(n) if h(a, b) and h(b, a)]) for a in range(n)]
            if not condition(R):
                nM += 1; M = set()
                btw = lambda x, y: {z for z in range(n) if z not in (x, y) and h(x, z) and h(z, y)}
                for a, b in pairs(R):
                    if len(cls[a]) == 2:
                        ok &= cls[a] == cls[b]
                        if a != b: M.add((a, b))
                    elif a == b or not btw(a, b): M.add((a, b))
                    if a != b and len(cls[a]) == 1:
                        for z in btw(a, b):               # the induction step
                            nw += 1
                            okI &= len(cls[z]) == 1 and btw(a, z) < btw(a, b) and btw(z, b) < btw(a, b)
                okM &= M == set(core(R, loops)) and close(rows(M, n), loops) == R
            else:
                big = [C for C in set(cls) if len(C) >= 3]
                for C in big:
                    D = sorted(C); rest = [p for p in pairs(R) if not (p[0] in C and p[1] in C)]
                    for t in list(I.permutations(D[1:]))[:6]:
                        t = (D[0],) + t; H = {(t[i], t[(i + 1) % len(t)]) for i in range(len(t))}
                        G = rows(rest + list(H), n); nH += 1
                        # exactly H survives in every thinning: no member of H is derivable from all the others
                        okH &= close(G, loops) == R and all(not close(without(G, p), loops)[p[0]] >> p[1] & 1 for p in H)
                        okH &= H != {(b, a) for a, b in H}
                if not big:
                    for C in set(cls):
                        if len(C) != 2: continue
                        for a, b in (sorted(C), sorted(C)[::-1]):
                            for out in (True, False):
                                far = lambda p, z: (p[0] == z and p[1] not in C) if out else (p[1] == z and p[0] not in C)
                                if not any(far(p, b) for p in pairs(R)): continue
                                G = rows([p for p in pairs(R) if not far(p, b)], n); nT += 1
                                bare = rows([p for p in pairs(G) if not far(p, a)], n)
                                okT &= close(G, loops) == R and close(bare, loops) != R
J(ok and okM, f"part 2: M is exactly the set of sentences common to all axiom systems, and generates R ({nM} types without the condition)")
J(okI, f"part 2, induction: z between x and y is alone in its class, and the elements between x,z and z,y are proper subsets ({nw} triples)")
J(okH and nH > 0, f"part 1 (i): H with the outside of C generates R, no member of H can be thinned away, H differs from its reversal ({nH} cases)")
J(okT and nT > 0, f"part 1 (ii): links of b dropped still generates R, dropping those of a as well does not; both directions ({nT} cases)")

# 4. seven elements: every extension of the 6-element types by one element
n7 = 0; ok = True
import time; t0 = time.time(); done = True
for i, R in enumerate(T[False][6]):
    if time.time() - t0 > 25: done = False; break
    for X in extend(R, False):
        n7 += 1; ok &= th(X, False)
J(ok and n7 > 0, f"THEOREM on 7 elements, a->a not counted: {n7} systems, " + ("every isomorphism type met" if done else f"PARTIAL: {i} of {len(T[False][6])} six-element types extended"))

# 5. the page's sentence
two, link = (0b10, 0b01), close((0b010, 0b101, 0), False)
J(unique(two, False) and unique(close(two), True), "page's sentence, sufficient half: a<->b alone has a cycle and one independent axiom system (both conventions)")
J(not unique(link, False) and not unique(close(link), True) and
  not any(link[x] >> y & 1 and link[y] >> z & 1 and link[z] >> x & 1 for x, y, z in I.permutations(range(3))),
  "page's sentence, necessary half with three different elements demanded: a<->b, b->c has two systems and no such cycle")
print(f"{no - bad} of {no} pass")
