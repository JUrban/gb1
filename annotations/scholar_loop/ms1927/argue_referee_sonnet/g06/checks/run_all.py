"""Referee's own checks for g06. Finite cases only; independent of the first reader's code."""
import itertools as it


def report(name, ok, text):
    print(f"{name} {'PASS' if ok else 'FAIL'} {text}")


def mag(n, t):
    """Magnitude axioms of page 9, nos. 1-4, on range(n) with the n*n table t."""
    R = range(n)
    a = lambda x, y: t[x * n + y]
    assoc = all(a(a(x, y), z) == a(x, a(y, z)) for x in R for y in R for z in R)
    comm = all(a(x, y) == a(y, x) for x in R for y in R)
    ax3 = all(a(x, y) != x for x in R for y in R)
    ax4 = all(x == y or any(a(y, c) == x or a(x, c) == y for c in R) for x in R for y in R)
    return assoc and comm and ax3 and ax4


# J01 the empty system satisfies axioms 1-4 (all vacuous): S16 needs one magnitude to exist
report("J01", mag(0, ()), "the empty system satisfies magnitude axioms 1-4, so 'infinite' needs a magnitude to exist")

# J02 with at least one thing: no commutative table on 1..4 with associativity and a+b != a (axiom 4 not even used)
found = 0
for n in (1, 2, 3, 4):
    pairs = [(i, j) for i in range(n) for j in range(i, n)]
    for vals in it.product(range(n), repeat=len(pairs)):
        t = [0] * (n * n)
        for (i, j), v in zip(pairs, vals):
            if v == i or v == j:
                break
            t[i * n + j] = t[j * n + i] = v
        else:
            if all(t[t[x * n + y] * n + z] == t[x * n + t[y * n + z]]
                   for x in range(n) for y in range(n) for z in range(n)):
                found += 1
report("J02", found == 0, "no commutative associative table on 1-4 things with a+b never a (axioms 1-3 alone)")

# J03 page 5 as a relation on 1..4 things: all five parts together have no model; dropping
#     one part and see which parts are needed for that
def parts(n, rel):
    R = range(n)
    succ = [[y for y in R if (x, y) in rel] for x in R]
    p = {}
    p["1e"] = all(len(s) >= 1 for s in succ)
    p["1u"] = all(len(s) <= 1 for s in succ)
    free = [y for y in R if all((x, y) not in rel for x in R)]
    p["2e"] = len(free) >= 1
    p["3"] = all(u != v for x in R for y in R if x != y for u in succ[x] for v in succ[y])
    return p


seen = {k: False for k in ("1e", "1u", "2e", "3")}
full = 0
for n in (1, 2, 3, 4):
    cells = [(x, y) for x in range(n) for y in range(n)]
    for bits in range(1 << len(cells)):
        rel = {c for i, c in enumerate(cells) if bits >> i & 1}
        p = parts(n, rel)
        bad = [k for k, v in p.items() if not v]
        if not bad:
            full += 1
        elif len(bad) == 1:
            seen[bad[0]] = True
report("J03", full == 0 and seen["1e"] and seen["2e"] and seen["3"] and not seen["1u"],
       f"successor relation on 1-4 things: no model of 1,2(existence),3; existence, a non-successor and axiom 3 are each needed, uniqueness of the successor is not")

# J04 the interchange of pages 31-32 when the second series b has its own length m (not assumed equal to k)
ok = True
for k in range(1, 7):
    for m in range(1, 8):
        for b in it.product(range(k), repeat=m):
            if len(set(b)) != m:          # b lists distinct things
                continue
            at = list(range(k))           # at[i] = thing with number i+1
            for i in range(m):
                j = at.index(b[i])
                at[i], at[j] = at[j], at[i]
            exhausts = set(b) == set(range(k))
            ok &= tuple(at[:m]) == b and m <= k and (exhausts == (m == k))
report("J04", ok, "the second series cannot be longer than k and is shorter only if it omits a thing (both cases), k <= 6")
