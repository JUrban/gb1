"""Checks for answer.md (R106).  Run from the top of the folder:
/project/rocm-venv/bin/python -I -B checks/run_all.py"""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import taut

res = []


def check(name, ok, text):
    res.append(bool(ok))
    print(f"K{len(res):02d} {'PASS' if ok else 'FAIL'} {name}: {text}")


# ---- finite models, elements as bit masks: ext[y] = set of the x with El(x,y); P runs over ALL subsets
def restr1(ext, n):          # every P whose things all lie in some thing has a thing with just these elements
    have = set(ext)
    return all(p in have for a in ext for p in range(1 << n) if p & ~a == 0)


def restr2(ext, n):          # every family F of things that all lie in some thing has a union
    have = set(ext)
    for F in range(1 << n):
        if any(F & ~a == 0 for a in ext):
            u = 0
            for y in range(n):
                if F >> y & 1:
                    u |= ext[y]
            if u not in have:
                return False
    return True


def ax1b(ext, n):
    have = set(ext)
    return all((a | 1 << x) in have for a in ext for x in range(n) if not a >> x & 1)


def unrestricted(ext, n):    # every P gives a set
    return set(ext) == set(range(1 << n))


# A. the two restrictions alone
check("restrictions 1, 2 alone", restr1([0], 1) and restr2([0], 1),
      "hold in the model with one thing that has no element")

# B. each restriction is needed.  Atoms: Rr = El(r,r), Rs = El(r,s), Rf = El(r,f), f = r+(r)
check("without restriction 1", taut("~(Rr <-> ~Rr)"), "the instance x=r of Russell's set is contradictory")
check("with restriction 1", taut("(Bb <-> (Ba & ~Bb)) -> ~Ba"), "the instance x=b gives only: b is not in a")
check("without restriction 2", taut("~((Rr <-> (Rs & ~Rr)) & (Rr -> Rs) & (Rf -> Rs) & (~Rr -> Rf))"),
      "union s of all things, 1b and separation from s are contradictory (ground instances)")
check("restriction 2 and 1b both used there",
      not taut("~((Rr <-> (Rs & ~Rr)) & (Rr -> Rs) & (Rf -> Rs))")
      and not taut("~((Rr <-> (Rs & ~Rr)) & (~Rr -> Rf))"),
      "leaving out 1b, or the union, removes the contradiction of these instances")
bad = [(n, e) for n in (1, 2, 3, 4) for e in itertools.product(range(1 << n), repeat=n)
       if ax1b(e, n) and restr1(e, n)]
check("no finite model of 1b with 2)", not bad, "none among all relations on 1 to 4 things")
check("unrestricted collection", not any(unrestricted(e, n) for n in (1, 2, 3, 4)
      for e in itertools.product(range(1 << n), repeat=n)), "no model among all relations on 1 to 4 things")


# C. the numbers as things: El(x,y) iff the binary digit of y at place x is 1
def El(x, y):
    return y >> x & 1 == 1


def bits(a):
    out, i = [], 0
    while a:
        if a & 1:
            out.append(i)
        a >>= 1; i += 1
    return out


def S(xs):                   # the set with just the elements xs
    return sum(1 << x for x in set(xs))


N = 1 << 12
check("numbers: uniqueness", len({tuple(bits(a)) for a in range(N)}) == N and all(S(bits(a)) == a for a in range(N)),
      f"a is the sum of 2^x over its elements x, for a < {N}")
check("numbers: 1a", bits(0) == [], "0 is a thing, and has no element")
check("numbers: 1b", all(set(bits(a + (1 << x))) == set(bits(a)) | {x}
      for a in range(1024) for x in range(64) if not El(x, a)), "a + 2^x for x not in a; a < 1024, x < 64")


def subs(a):
    b = a
    while True:
        yield b
        if b == 0:
            return
        b = (b - 1) & a


check("numbers: 2) for every P", all(S(p) == b and b <= a for a in range(1024) for b in subs(a) for p in [bits(b)])
      and all(len(set(subs(a))) == 2 ** len(bits(a)) for a in range(1024)),
      "each of the 2^k parts of a with k elements is a number <= a; a < 1024")


def union(a):
    u = 0
    for y in bits(a):
        u |= y
    return u


check("numbers: 3)", all(set(bits(union(a))) == {x for y in bits(a) for x in bits(y)} for a in range(1 << 16)),
      "digitwise 'or' of the elements is the union; a < 65536")
ok = True
for a in range(256):
    p = S(subs(a))
    ok &= all(El(z, p) == all(El(u, a) for u in bits(z)) for z in range(1024))
check("numbers: 4)", ok, "sum of 2^b over the parts b of a is the set of all parts; a < 256, z < 1024")
ok, cnt = True, 0
for a in range(1 << 16):
    e = bits(a)
    if 0 in e or any(x & y for x, y in itertools.combinations(e, 2)):
        continue
    cnt += 1
    c = S(min(bits(x)) for x in e)
    ok &= all(len(set(bits(c)) & set(bits(x))) == 1 for x in e) and c & ~union(a) == 0
check("numbers: choice", ok and cnt > 1, f"least elements represent; all {cnt} sets of disjoint non-empty sets with a < 65536")
check("numbers: no thing has all things", all(x < a for a in range(N) for x in bits(a)),
      f"every element of a is smaller than a, so a is not in a; a < {N}")

print(f"{sum(res)} of {len(res)} checks pass")
