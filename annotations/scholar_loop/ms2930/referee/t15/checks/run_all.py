"""Referee's own checks for R080 (page 31, r13-r16). No code of the first reader is used.
A relation on n elements is a list of n successor bitmasks."""
import itertools as I, random, time
def closure(r):
    r = list(r)
    for k in range(len(r)):
        for i in range(len(r)):
            if r[i] >> k & 1: r[i] |= r[k]
    return r
def strip(r): return [m & ~(1 << i) for i, m in enumerate(r)]
def cl(r, loops): r = closure(r); return r if loops else strip(r)
def pairs(r): return [(i, j) for i in range(len(r)) for j in range(len(r)) if r[i] >> j & 1]
def rel(ps, n):
    r = [0] * n
    for a, b in ps: r[a] |= 1 << b
    return r
def without(r, p): r = list(r); r[p[0]] &= ~(1 << p[1]); return r
def cond_literal(r):
    "words of the theorem: simple cycle with k>=3 members, or a<->b with a third element joined to a or b"
    n = len(r); has = lambda a, b: r[a] >> b & 1
    for k in range(3, n + 1):
        for t in I.permutations(range(n), k):
            if t[0] == min(t) and all(has(t[i - 1], t[i]) for i in range(k)): return True
    return any(has(a, b) and has(b, a) and (has(a, c) or has(c, a) or has(b, c) or has(c, b)) for a, b, c in I.permutations(range(n), 3))
def cond(r):
    "in a closed system: a two-cycle a<->b and a third element joined to a or b (a longer cycle contains this)"
    n = len(r)
    for a in range(n):
        for b in range(a):
            if r[a] >> b & 1 and r[b] >> a & 1:
                o = ~(1 << a | 1 << b)
                if (r[a] | r[b]) & o or any(r[c] >> a & 1 or r[c] >> b & 1 for c in range(n) if c not in (a, b)): return True
    return False
def indispensable(r, loops): return [p for p in pairs(r) if not cl(without(r, p), loops)[p[0]] >> p[1] & 1]
def unique(r, loops):
    "exactly one independent axiom system <=> the indispensable sentences generate r (else thin r-p for a superfluous p in the only one)"
    return cl(rel(indispensable(r, loops), len(r)), loops) == r
def list_all(n, loops):
    "every subset, by increasing definition of independence: {closed system: number of independent axiom systems}"
    P = [(a, b) for a in range(n) for b in range(n) if loops or a != b]; C = []; cnt = {}
    for s in range(1 << len(P)): C.append(tuple(cl(rel([p for i, p in enumerate(P) if s >> i & 1], n), loops)))
    for s, c in enumerate(C):
        cnt.setdefault(c, 0)
        cnt[c] += all(not C[s & ~(1 << i)][p[0]] >> p[1] & 1 for i, p in enumerate(P) if s >> i & 1)
    return cnt
def preorders(n):
    "all reflexive transitive relations, one element added at a time"
    if n == 0: yield []; return
    m = n - 1
    for r in preorders(m):
        up = [U for U in range(1 << m) if all(r[i] & ~U == 0 for i in range(m) if U >> i & 1)]
        for D in range(1 << m):
            if any(r[i] & D and not D >> i & 1 for i in range(m)): continue
            for U in up:
                if all(U & ~r[i] == 0 for i in range(m) if D >> i & 1):
                    yield [r[i] | (D >> i & 1) << m for i in range(m)] + [U | 1 << m]
def with_loops(r):
    "closed systems with a->a counted: loops are free exactly at elements alone in their class"
    n = len(r); s = strip(r)
    alone = [i for i in range(n) if not any(s[i] >> j & 1 and s[j] >> i & 1 for j in range(n))]
    for k in range(1 << len(alone)):
        q = list(r)
        for t, i in enumerate(alone):
            if k >> t & 1: q[i] &= ~(1 << i)
        yield q
no = bad = 0
def J(ok, text):
    global no, bad
    no += 1; bad += not ok; print(f"J{no:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

L = {(n, l): list_all(n, l) for n in range(1, 5) for l in (True, False)}
J([len(L[n, True]) for n in range(1, 5)] == [2, 13, 171, 3994] and [len(L[n, False]) for n in range(1, 5)] == [1, 4, 29, 355],
  "numbers of closed systems on 1-4 elements: 2,13,171,3994 (a->a counted), 1,4,29,355 (not)")
J(all((c > 1) == cond_literal(r) and c >= 1 for d in L.values() for r, c in d.items()), "THEOREM by listing every independent axiom system, 1-4 elements, both conventions")
J(all((c == 1) == unique(list(r), l) for (n, l), d in L.items() for r, c in d.items()), "'unique' = 'the indispensable sentences generate', against the listing")
J(all(cond(r) == cond_literal(r) for d in L.values() for r in d) and all(cond(r) == cond_literal(r) for r in preorders(5)), "short form of the condition = its wording, 1-5 elements")
k = 0; ok = True
for r in preorders(5):
    for q in with_loops(r): k += 1; ok &= unique(q, True) != cond(q)
J(ok and k == 154303, f"THEOREM, all {k} closed systems on 5 elements, a->a counted (not covered by the first reader)")
k = 0; ok = okM = okI = True; rnd = random.Random(5)
for r in preorders(6):
    k += 1; s = strip(r); c = cond(s); ok &= unique(s, False) != c
    if not c:   # part 2: M as defined in answer.md = the indispensable sentences
        n = 6; two = {a for a in range(n) for b in range(n) if a != b and s[a] >> b & 1 and s[b] >> a & 1}
        M = [(x, y) for x, y in pairs(s) if x in two or not any(s[x] >> z & 1 and s[z] >> y & 1 for z in range(n) if z != x and z != y)]
        okM &= M == indispensable(s, False)
    elif k % 40 == 0:   # part 1, case (i): thinning in random order keeps the whole cycle
        for a in range(6):
            C = [b for b in range(6) if r[a] >> b & 1 and r[b] >> a & 1]
            if len(C) < 3 or C[0] != a: continue
            rnd.shuffle(C); H = {(C[i - 1], C[i]) for i in range(len(C))}
            T = {p for p in pairs(s) if not (p[0] in C and p[1] in C)} | H
            okI &= cl(rel(T, 6), False) == s
            for p in rnd.sample(sorted(T), len(T)):
                if cl(rel(T - {p}, 6), False) == s: T.discard(p)
            okI &= {p for p in T if p[0] in C and p[1] in C} == H
J(ok and k == 209527, f"THEOREM, all {k} closed systems on 6 elements, a->a not counted (not covered by the first reader)")
J(okM, "part 2: M (alpha, gamma) is exactly the set of indispensable sentences, all 6-element systems without the condition")
J(okI, "part 1 (i): cycle in place of a class generates R and survives every thinning tried, every 40th 6-element system: sample")
# part 1 (ii), both directions, by listing: T has outside links at one member only, whatever the thinning
ok = True; seen = 0
for r in preorders(5):
    s = strip(r)
    for a, b in I.permutations(range(5), 2):
        if not (s[a] >> b & 1 and s[b] >> a & 1) or any(s[a] >> c & 1 and s[c] >> a & 1 for c in range(5) if c not in (a, b)): continue
        for d in (0, 1):
            out = [p for p in pairs(s) if p[d] == b and p[1 - d] != a]
            if not out: continue
            T = set(pairs(s)) - set(out); seen += 1; ok &= cl(rel(T, 5), False) == s
            for p in rnd.sample(sorted(T), len(T)):
                if cl(rel(T - {p}, 5), False) == s: T.discard(p)
            ok &= any(p[d] == a and p[1 - d] != b for p in T) and not any(p[d] == b and p[1 - d] != a for p in T)
J(ok and seen > 1000, f"part 1 (ii): construction, arrows out and in, all {seen} cases on 5 elements")
c = lambda n, *ps: L[n, True][tuple(cl(rel(ps, n), True))]
J(c(2, (0, 1), (1, 0)) == 1 and c(3, (0, 1), (1, 0), (0, 2)) == 2 and c(3, (0, 1), (1, 2), (2, 0)) > 1, "page's sentence: a<->b alone has 1; a<->b, a->c has 2 without a 3-cycle; a 3-cycle has several")
print(f"{no - bad} of {no} pass")
