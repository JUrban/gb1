"""Checks for answer.md (item g06, the numerals as a system).  Finite cases only, unless a line says otherwise."""
import itertools as it


def report(name, ok, text):
    print(f"{name} {'PASS' if ok else 'FAIL'} {text}")


num = lambda n: "1" * n
succ = lambda z: z + "1"

# K01 axioms 1)-3) of page 5 on the figures 1, 11, ... (page 21), up to 300 strokes
F = [num(n) for n in range(1, 301)]
im = [succ(z) for z in F]
ok = (len(set(im)) == len(F)                       # 3) different figures, different successors
      and "1" not in im                            # 2) the figure 1 is not obtained by appending
      and all(z in im for z in F[1:])              # 2) every other one is
      and all(succ(z)[:-1] == z for z in F))       # taking the last stroke away gives the figure back
report("K01", ok, "axioms 1)-3) read off the figures, each up to 300 strokes")

# K02 no finite stock of numerals is closed under appending: the longest member shows it
bad = 0; tested = 0
for mask in range(1, 1 << 14):
    S = {num(i + 1) for i in range(14) if mask >> i & 1}
    tested += 1
    if succ(max(S, key=len)) in S:
        bad += 1
report("K02", bad == 0, f"{tested} finite stocks of numerals, the successor of the longest member is always missing")

# K03 page 31: the given numeral is reached from 1 by n-1 detachments; no induction is used in the program
ok = True
for n in range(1, 301):
    z, have, uses = num(n), {"1"}, 0
    cur = "1"
    while cur != z:
        nxt = succ(cur)            # instance P(cur) -> P(nxt); P(cur) is in hand
        assert cur in have
        have.add(nxt); uses += 1; cur = nxt
    ok &= z in have and uses == n - 1
report("K03", ok, "P(z) by exactly n-1 detachments for z of n strokes, n <= 300")

# K04 both conditions are needed (predicates on the figures up to 10 strokes)
need1 = need2 = False; hold = True
for bits in it.product((0, 1), repeat=10):
    step = all(not bits[i] or bits[i + 1] for i in range(9))
    if bits[0] and step:
        hold &= all(bits)
    need1 |= step and not bits[9]
    need2 |= bool(bits[0]) and not bits[9]
report("K04", hold and need1 and need2, "the two conditions suffice, neither alone does (1024 predicates)")

# K05 the inserted word 'daraus': if the new figure need not arise from the numeral in question, the step proves nothing
P = {"1", "11"}                                     # 'appending 1' always done to the figure 1
weak = all(succ("1") in P for z in P)
strong = all(succ(z) in P for z in P)
report("K05", weak and not strong and "111" not in P, "without 'from it' {1, 11} meets both conditions and lacks 111")

# K06 no successor on a finite domain with axioms 1), 2) (existence), 3); without 2) or 3) there are some
ok = True; w2 = w3 = 0
for n in range(1, 8):
    for f in it.product(range(n), repeat=n):
        inj = len(set(f)) == n; omits = len(set(f)) < n
        ok &= not (inj and omits)
        w2 += inj; w3 += omits
report("K06", ok and w2 > 0 and w3 > 0, "all maps on 1 to 7 things: none is one-to-one and omits a thing; each condition alone can be met")

# K07 pages 31-32: the interchanges bring b_1, b_2, ... to their places, stock of numerals unchanged, at most k-1 interchanges
ok = True
for k in range(1, 7):
    for b in it.permutations(range(k)):
        a = list(range(k)); stock = len(a); c = 0
        for i in range(k):
            j = a.index(b[i])
            if j != i:
                ok &= j > i                         # an earlier place is never touched again
                a[i], a[j] = a[j], a[i]; c += 1
            ok &= len(a) == stock and len(set(a)) == stock
        ok &= tuple(a) == b and c <= k - 1
report("K07", ok, "the renumbering of page 32 for all arrangements of 1 to 6 things")

# K08 an arrangement with one more place than the things counted repeats a thing (what S10 takes from K07)
ok = all(len(set(s)) < k + 1 for k in range(1, 7) for s in it.product(range(k), repeat=k + 1))
report("K08", ok, "k+1 places filled from k things always repeat one, k <= 6")

# K09 magnitudes (page 9, axioms 1)-3)): no finite domain up to 3 has an associative + with a+b never equal to a
found = 0
for n in (1, 2, 3):
    R = range(n)
    for t in it.product(R, repeat=n * n):
        ad = lambda x, y: t[x * n + y]
        if any(ad(x, y) == x for x in R for y in R):
            continue
        if all(ad(ad(x, y), z) == ad(x, ad(y, z)) for x in R for y in R for z in R):
            found += 1
one = 0                                             # without associativity there are such tables
for t in it.product(range(2), repeat=4):
    one += all(t[x * 2 + y] != x for x in range(2) for y in range(2))
report("K09", found == 0 and one > 0, "no finite table up to 3 things; without the associative law there is one on 2")

# K10 the alternative of pages 21-22 on two growing stages (a modern reading of 'new principle')
# stage 0 has the numeral 1, stage 1 has 1 and 11; P true of 11 only, decided wherever the thing is present
D = [{"1"}, {"1", "11"}]; T = {"11"}
ex = lambda s: any(z in T for z in D[s])
none = lambda s: all(z not in T for r in range(s, 2) for z in D[r])
fixed = all(any(z in Q for z in D[1]) or all(z not in Q for z in D[1])
            for Q in (set(), {"1"}, {"11"}, {"1", "11"}))
report("K10", not ex(0) and not none(0) and ex(1) and fixed,
       "at the first stage neither side of the alternative is secured; on a fixed domain one always is")

# K11 the map x -> x+e (S16): over ALL associative commutative tables on 1-3 things with 'one of two different things is
#     the other plus something' (p013 no. 3, p009 no. 4), every failure of 'one-to-one' or of 'omits e' breaks 'x+y is not x'
#     at the very place the proof names
ok = True; seen = fails = 0
for n in (1, 2, 3):
    R = range(n)
    for t in it.product(R, repeat=n * n):
        ad = lambda x, y: t[x * n + y]
        if any(ad(x, y) != ad(y, x) for x in R for y in R):
            continue
        if any(ad(ad(x, y), z) != ad(x, ad(y, z)) for x in R for y in R for z in R):
            continue
        if any(x != y and not any(ad(y, c) == x or ad(x, c) == y for c in R) for x in R for y in R):
            continue
        seen += 1
        for e in R:
            for m in R:
                if ad(m, e) == e:                       # e not omitted: then e+m = e
                    fails += 1; ok &= ad(e, m) == e
                for x in R:
                    p = ad(m, x)                        # p = m+x, different from m
                    if p != m and ad(p, e) == ad(m, e):  # not one-to-one: then (m+e)+x = m+e
                        fails += 1; ok &= ad(ad(m, e), x) == ad(m, e)
report("K11", ok and seen > 0 and fails > 0, f"{seen} tables, {fails} failures of the map, each breaks 'x+y is not x' where the proof says")

# K12 a thing must exist: the empty system meets no. 1-4 of p. 9 and no. 1-3 of p. 13, but not 'there is a unit' (p. 13 no. 4)
def ax(n, t):
    R = range(n); ad = lambda x, y: t[x * n + y]
    return (all(ad(x, y) == ad(y, x) for x in R for y in R)
            and all(ad(ad(x, y), z) == ad(x, ad(y, z)) for x in R for y in R for z in R)
            and all(ad(x, y) != x for x in R for y in R)
            and all(x == y or any(ad(y, c) == x or ad(x, c) == y for c in R) for x in R for y in R))
empty = ax(0, ()); unit = any(True for _ in range(0))
some = sum(ax(n, t) for n in (1, 2, 3) for t in it.product(range(n), repeat=n * n))
report("K12", empty and not unit and some == 0, "the empty system meets the axioms without a unit; no table on 1-3 things does")

# K13 the k+1 things of S16 in a true case: positive fractions, E = 1; any k of them give k+1 different ones, E first
from fractions import Fraction as Fr
Q = sorted({Fr(p, q) for p in range(1, 6) for q in range(1, 4)})
ok = True; c = 0
for k in range(1, 5):
    for s in it.combinations(Q, k):
        ok &= len({Fr(1), *(x + 1 for x in s)}) == k + 1; c += 1
report("K13", ok, f"{c} finite sets of positive fractions, E and the a+E are always one more")
