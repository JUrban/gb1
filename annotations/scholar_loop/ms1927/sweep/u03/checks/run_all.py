"""Checks for R026 (page 11, r19).  R030 is a definition; no program check is relied on for it."""
import itertools
from fractions import Fraction as F

def report(k, ok, text):
    print(f"{k} {'PASS' if ok else 'FAIL'} {text}")

# ---- model A: recursion equations only, no induction.
# numbers: (0,n), n>=1, the numerals; (1,k), k>=0, a second chain from z=(1,0), z not 1 and not a successor
ONE, Z = (0, 1), (1, 0)
def succ(x): return (x[0], x[1] + 1)
def add(x, y):                      # x+1=x', x+y'=(x+y)'; x+z := z
    if y[0] == 0:
        for _ in range(y[1]): x = succ(x)
        return x
    return (1, y[1])
def mul(x, y):                      # x.1=x, x.y'=x.y+x; x.z := z
    r, n = (x, y[1] - 1) if y[0] == 0 else (Z, y[1])
    for _ in range(n): r = add(r, x)
    return r
def act(x, a):                      # x.a for a magnitude a>0; z.a := a*a, z^(k).a = a*a + k*a
    return x[1] * a if x[0] == 0 else a * a + x[1] * a

NUMS = [(0, n) for n in range(1, 7)] + [(1, k) for k in range(6)]
MAGS = [F(1), F(2), F(1, 3), F(7, 5), F(3)]
succ_ax = all(succ(x) != ONE for x in NUMS) and len({succ(x) for x in NUMS}) == len(NUMS)
rec_num = all(add(x, ONE) == succ(x) and add(x, succ(y)) == succ(add(x, y))
              and mul(x, ONE) == x and mul(x, succ(y)) == add(mul(x, y), x) for x in NUMS for y in NUMS)
rec_mag = all(act(ONE, a) == a and act(succ(x), a) == act(x, a) + a and act(x, a) > 0 for x in NUMS for a in MAGS)
report("K01", succ_ax and rec_num and rec_mag,
       "model A keeps 1 no successor, successor one-to-one, recursion for +, . and multiples, values positive (sample)")

a, b = F(1), F(1)
f1 = act(ONE, a) + act(Z, a) != act(add(ONE, Z), a)
f2 = act(Z, a + b) != act(Z, a) + act(Z, b)
two = (0, 2)
f3 = act(Z, act(two, a)) != act(mul(Z, two), a)
report("K02", f1 and f2 and f3,
       f"model A: 1) fails ({act(ONE,a)+act(Z,a)} vs {act(add(ONE,Z),a)}), 2) fails ({act(Z,a+b)} vs "
       f"{act(Z,a)+act(Z,b)}), p(qa)=(pq)a fails ({act(Z,act(two,a))} vs {act(mul(Z,two),a)})")

# ---- model B: figures, addition = writing one after the other (associative, not commutative), p.w = w written p times
words = ["".join(t) for n in (1, 2, 3) for t in itertools.product("ab", repeat=n)]
P = range(1, 7)
e1 = all(w * p + w * q == w * (p + q) for w in words for p in P for q in P)
e3 = all((w * q) * p == w * (p * q) for w in words for p in P for q in P)
e2 = all((u + v) * 2 == u * 2 + v * 2 for u in words for v in words)
report("K03", e1 and e3 and not e2 and "ab" * 2 != "aa" + "bb",
       "figures of two signs: 1) and p(qa)=(pq)a hold (p,q<=6), 2) fails at p=2: abab vs aabb")

# ---- how many exchanges of two adjacent blocks turn (ab)^p into a^p b^p
def moves(w):
    n = len(w)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n + 1):
                yield w[:i] + w[j:k] + w[i:j] + w[k:]
def changes(w): return sum(x != y for x, y in zip(w, w[1:]))
def distance(s, t):
    seen, front, d = {s}, [s], 0
    while t not in seen:
        new = []
        for w in front:
            for v in moves(w):
                if v not in seen:
                    seen.add(v); new.append(v)
        front, d = new, d + 1
    return d
drop = max(changes(w) - changes(v) for n in range(2, 11)
           for w in map("".join, itertools.product("ab", repeat=n)) for v in moves(w))
report("K04", drop <= 3, f"one exchange removes at most {drop} changes of sign (all words of length <=10)")
ds = {p: distance("ab" * p, "a" * p + "b" * p) for p in range(1, 7)}
report("K05", all(ds[p] >= -(-(2 * p - 2) // 3) for p in ds) and ds[6] > ds[2],
       f"exchanges needed for p=1..6: {[ds[p] for p in ds]}, never below (2p-2)/3")
