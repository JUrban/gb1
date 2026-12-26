"""Referee's own checks, page 31 r13-r16.  A system on n elements is an int: bit n*a+b = sentence a->b."""
import itertools as I, random
k = 0
def J(ok, t):
    global k; k += 1; print(f"J{k:02d} {'PASS' if ok else 'FAIL'} {t}")
def rows(s, n): return [s >> n*a & (1 << n)-1 for a in range(n)]
def pack(r, n): return sum(x << n*a for a, x in enumerate(r))
def clo(s, n):                      # Warshall
    r = rows(s, n)
    for z in range(n):
        for a in range(n):
            if r[a] >> z & 1: r[a] |= r[z]
    return pack(r, n)
def noloop(s, n): return s & ~sum(1 << (n+1)*a for a in range(n))
def bits(s):
    while s: b = s & -s; yield b; s ^= b
def e(n, *ps): return sum(1 << n*a+b for a, b in ps)
def cond(R, n):                     # (i) closed walk type cycle of >=3 elements, (ii) literally
    r = rows(R, n); h = lambda a, b: r[a] >> b & 1
    for a, b, c in I.permutations(range(n), 3):
        if h(a, b) and h(b, c) and h(c, a): return True          # in a closed system a k-cycle, k>=3, gives this
        if h(a, b) and h(b, a) and (h(a, c) or h(c, a) or h(b, c) or h(c, b)): return True
    return False
def listing(n, loops):
    f = (lambda s: clo(s, n)) if loops else (lambda s: noloop(clo(s, n), n))
    dom = [s for s in range(1 << n*n) if loops or noloop(s, n) == s]
    C = {s: f(s) for s in dom}; ind = {}
    for s in dom:
        if all(C[s ^ b] != C[s] for b in bits(s)): ind.setdefault(C[s], []).append(s)
    return C, ind
C, ind = listing(4, True)
J(len(ind) == 3994 and all((len(v) > 1) == cond(R, 4) for R, v in ind.items()), "theorem, all 3994 closed systems on 4 elements, a->a counted, by definition")
D, jnd = listing(4, False)
J(all((len(v) > 1) == cond(R, 4) for R, v in jnd.items()), f"theorem, all {len(jnd)} closed systems on 4 elements, a->a not counted")
def needed(R, n):                   # sentences without which R is not generated
    r = rows(R, n); m = 0
    for a in range(n):
        for b in range(n):
            if r[a] >> b & 1 and not any(z != a and z != b and r[a] >> z & 1 and r[z] >> b & 1 for z in range(n)): m |= 1 << n*a+b
    return m
J(all(needed(R, 4) == sum(b for b in bits(R) if C[R ^ b] != R) and (len(v) == 1) == (C[needed(R, 4)] == R) for R, v in ind.items()),
  "exactly one independent system iff the indispensable sentences generate R (4 elements, against the listing)")
def extend(n):                      # transitive relations on n elements from those on n-1
    old = [()] if n == 1 else extend(n-1)
    out = []; m = n-1
    for r in old:
        co = [sum(1 << a for a in range(m) if r[a] >> b & 1) for b in range(m)]
        Ins = [s for s in range(1 << m) if all(co[b] & ~s == 0 for b in range(m) if s >> b & 1)]
        Outs = [s for s in range(1 << m) if all(r[b] & ~s == 0 for b in range(m) if s >> b & 1)]
        for i in Ins:
            common = (1 << m)-1
            for a in range(m):
                if i >> a & 1: common &= r[a]
            for o in Outs:
                if o & ~common: continue
                for l in ((1,) if i & o else (0, 1)):
                    out.append(tuple(r[a] | (i >> a & 1) << m for a in range(m)) + (o | l << m,))
    return out
T5 = [pack(r, 5) for r in extend(5)]
J(len(set(T5)) == 154303 and all((clo(needed(R, 5), 5) != R) == cond(R, 5) for R in T5), "theorem, all 154303 closed systems on 5 elements, a->a counted (indispensable sentences)")
# case (ii) as written: drop the one sentence b->c, thin
def thin(s, n, order=None):
    R = clo(s, n)
    for b in order or list(bits(s)):
        if s & b and clo(s ^ b, n) == R: s ^= b
    return s
R = clo(e(4, (0, 1), (1, 0), (0, 2), (2, 3)), 4)
A = {s for s in ind[R] if not s & e(4, (1, 3))}; B = {s for s in ind[R] if not s & e(4, (0, 3))}
J(not any(s & e(4, (0, 3)) for s in A), "STEP REFUTED: a<->b, a->d->c: no thinning of R without b->c contains a->c")
J(A == B and thin(R ^ e(4, (1, 3)), 4) == thin(R ^ e(4, (0, 3)), 4), "STEP REFUTED: there T and T' range over the same systems, and one thinning order gives T = T'")
R2 = clo(e(4, (0, 1), (1, 0), (2, 3), (3, 2), (0, 2)), 4)
def bad(R, a, b, c): return any(not s & e(4, (b, c)) and not s & e(4, (a, c)) for s in ind[R])
J(bad(R2, 0, 1, 2) and bad(R2, 0, 1, 3), "a<->b, a->c, c<->d: the step fails for each choice of c, so 'nothing between' does not mend it")
def two(R, n):                      # 2-classes with outgoing links, classes of 3 absent
    r = rows(R, n)
    if any(r[a] >> b & r[b] >> c & r[c] >> a & 1 for a, b, c in I.permutations(range(n), 3)): return
    for a in range(n):
        for b in range(n):
            if a != b and r[a] >> b & r[b] >> a & 1 and r[a] & ~(1 << a | 1 << b): yield a, b, r[b] & ~(1 << a | 1 << b)
cnt = 0; ok = True
for R, v in ind.items():
    for a, b, o in two(R, 4):
        cnt += 1; S = R & ~(o << 4*b)
        t = [s for s in v if s & ~S == 0]
        ok &= C[S] == R and bool(t) and all(s & o << 4*a and not s & o << 4*b for s in t)
J(ok and cnt > 0, f"MENDED step: drop all b->x, x outside; every thinning has some a->x and no b->x ({cnt} cases, 4 elements)")
rnd = random.Random(5); cnt = 0; ok = True
for R in T5:
    for a, b, o in two(R, 5):
        cnt += 1; S = R & ~(o << 5*b); q = list(bits(S)); rnd.shuffle(q); s = thin(S, 5, q)
        ok &= clo(s, 5) == R and bool(s & o << 5*a) and not s & o << 5*b
        if cnt >= 20000: break
    if cnt >= 20000: break
J(ok, f"mended step, one random thinning each, first {cnt} cases on 5 elements (sample)")
ok = True; cnt = 0
for R, v in ind.items():
    r = rows(R, 4)
    for m in (3, 4):
        for c in I.permutations(range(4), m):
            if all(r[c[i]] >> c[(i+1) % m] & 1 for i in range(m)):
                cl = {x for x in range(4) if r[c[0]] >> x & r[x] >> c[0] & 1}
                if len(cl) != m: continue
                cnt += 1; ins = e(4, *I.product(cl, cl)); H = e(4, *((c[i], c[(i+1) % m]) for i in range(m)))
                S = R & ~ins | H
                ok &= C[S] == R and all(s & ins == H for s in v if s & ~S == 0)
J(ok and cnt > 0, f"case (i): every thinning keeps exactly H inside the class ({cnt} cases, 4 elements)")
J(len(ind[clo(e(4, (0, 1), (1, 0)), 4)]) == 1 and len(ind[clo(e(4, (0, 1), (1, 0), (0, 2)), 4)]) == 2, "page's sentence: isolated 2-cycle has one system; a<->b, a->c has two without a 3-cycle")
