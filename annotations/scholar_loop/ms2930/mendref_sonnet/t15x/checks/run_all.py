"""Referee's own checks (no code of the first reader). A sentence (i,j) is bit i*n+j; a system is a bit mask.
mode B: a->a is a sentence; mode A: it is not."""
import itertools as I, time

T0 = time.time(); res = []
def J(ok, text):
    res.append(bool(ok)); print(f"J{len(res):02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def close(S, n, loops):
    """closure by Warshall; in mode A the loops are stripped at the end"""
    full = (1 << n) - 1
    row = [(S >> i * n) & full for i in range(n)]
    for k in range(n):
        for i in range(n):
            if row[i] >> k & 1: row[i] |= row[k]
    if not loops:
        for i in range(n): row[i] &= ~(1 << i)
    return sum(row[i] << i * n for i in range(n))

def bits(S):
    while S:
        b = S & -S; yield b; S ^= b

def pairs(S, n):
    return [divmod(b.bit_length() - 1, n) for b in bits(S)]

def rule(S, n, loops):
    P = set(pairs(S, n))
    while True:
        N = {(a, d) for a, b in P for c, d in P if b == c and (loops or a != d)} - P
        if not N: return sum(1 << a * n + b for a, b in P)
        P |= N

def classes(R, n):
    out = []
    for a in range(n):
        C = frozenset({a} | {b for b in range(n) if R >> a*n+b & 1 and R >> b*n+a & 1})
        if C not in out: out.append(C)
    return out

def crit(R, n):
    P = pairs(R, n)
    return any(len(C) >= 3 or len(C) == 2 and any((x in C) != (y in C) for x, y in P) for C in classes(R, n))

def essential(R, n, loops):
    return sum(b for b in bits(R) if not close(R & ~b, n, loops) & b)

def systems(U, R, n, loops):
    """all independent generating sets of R inside U (listing of all subsets of U)"""
    B = list(bits(U)); gen = set()
    for m in range(1 << len(B)):
        S = sum(B[i] for i in range(len(B)) if m >> i & 1)
        if close(S, n, loops) == R: gen.add(S)
    return [S for S in gen if all((S & ~b) not in gen for b in bits(S))]

def minimal_all(U, R, n, loops, memo):
    """all independent generating sets of R inside U, by removing superfluous sentences in every order"""
    if U in memo: return memo[U]
    out = set(); leaf = True
    for b in bits(U):
        if close(U & ~b, n, loops) == R:
            leaf = False; out |= minimal_all(U & ~b, R, n, loops, memo)
    if leaf: out = {U}
    memo[U] = out
    return out

# --- complete listing, n <= 4, both modes
ok_path = True; ok_thm = True; ok_ess = True; ok_page = [True, 0]; count = []
for loops in (True, False):
    for n in (1, 2, 3, 4):
        P = [1 << i*n+j for i in range(n) for j in range(n) if loops or i != j]
        sets = [0]
        for p in P: sets += [s | p for s in sets]
        cl = {s: close(s, n, loops) for s in sets}
        if n < 4 or not loops: ok_path &= all(rule(s, n, loops) == cl[s] for s in sets)
        else: ok_path &= all(rule(s, n, loops) == cl[s] for s in sets[::7])
        sysd = {}
        for s in sets:
            if all(cl[s & ~b] != cl[s] for b in bits(s)): sysd.setdefault(cl[s], []).append(s)
        closed = [s for s in sets if cl[s] == s]
        count.append(len(closed))
        for R in closed:
            many = len(sysd[R]) > 1
            ok_thm &= many == crit(R, n)
            ok_ess &= (not many) == (close(essential(R, n, loops), n, loops) == R)
            cyc = any(len(C) >= 2 for C in classes(R, n))
            ok_page[0] &= (not many) or cyc
            ok_page[1] += cyc and not many
J(ok_path, f"chain rule = paths, both modes, n<=4 (every 7th set for n=4 with loops)")
J(ok_thm, f"theorem, all independent systems listed, both modes, n<=4 (closed systems {count})")
J(ok_ess, "exactly one independent system iff the unavoidable sentences generate R (checked against the listing, n<=4)")
J(ok_page[0] and ok_page[1] > 0, f"page's sentence with cycles of length >=2: necessary true, sufficient false in {ok_page[1]} cases")

# --- closed systems of 5, 6, 7 elements up to renaming: classes, order between classes, loops on single classes
def compositions(n):
    if n == 0: yield (); return
    for f in range(1, n + 1):
        for r in compositions(n - f): yield (f,) + r

def posets(k):
    """down-sets as bit masks; every order has a labelling with i<j => i not above j"""
    if k == 0: yield []; return
    for D in posets(k - 1):
        for m in range(1 << (k - 1)):
            if all(D[j] & ~m == 0 for j in range(k - 1) if m >> j & 1): yield D + [m]

def closed_systems(n, loops):
    cache = {}
    for comp in compositions(n):
        k = len(comp); start = [sum(comp[:i]) for i in range(k)]
        blocks = [range(start[i], start[i] + comp[i]) for i in range(k)]
        singles = [i for i in range(k) if comp[i] == 1]
        if k not in cache: cache[k] = list(posets(k))
        for D in cache[k]:
            base = 0
            for j in range(k):
                for i in range(k):
                    if D[j] >> i & 1 or (i == j and comp[i] > 1):
                        for x in blocks[i]:
                            for y in blocks[j]:
                                if loops or x != y: base |= 1 << x*n+y
            for m in range(1 << len(singles) if loops else 1):
                yield base | sum(1 << start[c]*(n+1) for t, c in enumerate(singles) if m >> t & 1)

def M_of(R, n):
    P = set(pairs(R, n)); cl_ = {a: C for C in classes(R, n) for a in C}; M = 0; fewer = True
    btw = lambda x, y: {z for z in range(n) if z not in (x, y) and (x, z) in P and (z, y) in P}
    for x, y in P:
        if len(cl_[x]) == 2:
            if y in cl_[x] and x != y: M |= 1 << x*n+y
        elif x == y: M |= 1 << x*n+y
        else:
            B = btw(x, y)
            if not B: M |= 1 << x*n+y
            for z in B:
                fewer &= len(cl_[z]) == 1 and btw(x, z) < B and btw(z, y) < B
    return M, fewer

sizes = []; ok_thm = ok_M = ok_few = True
for loops, n in ((True, 5), (False, 5), (False, 6), (True, 6)):
        if time.time() - T0 > 30: break
        c = 0
        for R in closed_systems(n, loops):
            if time.time() - T0 > 35: break
            c += 1
            E = essential(R, n, loops); u = close(E, n, loops) == R; k = crit(R, n)
            ok_thm &= u != k
            if not k:
                M, f = M_of(R, n); ok_few &= f
                ok_M &= M == E and close(M, n, loops) == R
        else:
            sizes.append((("B" if loops else "A"), n, c))
J(ok_thm and len(sizes) >= 3 and {('B',5),('A',5),('A',6)} <= {x[:2] for x in sizes}, f"theorem on every closed system up to renaming, complete for (mode, n, systems) {sizes}")
J(ok_M, "where the condition fails, M is the set of unavoidable sentences and generates R (same systems)")
J(ok_few, "induction of part 2: z between is alone, and strictly fewer elements lie between x,z and z,y (same systems)")

# --- the lemmas of part 1, every order of thinning
def part1(n, loops):
    g1 = g2 = True; c1 = c2 = skipped = 0
    for R in closed_systems(n, loops):
        P = pairs(R, n); memo = {}
        for C in classes(R, n):
            if len(C) >= 3:
                inside = sum(1 << x*n+y for x, y in P if x in C and y in C)
                first = min(C)
                for rest in I.permutations(sorted(C - {first})):
                    cyc = (first,) + rest
                    H = sum(1 << cyc[i]*n+cyc[(i+1) % len(cyc)] for i in range(len(cyc)))
                    for T in minimal_all((R & ~inside) | H, R, n, loops, memo):
                        c1 += 1; g1 &= T & inside == H
            elif len(C) == 2 and not crit_three(R, n):
                for side in (0, 1):
                    out = lambda p, z: p[side] == z and p[1-side] not in C
                    if not any(out(p, z) for p in P for z in C): continue
                    a, b = sorted(C)
                    for keep, drop in ((a, b), (b, a)):
                        U = sum(1 << p[0]*n+p[1] for p in P if not out(p, drop))
                        g2 &= close(U, n, loops) == R
                        for T in minimal_all(U, R, n, loops, memo):
                            c2 += 1; Q = pairs(T, n)
                            g2 &= any(out(p, keep) for p in Q) and not any(out(p, drop) for p in Q)
    return g1, g2, c1, c2

def crit_three(R, n):
    return any(len(C) >= 3 for C in classes(R, n))

tot = [True, True, 0, 0]
for loops in (True, False):
    for n in (3, 4):
        g1, g2, c1, c2 = part1(n, loops)
        tot = [tot[0] and g1, tot[1] and g2, tot[2] + c1, tot[3] + c2]
J(tot[0] and tot[2] > 0, f"case (i): every independent system inside (R minus class) plus H has exactly H inside the class, n<=4, {tot[2]} systems")
J(tot[1] and tot[3] > 0, f"case (ii): R' generates R, every thinning has a link at a and none at b (both directions), n<=4, {tot[3]} systems")
print(f"{sum(res)} of {len(res)} pass  ({time.time()-T0:.0f} s)")
