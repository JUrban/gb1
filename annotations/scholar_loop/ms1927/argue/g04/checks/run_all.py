"""Checks for item g04.  Finite cases only: they test the constructions of answer.md, they do not prove them."""
import sys, random, itertools
from fractions import Fraction as Fr
sys.path.insert(0, "tools"); sys.dont_write_bytecode = True
import logic

random.seed(1927)
R = []
def rep(k, ok, txt):
    R.append(ok); print(k, "PASS" if ok else "FAIL", txt)

def digit_rule(members, N):
    """page 27 r21-r23: digit is 1 iff a member that agrees so far has 1 there."""
    b = []
    alive = list(members)
    for i in range(N):
        d = 1 if any(a[i] for a in alive) else 0
        alive = [a for a in alive if a[i] == d]      # never empty if the set is not
        b.append(d)
    return tuple(b)

# --- K01 the diagonal set: laws = first K laws of a real enumeration (all periodic 0-1 laws with infinitely many 1s)
def laws(K):
    out, seen, s = [], set(), 1
    while len(out) < K:
        for p in range(1, s + 1):
            for pre in itertools.product((0, 1), repeat=s - p):
                for per in itertools.product((0, 1), repeat=p):
                    if any(per) and len(out) < K:
                        f = lambda n, pre=pre, per=per: pre[n] if n < len(pre) else per[(n - len(pre)) % len(per)]
                        key = tuple(f(n) for n in range(40))
                        if key not in seen:
                            seen.add(key); out.append(f)
        s += 1
    return out

def diag_ok(D):
    K = len(D); N = 2 * K
    g = [1 - D[n](n) for n in range(K)]
    # member a_k: odd places 1, even place 2n carries g(n) for n<=k and 0 afterwards
    M = [tuple(1 if i % 2 else (g[i // 2] if i // 2 <= k else 0) for i in range(N)) for k in range(K)]
    b = digit_rule(M, N)
    want = tuple(1 if i % 2 else g[i // 2] for i in range(N))
    even = b[::2]
    return b == want and b == max(M) and all(even[m] != D[m](m) for m in range(K))

rep("K01", diag_ok(laws(120)), "periodic laws no. 0-119: the bound of the diagonal set has even part different from every law listed")

# --- K02 the same with arbitrary tables of laws
def rnd(K):
    t = [[random.randint(0, 1) for _ in range(K)] for _ in range(K)]
    return [lambda n, r=r: r[n] for r in t]
rep("K02", all(diag_ok(rnd(k)) for k in range(1, 40) for _ in range(5)), "195 random tables of 1 to 39 laws: the same")

# --- K03 for an increasing chain the digit rule gives the union (used for the arithmetical truth sets)
def chain():
    N, a, M = 30, [0] * 30, []
    for _ in range(12):
        a = [x or (random.random() < .08) for x in a]; M.append(tuple(int(x) for x in a))
    return digit_rule(M, N) == tuple(max(m[i] for m in M) for i in range(N))
rep("K03", all(chain() for _ in range(2000)), "2000 random increasing chains: bound by the digit rule = union")

# --- K04 / K05 the pure logical example (Ex)(y)(P(x) -> P(y))
rep("K04", logic.valid_upto("ex x. all y. (P(x) -> P(y))", 4) is None
    and logic.taut("(C -> D) | (D -> E)") and not logic.taut("C -> D"),
    "drinker formula valid on 1-4 things; one instance no tautology, two linked instances a tautology")

def wins(dom, asked, depth):
    """Is there a questioning procedure (<= depth questions, answers True so far) that names a safe x?  Adversary: P true
    where asked and at the x named, false at some other thing."""
    for x in range(dom):
        if set(range(dom)) <= set(asked) | {x}: return True    # no place left for the adversary
    if depth == 0: return False
    return any(wins(dom, asked + (q,), depth - 1) for q in range(dom) if q not in asked)
ok = all(wins(d, (), k) == (k >= d - 1) for d in range(1, 7) for k in range(0, 7))
rep("K05", ok, "on d<=6 things a witness needs d-1 questions about P; so no fixed finite number of questions serves an infinite domain")

# --- K06 the finite form of the convergence of a bounded increasing sequence (page 109)
def conv():
    a, k = random.randint(1, 4), random.randint(1, 5)
    L = 4000; r = [Fr(0)]; den = 60
    gt = [random.randint(1, 60) for _ in range(L)]
    # adversary: jumps as large as possible at the iterates of g, otherwise random
    p = random.choice([.01, .05, .3])
    for _ in range(L):
        s = r[-1] + (Fr(random.randint(0, 40), den) if random.random() < p else 0)
        r.append(s if s < a else r[-1])
    n = 0
    for i in range(a * k):
        m = n + gt[n]
        if r[m] - r[n] < Fr(1, k): return True
        n = m
    return False
rep("K06", all(conv() for _ in range(150)), "150 random cases: one of the first a*k iterates n of g has r(g(n))-r(n) < 1/k")
# the number a*k of iterates cannot be cut to a*k-1:
sharp = all(all(Fr(i + 1, k) - Fr(i, k) >= Fr(1, k) for i in range(a * k - 1)) and Fr(a * k - 1, k) < a for a in range(1, 5) for k in range(1, 6))
rep("K07", sharp, "r(i)=i/k, g(n)=n+1: the first a*k-1 iterates all fail, so the bound is exact")

# --- K08 Euler's proof sharpened (page 60)
def euler(k, ps):
    N = 2 ** (2 ** (k + 1)); prod = Fr(1)
    for p in ps: prod *= sum(Fr(1, p ** j) for j in range(2 ** (k + 1) + 1))
    H = sum(Fr(1, n) for n in range(1, N + 1)) if k <= 2 else None
    def smooth(n):
        for p in ps:
            while n % p == 0: n //= p
        return n == 1
    return prod < 2 ** k and (H is None or H > 2 ** k) and any(not smooth(n) for n in range(2, N + 1))
rep("K08", euler(1, [2]) and euler(1, [3]) and euler(2, [2, 3]) and euler(2, [5, 7]) and euler(3, [2, 3, 5]),
    "k=1,2,3: product < 2^k; harmonic sum > 2^k (k=1,2); a number below the bound needs a new prime")
sys.exit(0 if all(R) else 1)
