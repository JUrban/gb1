"""Referee's checks, page 31 r13-r16 (sharp cycle theorem).  Own code; nothing taken from proof/checks.
A system on n elements is a tuple of n bitmask rows: bit y of row x = the sentence x->y.  Loops a->a are counted
unless said otherwise."""
import itertools as I

def closed(R):
    return all(not (R[x] >> y & 1) or R[y] | R[x] == R[x] for x in range(len(R)) for y in range(len(R)))
def reach(R, x):
    "all y with a path of at least one step from x"
    seen, todo = 0, R[x]
    while todo:
        seen |= todo; new = 0; y = 0
        while todo:
            if todo & 1: new |= R[y]
            todo >>= 1; y += 1
        todo = new & ~seen
    return seen
def clo(R): return tuple(reach(R, x) for x in range(len(R)))
def rule(R):
    "closure by applying a->b, b->c / a->c until nothing new comes"
    S = {(x, y) for x in range(len(R)) for y in range(len(R)) if R[x] >> y & 1}
    while True:
        N = {(a, d) for a, b in S for c, d in S if b == c} - S
        if not N: break
        S |= N
    return tuple(sum(1 << y for y in range(len(R)) if (x, y) in S) for x in range(len(R)))
def drop(R, x, y): return R[:x] + (R[x] & ~(1 << y),) + R[x + 1:]
def sents(R): return [(x, y) for x in range(len(R)) for y in range(len(R)) if R[x] >> y & 1]
def noloops(R): return tuple(r & ~(1 << x) for x, r in enumerate(R))
def cond(R):
    "(i) a cycle of three or more, or (ii) a two-cycle with a further element joined; word for word, on a closed R"
    n = len(R); h = lambda x, y: R[x] >> y & 1
    for a, b in I.permutations(range(n), 2):
        if h(a, b) and h(b, a):
            for c in range(n):
                if c != a and c != b and (h(a, c) or h(b, c) or h(c, a) or h(c, b)): return True
    return False                       # a cycle of three or more in a closed R gives such a, b, c, see J02
def longcycle(R):
    n = len(R)
    return any(all(R[t[i]] >> t[(i + 1) % k] & 1 for i in range(k)) for k in range(3, n + 1) for t in I.permutations(range(n), k))
def needed(R, loops=True):
    "sentences missing from what the others give: they lie in every axiom system"
    return tuple(sum(1 << y for y in range(len(R)) if R[x] >> y & 1 and (loops or x != y)
                     and not reach(drop(R, x, y), x) >> y & 1) for x in range(len(R)))
def unique(R, loops=True):
    "exactly one independent axiom system <=> the needed sentences generate R (finite R)"
    c = clo(needed(R, loops))
    return c == R if loops else noloops(c) == noloops(R)
def extend(L):
    "all closed systems on n+1 elements from those on n"
    out = []
    for R in L:
        n = len(R); N = 1 << n
        for inn in range(N):
            # x->new for x in inn must be passed back along R
            if any(R[x] & inn and not inn >> x & 1 for x in range(n)): continue
            for last in range(2 * N):
                S = tuple(R[x] | (N if inn >> x & 1 else 0) for x in range(n)) + (last,)
                if closed(S): out.append(S)
    return out

no = bad = 0
def J(ok, text):
    global no, bad
    no += 1; bad += not ok
    print(f"J{no:02d} {'PASS' if ok else 'FAIL'} {text}")

L = {1: [(0,), (1,)]}
for n in (2, 3, 4, 5): L[n] = extend(L[n - 1])
J([len(L[n]) for n in range(1, 6)] == [2, 13, 171, 3994, 154303], f"closed systems on 1..5 elements, a->a counted: {[len(L[n]) for n in range(1, 6)]} (the known numbers of transitive relations)")
J(all(cond(R) for n in (3, 4, 5) for R in L[n] if longcycle(R)), "a cycle of three or more in a closed system contains a two-cycle with a further element joined (so (i) implies (ii))")

# complete listing of the independent axiom systems on up to 4 elements, by the rule itself on 3, by paths on 4
ok = True
for n in (1, 2, 3, 4):
    count = {}
    for S in I.product(range(1 << n), repeat=n):
        if any(reach(drop(S, x, y), x) >> y & 1 for x, y in sents(S)): continue
        c = clo(S)
        if n < 4 and c != rule(S): ok = False
        count[c] = count.get(c, 0) + 1
    ok &= set(count) == set(L[n]) and all((count[R] > 1) == cond(R) and (count[R] == 1) == unique(R) for R in L[n])
J(ok, "THEOREM by listing every independent axiom system, 1 to 4 elements, a->a counted; the uniqueness test used below agrees")
J(all(unique(R) != cond(R) for R in L[5]), f"THEOREM on all {len(L[5])} closed systems on 5 elements, a->a counted (the first reader has 5 elements only without a->a)")
J(all(unique(R, False) != cond(R) for n in (2, 3, 4, 5) for R in {noloops(clo(R)): R for R in L[n]}.values()), "THEOREM on up to 5 elements, a->a not counted")

# part 1, case (i)
def classes(R):
    n = len(R); return {frozenset([a] + [b for b in range(n) if R[a] >> b & 1 and R[b] >> a & 1]) for a in range(n)}
ok = True; cnt = 0
for n in (3, 4, 5):
    for R in L[n]:
        for C in classes(R):
            if len(C) < 3: continue
            C = sorted(C); mask = sum(1 << c for c in C)
            for p in I.permutations(C[1:]):
                t = [C[0], *p]; cnt += 1
                S = tuple((r & ~mask) | (1 << t[(t.index(x) + 1) % len(t)]) if x in t else r for x, r in enumerate(R))
                ok &= clo(S) == R and all(not reach(drop(S, x, t[(i + 1) % len(t)]), x) >> t[(i + 1) % len(t)] & 1 for i, x in enumerate(t))
J(ok, f"case (i), every cyclic order H of every class of 3 to 5 in every closed system on up to 5 elements ({cnt} cases): generates R, no sentence of H can go")
G = (0b1010, 0b0100, 0b1000, 0b0001)   # 0->1, 1->2, 2->3, 3->0 and 0->3
one = any(G[0] >> z & 1 and G[z] >> 3 & 1 for z in range(4))
J(not one and reach(drop(G, 0, 3), 0) >> 3 & 1 == 1, "the REASON given in case (i) is not enough: in 0->1,1->2,2->3,3->0,0->3 the last comes from no two of the others in one step, yet is derivable from them")
J(all(sum(1 for y in range(m) if (i + 1) % m == y) == 1 and reach(tuple(0 if x == i else 1 << (x + 1) % m for x in range(m)), i) == 0
      for m in range(3, 13) for i in range(m)), "the repair: without c_i->c_(i+1) the cycle H has no sentence beginning with c_i, so no path from it (m = 3..12)")

# part 2
def between(R, x, y): return [z for z in range(len(R)) if z not in (x, y) and R[x] >> z & 1 and R[z] >> y & 1]
okM = okI = True
for n in (1, 2, 3, 4, 5):
    for R in L[n]:
        if cond(R): continue
        M = [0] * n
        for x, y in sents(R):
            two = [b for b in range(n) if b != x and R[x] >> b & 1 and R[b] >> x & 1]
            if two: inM = x != y                       # alpha
            elif x == y: inM = True                    # beta
            else:                                      # gamma
                B = between(R, x, y); inM = not B
                okI &= all(set(between(R, x, z)) < set(B) and set(between(R, z, y)) < set(B) for z in B)
            if inM: M[x] |= 1 << y
        okM &= tuple(M) == needed(R) and clo(tuple(M)) == R
J(okM, "part 2: where the condition fails, M is exactly the set of indispensable sentences and generates R (all, up to 5 elements)")
J(okI, "part 2, induction: strictly fewer elements between x,z and between z,y than between x,y (all, up to 5 elements)")

# the page's own sentence
J(unique((3, 3)) and not unique((7, 7, 0)) and not longcycle((7, 7, 0)), "page's sentence: a<->b alone has one system (sufficient half fails for n=2); a<->b, a->c has several without a cycle of three")
print(f"{no - bad} of {no} pass")
