"""Referee's own checks for g04 (independent of proof/checks except J10, which re-runs K06's sampler)."""
import random, itertools, ast, os
from fractions import Fraction as F
random.seed(7)
HERE = os.path.dirname(os.path.abspath(__file__))
def rep(k, ok, t):
    print(k, "PASS" if ok else "FAIL", t)

def val(pre, per):
    """exact value of 0.pre(per) in base 2, places from 1"""
    v = sum(F(d, 2 ** (i + 1)) for i, d in enumerate(pre))
    w = sum(F(d, 2 ** (i + 1)) for i, d in enumerate(per))
    return v + w / (1 - F(1, 2 ** len(per))) / 2 ** len(pre)

# J01 diagonal set with places from 1: a_k increase, stay below b, b-a_k -> 0, so b is the upper bound
def j01():
    for K in range(2, 25):
        D = [[random.randint(0, 1) for _ in range(K)] for _ in range(K)]
        g = [1 - D[n][n] for n in range(K)]
        a = [val([x for n in range(k + 1) for x in (1, g[n])], [1, 0]) for k in range(K)]
        b = val([x for n in range(K) for x in (1, g[n])], [1, 0])
        if not all(a[k] <= a[k + 1] <= b and b - a[k] <= F(1, 4 ** (k + 1)) for k in range(K - 1)):
            return False
    return True
rep("J01", j01(), "diagonal set, exact values: increasing, below b, distance <= 4^-(k+1); b is the bound")

# J02 assumption (iii) is not needed: ANY b with infinitely many 1s is the bound of periodic fractions below it
def j02():
    for _ in range(300):
        b = [random.randint(0, 1) for _ in range(60)]
        pre, per = b, [1, 1, 0]
        B = val(pre, per); full = pre + per * 40
        prev = 0
        for k in range(1, 40):
            j = next(i for i in range(k, len(full)) if full[i] == 1)   # a later 1 of b
            a = val(full[:k] + [0] * (j - k + 1), [0, 1])
            if not (a < B and B - a <= F(1, 2 ** k)):
                return False
    return True
rep("J02", j02(), "b_1..b_k, zeros past the next 1 of b, then periodic 01: below b, within 2^-k; so Cantor + (ii) suffice")

# J03 (iii) read for dyadic fractions (infinitely many 1s): the even part of a periodic one can be all zero
d = [1, 0] * 20
rep("J03", val([], [1, 0]) == F(2, 3) and set(d[1::2]) == {0}, "law 101010.. has even part 000..: (iii) needs laws as 0/1 functions, not dyadic fractions")

# J04 K07's example r(i)=i/k breaks the hypothesis r<a; the capped one keeps it and is sharp
def j04():
    out = True
    for a in range(1, 5):
        for k in range(1, 6):
            bad = F(a * k + 1, k) >= a
            r = lambda i: F(min(i, a * k - 1), k)
            fails = all(r(i + 1) - r(i) >= F(1, k) for i in range(a * k - 1))
            out &= bad and fails and all(r(i) < a for i in range(3 * a * k))
    return out
rep("J04", j04(), "K07 uses an unbounded r; r(i)=min(i,ak-1)/k is inside the hypothesis and shows ak-1 iterates do not suffice")

# J05 the recast convergence statement, exhaustively on small cases
def j05():
    for a, k in [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (3, 1)]:
        m = a * k; L = 2 * m + 1
        for r in itertools.combinations_with_replacement(range(m), L):    # values times k, r<a
            for steps in itertools.product(range(3), repeat=L):
                n, hit = 0, False
                for _ in range(m):
                    nx = n + steps[n] if n < L else n
                    nx = min(nx, L - 1)
                    if r[nx] - r[n] < 1: hit = True; break
                    n = nx
                if not hit: return False
    return True
rep("J05", j05(), "all nondecreasing r and step functions g(n)-n in {0,1,2} for ak<=3: an iterate with small increase exists")

# J06 witness for P(x)->all y P(y): adaptive questioning, with both answers, on small domains
def wins(d, worlds, asked, depth):
    for x in range(d):
        if all((not w[x]) or all(w) for w in worlds): return True
    if depth == 0: return False
    for q in range(d):
        if q not in asked and all(wins(d, [w for w in worlds if w[q] == v] or [], asked | {q}, depth - 1)
                                  for v in (0, 1) if any(w[q] == v for w in worlds)):
            return True
    return False
rep("J06", all(wins(d, list(itertools.product((0, 1), repeat=d)), frozenset(), q) == (q >= d - 1)
               for d in range(1, 6) for q in range(6)), "d<=5: a safe x can be named iff d-1 adaptive questions are allowed")

# J07 the two linked instances are a tautology, no single instance is
two = all((not c or y) or (not y or z) for c, y, z in itertools.product((0, 1), repeat=3))
one = all((not c or y) for c, y in itertools.product((0, 1), repeat=2))
rep("J07", two and not one, "(Pc->Py) v (Py->Pz) tautology; Pc->Py not")

# J08 Euler made finite, any k distinct small primes, k<=3, by direct search
def smooth(n, ps):
    for p in ps:
        while n % p == 0: n //= p
    return n == 1
def j08():
    pr = [2, 3, 5, 7, 11, 13]
    for k in (1, 2, 3):
        N = 2 ** (2 ** (k + 1))
        for ps in itertools.combinations(pr, k):
            if all(smooth(n, ps) for n in range(2, N + 1)): return False
    return sum(1 / n for n in range(1, 2 ** 16 + 1)) > 8
rep("J08", j08(), "all k-sets of primes <=13, k<=3: some n<=2^(2^(k+1)) escapes; H(2^16)>8 (k=3, not in K08)")

# J09 sequence given by one law: digit rule = max over prefixes (no recursion on earlier digits needed)
def j09():
    for _ in range(2000):
        L = 7
        M = [tuple(random.randint(0, 1) for _ in range(L)) for _ in range(random.randint(1, 8))]
        b, alive = [], M
        for i in range(L):
            x = max(m[i] for m in alive); alive = [m for m in alive if m[i] == x]; b.append(x)
        if any(tuple(b[:n]) != max(m[:n] for m in M) for n in range(L + 1)): return False
    return True
rep("J09", j09(), "bound of a listed set: first n digits = largest first-n-segment of a member")

# J10 can K06 fail? re-run its sampler with the bound a*k replaced by a single iterate
src = open(os.path.join(HERE, "..", "proof", "checks", "run_all.py")).read()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "conv")
code = ast.get_source_segment(src, fn).replace("range(a * k)", "range(1)")
ns = {"random": random.Random(1927), "Fr": F}
exec(code, ns)
res = [ns["conv"]() for _ in range(150)]
print("J10", "PASS" if sum(res) > 75 else "FAIL", "K06 with ONE iterate instead of ak still succeeds in %d of 150 samples (weak test)" % sum(res))
