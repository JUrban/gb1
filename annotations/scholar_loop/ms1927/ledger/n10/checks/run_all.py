r"""Ledger checks for pages 058-061.   python -I -B checks/run_all.py
Numerals are strings of 1s where the page speaks of figures; a+b = appending, a.b = every 1 of b replaced by a
(definitions of page 057).  Bounds are stated in every output line: a PASS over a range is evidence, not a proof."""
import itertools, math
from fractions import Fraction as F
R = range
def num(n): return "1" * n
def add(a, b): return a + b
def mul(a, b): return "".join(a for _ in b)          # each 1 in b replaced by a
def is_prime(n): return n > 1 and all(n % d for d in R(2, math.isqrt(n) + 1))
def spf(n):
    d = 2
    while d * d <= n:
        if n % d == 0: return d
        d += 1
    return n
def series(a): return [num(i) for i in R(1, len(a) + 1)]          # 1, 11, ..., a
def divides(d, a): return a in [mul(d, x) for x in series(a)]      # page 057: a among d.1, ..., d.a
def least_div(a):                                                  # page 059 r24: first of 11, 111, ..., a
    return next(d for d in series(a)[1:] if divides(d, a))
PR = [p for p in R(2, 60) if is_prime(p)]
def N(k): return 2 ** (2 ** (k + 1))
def factor(p, n): return sum(F(1, p ** i) for i in R(n + 1))
def smooth(n, ps):
    for p in ps:
        while n % p == 0: n //= p
    return n == 1
def H(n, bits=80):                                                 # rational lower and upper bound of 1+...+1/n
    lo = sum((1 << bits) // i for i in R(1, n + 1)); return F(lo, 1 << bits), F(lo + n, 1 << bits)
def primesets(k, lim): return itertools.combinations([p for p in PR if p < lim], k)
def division(a, b): return next(i for i in R(1, a + 1) if b * i >= a)
def divcases(M=60):
    for a in R(2, M):
        for b in R(1, a):
            i = division(a, b)
            if b * i != a: yield a, b, i - 1, a - b * (i - 1)

def L01():
    ok = all(add(a, b) == add(b, a) == a + a for a in map(num, R(1, 200)) for b in [a[:]])
    return ok, "a=b: both sides the same figure, a<200"
def L02():
    ok = all((a == b) + any(a == b + c for c in series(a)) + any(b == a + c for c in series(b)) == 1
             for a in map(num, R(1, 40)) for b in map(num, R(1, 40)))
    return ok, "exactly one of a=b, a=b+c, b=a+c; a,b<40"
def L03():
    ok = all((add(add(b, c), b) == add(b, add(b, c))) == (add(a, b) == add(b, a))
             for b in map(num, R(1, 40)) for c in map(num, R(1, 40)) for a in [b + c])
    return ok, "a+b=b+a with a:=b+c is the displayed equation; b,c<40"
def L04():
    W = ["".join(w) for n in R(1, 6) for w in itertools.product("xy", repeat=n)]
    ok = all(((b + c) + b == b + (b + c)) == (c + b == b + c) for b in W for c in W)
    one = any((b + c) + b != b + (b + c) for b in W for c in W)
    return ok and one, "equivalent for all words over x,y of length<=5 (only associativity and cancelling b used; not vacuous)"
def L05():
    ok = all((c + b == b + c) == (b + c == c + b) for b in map(num, R(1, 60)) for c in map(num, R(1, 60)))
    return ok, "symmetric form"
def L06():
    ok = all((b + c) == a and (a + b).startswith(b + c) and len(b + c) < len(a + b)
             for b in map(num, R(1, 60)) for c in map(num, R(1, 60)) for a in [b + c])
    return ok, "b+c is a proper initial part of a+b when a=b+c"
def L07():
    worst = 0
    for a0 in R(1, 200):
        for b0 in R(1, 200):
            a, b, s = a0, b0, 0
            while a != b:
                if a < b: a, b = b, a
                a, b, s = b, a - b, s + 1
                if s > a0 + b0: return False, "no end"
            if a != math.gcd(a0, b0): return False, "wrong end"
            worst = max(worst, s)
    return True, f"descent (b+c,b)->(b,c) ends in equal summands (d,d), d=gcd; a,b<200, at most {worst} steps"
def L08():
    ok = True
    for a in R(1, 13):
        for bits in R(1 << a):
            E = {i + 1 for i in R(a) if bits >> i & 1}
            if 1 in E and all(n + 1 in E for n in R(1, a) if n in E) and a not in E: ok = False
    return ok, "every property on 1..a with E(1) and E(n)->E(n+1) has E(a); all 2^a properties, a<=12"
def L09():
    S = [num(i) for i in R(1, 14)]
    ok = all(mul(add(a, b), c) == add(mul(a, c), mul(b, c)) for a in S for b in S for c in S)
    W = ["x", "y", "xy"]
    need = any(mul(a + b, c) != mul(a, c) + mul(b, c) for a in W for b in W for c in ("11", "111"))
    free = all(mul(a, "1" * m + "1" * n) == mul(a, "1" * m) + mul(a, "1" * n) for a in W for m in R(1, 5) for n in R(1, 5))
    return ok and need and free, "holds for numerals<14; fails for words that do not commute, so commutativity is really used; a(b+c)=ab+ac does not need it"
def L10():
    S = R(1, 60)
    ok = all(((b + c) * b == b * (b + c)) == (c * b == b * c) for b in S for c in S)
    ok &= all(mul(num(a), num(b)) == mul(num(b), num(a)) for a in R(1, 30) for b in R(1, 30))
    # reduction as in S. 56: (b+c)b = bb+cb by r16, b(b+c) = bb+bc by S. 54, cancel bb
    ok &= all(mul(num(b + c), num(b)) == mul(num(b), num(b)) + mul(num(c), num(b)) and
              mul(num(b), num(b + c)) == mul(num(b), num(b)) + mul(num(b), num(c)) for b in R(1, 15) for c in R(1, 15))
    return ok, "ab=ba for numerals<30; step a=b+c reduces to cb=bc with the two distributive laws"
def L11():
    ok = all(b * a >= a and b * 1 < a and division(a, b) > 1 for a in R(2, 200) for b in R(1, a))
    need = all(division(a, b) == 1 for a in R(1, 50) for b in R(a, 60))
    return ok and need, "for b<a<200 a first member >=a exists and is not b.1; for a<=b it is b.1, so the premise a>b is used"
def L12():
    ok = True
    for a in R(2, 200):
        for b in R(1, a):
            i = division(a, b)
            A = any(a == b * q == q * b for q in R(1, a + 1)); B = any(b * q < a < b * (q + 1) for q in R(1, a + 1))
            ok &= A != B and (a == b * i if A else b * (i - 1) < a < b * i)
    return ok, "exactly one case, with the q of the first member; b<a<200"
def L13():
    bad = [(a, b, q, r) for a, b, q, r in divcases() if not (a == b * q + r < b * q + q)]
    a, b, q, r = bad[0] if bad else (0,) * 4
    return not bad, f"{len(bad)} counterexamples with a<60, first a={a} b={b} q={q} r={r}"
def L14():
    bad = [(a, b, q, r) for a, b, q, r in divcases() if not r < q]
    a, b, q, r = bad[0] if bad else (0,) * 4
    return not bad, f"{len(bad)} counterexamples with a<60, first a={a} b={b} q={q} r={r}"
def L15():
    def shape(e, f): return all(eval(e, {}, dict(a=a, b=b, q=q, r=r)) for a, b, q, r in divcases(30)) and f
    toks = ["b", "q", "+", "r", "<", "b", "q", "+", "q"]
    good = []
    for i, t in enumerate(toks):
        for c in (["a", "b", "q", "r", "1"] if t.isalpha() else ["<", "<=", "==", ">", ">="] if t == "<" else ["*"]):
            if c == t: continue
            u = toks[:]; u[i] = c
            e = f"a == {u[0]}*{u[1]}{u[2]}{u[3]} {u[4]} {u[5]}*{u[6]}{u[7]}{u[8]}"
            if shape(e, True): good.append(e.replace("a == ", "a=") + f" [sign {i+1}]")
    last = [c for c in "abr1" if shape(f"r < {c}", True)]
    ok = "a=b*q+r < b*q+b [sign 9]" in good and "b" in last
    return ok, f"single changes of the chain that pass: {'; '.join(good)}; r<x passes for x in {last}"
def L16():
    ok = True
    for a in R(2, 120):
        for b in R(1, a):
            s = [(q, r) for q in R(0, a + 1) for r in R(0, b) if a == b * q + r]
            ok &= len(s) == 1
    cnt = lambda a, b: len([1 for q in R(1, a + 1) for r in R(0, q) if a == b * q + r])
    ok &= cnt(3, 2) == 0 and cnt(7, 1) == 4
    return ok, "with 0<=r<b exactly one (q,r), b<a<120; with the page's r<q instead: a=3 b=2 has none, a=7 b=1 has four"
def L17():
    ok = all(least_div(num(a)) == num(spf(a)) for a in R(2, 90))
    return ok, "first divisor in 11,111,...,a exists and is the least divisor >1; 2<=a<90; for a=1 the series is empty"
def L18():
    ok = all((least_div(num(a)) == num(a)) == (sum(a % d == 0 for d in R(1, a + 1)) == 2) for a in R(2, 90))
    return ok, "same numbers as 'exactly two divisors', 2<=a<90"
def L19():
    ok = all(is_prime(spf(a)) and spf(spf(a)) == spf(a) for a in R(2, 5000))
    return ok, "least divisor of a is its own least divisor, 2<=a<5000"
def L20():
    ok = all((math.factorial(n) + 1) % d == 1 for n in R(2, 200) for d in R(2, n + 1))
    return ok, "(1.2...n)+1 leaves remainder 1 for every d in 2..n, n<200"
def L21():
    n = [n for n in R(1, 20) if any(math.factorial(n + 1) % d == 0 for d in R(2, n + 1))]
    return len(n) == 18, "the other bracketing 1.2...(n+1) is divisible by 2..n for all n>=2, so (1.2...n)+1 is meant"
def L22():
    s = [(n, spf(math.factorial(n) + 1)) for n in R(1, 20)]
    ok = all(p > n and is_prime(p) and p <= math.factorial(n) + 1 for n, p in s)
    return ok, "least divisor of n!+1 is a prime >n, n<20 (computed); all n by L19+L20"
def L23():
    ok = all(factor(p, n) < 2 for p in PR for n in R(0, 40))
    sup = all(2 - factor(2, n) == F(1, 2 ** n) for n in R(0, 40))
    return ok and sup, "1+1/p+...+1/p^n<2, p<60, n<40; for p=2 it is exactly 2-1/2^n"
def L24():
    ok = all(math.prod(factor(p, n) for p in ps) < 2 ** k for k in (1, 2, 3, 4) for n in (1, 3, 9) for ps in primesets(k, 30))
    return ok, "product<2^k for all sets of k<=4 primes <30, n_i=1,3,9"
def L25():
    ok = all(2 ** (2 ** (k + 1) + 1) > N(k) for k in R(0, 12))
    for k in (1, 2, 3):
        m = 0
        for p in PR:
            e = 0
            while p ** (e + 1) <= N(k): e += 1
            m = max(m, e)
        ok &= m == 2 ** (k + 1)
    return ok, "2^(2^(k+1)+1)>N, k<12; largest exponent found is exactly 2^(k+1), by n=N, p=2, k<=3"
def L26():
    ok = True
    for k, lim in ((1, 60), (2, 30), (3, 12)):
        for ps in primesets(k, lim):
            seen = {}
            for es in itertools.product(R(2 ** (k + 1) + 1), repeat=k):
                n = math.prod(p ** e for p, e in zip(ps, es))
                if n <= N(k): seen[n] = seen.get(n, 0) + 1
            ok &= set(seen.values()) == {1}
            if k < 3 or ps == (2, 3, 5): ok &= set(seen) == {n for n in R(1, N(k) + 1) if smooth(n, ps)}
    return ok, "each n<=N composed of p_1..p_k occurs exactly once, none is missing; k=1,2,3"
def L27():
    ok = all(math.prod(factor(p, 2 ** (k + 1)) for p in ps) < 2 ** k for k, lim in ((1, 60), (2, 60), (3, 30), (4, 20)) for ps in primesets(k, lim))
    return ok, "2^k > product with exponents 2^(k+1), k<=4"
def L28():
    eq = []; ok = True
    for k, lim in ((1, 60), (2, 30)):
        for ps in primesets(k, lim):
            P = math.prod(factor(p, 2 ** (k + 1)) for p in ps); S = sum(F(1, n) for n in R(1, N(k) + 1) if smooth(n, ps))
            ok &= P >= S; eq += [ps] if P == S else []
            # under the hypothesis some p_i is 3, and 3^(2^(k+1))>N makes the sign strict
            if 3 in ps: ok &= P > S
    return ok, f"product >= sum of 1/n over the composed n<=N, equality only for {eq}; strict as soon as 3 is among the p_i, which the hypothesis forces"
def L29():
    ok = True
    for k in (0, 1, 2, 3):
        ns = [1, 2] + [n for m in R(1, 2 ** (k + 1)) for n in R(2 ** m + 1, 2 ** (m + 1) + 1)]
        ok &= ns == list(R(1, N(k) + 1))
    shown = [(3, 4), (5, 8), (9, 16)] == [(2 ** m + 1, 2 ** (m + 1)) for m in (1, 2, 3)]
    return ok and shown, "the groups as written run through 1..N once each, k<=3; written blocks are 3-4, 5-8, 9-16, last 2^(2^(k+1)-1)+1 to 2^(2^(k+1))"
def L30():
    ok = all(sum(F(1, n) for n in R(2 ** m + 1, 2 ** (m + 1) + 1)) >= F(1, 2) for m in R(0, 9))
    ok &= all(H(N(k))[0] > F(2 ** (k + 1), 2) == 2 ** k for k in (0, 1, 2, 3))
    ok &= all(1 + F(2 ** (k + 1), 2) > 2 ** k and F(2 ** (k + 1), 2) == 2 ** k for k in R(0, 40))
    return ok, "each block >=1/2 (m<9, in general 2^m terms >=1/2^(m+1)); 2^(k+1) blocks; sum>2^k computed for k<=3"
def L31():
    ok = all(sum(F(1, n) for n in R(1, N(k) + 1) if smooth(n, ps)) < 2 ** k < H(N(k))[0] for k, lim in ((1, 60), (2, 30)) for ps in primesets(k, lim))
    ok &= all(any(not smooth(n, ps) for n in R(1, N(k) + 1)) for k, lim in ((1, 60), (2, 60), (3, 60)) for ps in primesets(k, lim))
    return ok, "no k primes <60 compose all n<=N, k<=3; composed part <2^k< whole sum"
def L32():
    ps = [p for p in R(2, 400) if is_prime(p)]
    ok = all(any(not smooth(n, ps[:k]) and any(n % q == 0 for q in ps[k:]) for n in R(1, N(k) + 1)) for k in (1, 2, 3))
    ok &= all(ps[k] <= N(min(k, 8)) for k in R(1, 60))          # N grows with k; N(60) itself is too large to write
    return ok, "p_(k+1)<=2^(2^(k+1)), k<60; divisible number exhibited for k<=3"
def L33():
    # struck rows 18-19: the exponent first tried; what the block count gives
    first = [F(2 ** k, 2) for k in R(1, 10)]; second = [F(2 ** k + 1, 2) for k in R(1, 10)]
    need = [min(e for e in R(1, 2 ** (k + 2)) if F(e, 2) >= 2 ** k) for k in R(1, 10)]
    ok = all(x < 2 ** k for k, x in enumerate(first, 1)) and all(x < 2 ** k for k, x in enumerate(second, 1)) and need == [2 ** (k + 1) for k in R(1, 10)]
    ok &= H(2 ** 8)[1] < 8 and H(2 ** 9)[1] < 8                    # k=3: the sums themselves are too small
    return ok, "2^k or 2^k+1 blocks of 1/2 do not reach 2^k; least number of blocks is 2^(k+1); for k=3 even the true sums are <8"
def L34():
    ps = [p for p in R(2, 400) if is_prime(p)]
    ok = all({q for q in ps if q > max(ps[:k])} == {q for q in ps if q not in ps[:k]} for k in R(1, 70))
    return ok, "'greater than' and 'other than' the first k primes name the same primes"
def L35():
    ok = all((F(2 ** m, 2) == 2 ** k) == (m == k + 1) for k in R(1, 40) for m in R(0, 45))
    return ok, "equality 1/2.2^m=2^k holds for m=k+1 only: exponent k+1 is fixed by r20"

# ---- formulas the first reader confirmed: the standing reading beside its nearest misreadings ----
def neighbours(tokens, pools, test):
    """all formulas with one token changed to another of its pool that still pass the test"""
    out = []
    for i, t in enumerate(tokens):
        for pool in pools:
            if t in pool:
                for c in pool:
                    if c != t and test("".join(tokens[:i] + [c] + tokens[i + 1:])): out.append("".join(tokens[:i] + [c] + tokens[i + 1:]))
    return out
def holds(e, names, rng=R(1, 7), pre="True"):
    c, d = compile(e, "e", "eval"), compile(pre, "p", "eval")
    return all(eval(c, {}, v) for t in itertools.product(rng, repeat=len(names)) for v in [dict(zip(names, t))] if eval(d, {}, v))
def show(l): return ", ".join(l) if l else "none"
def L36():
    n = neighbours(list("a+b==b+a".replace("==", "=")), ["ab"], lambda e: holds(e.replace("=", "=="), "ab"))
    return holds("a+b==b+a", "ab"), f"identity; one letter changed and still an identity: {show(n)}"
def L37():
    f = lambda e: holds(e.replace("=", "=="), "bc")
    n = neighbours(list("(b+c)+b=b+(b+c)"), ["bc"], f)
    return f("(b+c)+b=b+(b+c)"), f"identity; one letter changed and still an identity: {show(n)}"
def L38():
    f = lambda e: holds(e.replace("=", "=="), "bc")
    return f("b+c=c+b"), f"identity; one letter changed and still an identity: {show(neighbours(list('b+c=c+b'), ['bc'], f))}"
def L39():
    f = lambda e: holds(e.replace("=", "=="), "abc")
    return f("(a+b)*c=a*c+b*c"), f"identity; one letter or sign changed and still an identity: {show(neighbours(list('(a+b)*c=a*c+b*c'), ['abc', '+*'], f))}"
def L40():
    import operator as o
    good = [n for n, op in ((">=", o.ge), (">", o.gt), ("<=", o.le), ("==", o.eq))
            if all((s := [i for i in R(1, a + 1) if op(b * i, a)]) and s[0] != 1 and b * (s[0] - 1) < a <= b * s[0] for a in R(2, 40) for b in R(1, a))]
    return good == [">="], f"signs for which the first such member exists, is not b.1 and gives r20-r21: {show(good)}"
def L41():
    P = "a % b != 0 and b < a and q == a // b"
    f = lambda e: holds(e, "abq", R(1, 25), P)
    n = [e for e in ("b*q<=a<b*(q+1)", "a*q<a<b*(q+1)", "b*q<a<a*(q+1)", "b*q<a<b*(a+1)", "b*q<a<q*(q+1)", "b*q<b<b*(q+1)", "b*q<a<b*(q+b)", "q*q<a<b*(q+1)", "b*b<a<b*(q+1)") if f(e)]
    return f("b*q<a<b*(q+1)"), f"holds when b does not divide a; weaker neighbours that also hold: {show(n)}"
def L42():
    c = [(a, b, q, r) for a, b, q, r in divcases()]
    keep = all(a == b * q + r < b * q + q and r < q for a, b, q, r in c); rep = all(a == b * q + r < b * q + b and r < b for a, b, q, r in c)
    return keep, f"reading kept (q, q): {keep}; b in both places: {rep}"
def L43():
    ones = all(next(d for d in series(num(a)) if divides(d, num(a))) == "1" for a in R(2, 40))
    ok = all(least_div(num(a)) == num(spf(a)) for a in R(2, 40))
    return ok and ones, "from 11 on: least divisor >1; from 1 on it would always be 1 and no number prime"
def L44():
    f = lambda g, lo: all(g(n) > 1 and all(g(n) % d for d in R(2, n + 1)) for n in R(lo, 60))
    r = {k: f(g, 2) for k, g in (("n!+1", lambda n: math.factorial(n) + 1), ("n!", math.factorial), ("(n+1)!", lambda n: math.factorial(n + 1)), ("n!+n", lambda n: math.factorial(n) + n))}
    return r["n!+1"], "no divisor in 2..n: " + ", ".join(f"{k} {v}" for k, v in r.items())
def L45():
    v = {b: all(factor(p, n) < b for p in PR for n in R(1, 20)) for b in (1, F(3, 2), 2)}
    return v[2], "bound 1: %s, 3/2: %s, 2: %s (2 is best, p=2)" % (v[1], v[F(3, 2)], v[2])
def L46():
    ok = lambda d: all(math.prod(factor(p, 2 ** (k + 1)) for p in PR[:k]) < 2 ** (k + d) for k in R(1, 5))
    return ok(0), f"2^(k-1): {ok(-1)}, 2^k: {ok(0)}, 2^(k+1): {ok(1)}, but then r20 gives no contradiction"
def chain(E, cap, k):
    """N=2^E, exponents up to cap: (every n<=N has exponents <=cap, block bound E/2 reaches 2^k, last block ends at N)"""
    return cap >= E, F(E, 2) >= 2 ** k
def L47():
    r = {n: all(chain(e(k), e(k), k)[1] for k in R(1, 12)) for n, e in (("2^k", lambda k: 2 ** k), ("2^k+1", lambda k: 2 ** k + 1), ("2^(k+1)", lambda k: 2 ** (k + 1)))}
    return r["2^(k+1)"], "exponent of N, bound reaches 2^k: " + ", ".join(f"{a} {b}" for a, b in r.items())
def L48():
    def f(cap, k): return all(p ** (cap + 1) > N(k) for p in PR)
    r = {n: all(f(e(k), k) for k in R(1, 8)) for n, e in (("2^k", lambda k: 2 ** k), ("2^(k+1)-1", lambda k: 2 ** (k + 1) - 1), ("2^(k+1)", lambda k: 2 ** (k + 1)))}
    return r["2^(k+1)"], "no higher power than: " + ", ".join(f"{a} {b}" for a, b in r.items())
def L49():
    def f(cap, k): return all(any(n == math.prod(q) for q in [[p ** e] for e in R(cap + 1)]) for p in PR[:1] for n in [2 ** i for i in R(2 ** (k + 1) + 1)])
    r = {n: all(f(e(k), k) for k in R(1, 6)) for n, e in (("2^k", lambda k: 2 ** k), ("2^(k+1)", lambda k: 2 ** (k + 1)))}
    return r["2^(k+1)"], "all powers of 2 up to N occur with n_i = " + ", ".join(f"{a} {b}" for a, b in r.items())
def L50():
    def f(lo, hi, k): return math.prod(factor(p, 2 ** (k + 1)) for p in PR[lo - 1:hi])
    a = all(f(1, k, k) < 2 ** k for k in R(1, 5))
    # with the last factor missing not all composed numbers are reached
    b = all(f(1, k, k) >= sum(F(1, n) for n in R(1, N(k) + 1) if smooth(n, PR[:k])) for k in (1, 2))
    c = all(f(2, k, k) >= sum(F(1, n) for n in R(1, N(k) + 1) if smooth(n, PR[:k])) for k in (1, 2))
    return a and b and not c, f"nu from 1 to k: bound {a}, contains all terms {b}; nu from 2: contains all terms {c}"
def L51():
    a = all(sum(F(1, n) for n in R(1, 2 ** (m + 1) + 1)) == 1 + F(1, 2) + sum(sum(F(1, n) for n in R(2 ** j + 1, 2 ** (j + 1) + 1)) for j in R(1, m + 1)) for m in R(1, 8))
    return a and H(16)[1] < 4 < H(256)[0], "grouping exact; for k=2 the limit 2^(2^k)=16 gives a sum <4, 2^(2^(k+1))=256 one >4"
def L52():
    r = {n: all(sum(1 for _ in R(e(k) + 1, N(k) + 1)) == e(k) for k in (0, 1, 2, 3)) for n, e in
         (("2^(2^(k+1)-1)", lambda k: 2 ** (2 ** (k + 1) - 1)), ("2^(2^k)", lambda k: 2 ** (2 ** k)), ("2^(2^(k+1))-1", lambda k: N(k) - 1))}
    return r["2^(2^(k+1)-1)"], "last block is a doubling if it starts after " + ", ".join(f"{a} {b}" for a, b in r.items())
def L53():
    r = {m: all(F(2 ** (k + d), 2) == 2 ** k for k in R(1, 30)) for m, d in (("k", 0), ("k+1", 1), ("k+2", 2))}
    return r["k+1"], "1/2.2^m=2^k for m = " + ", ".join(f"{a} {b}" for a, b in r.items())

if __name__ == "__main__":
    for name in sorted(n for n in list(globals()) if n[0] == "L" and n[1:].isdigit()):
        try: ok, what = globals()[name]()
        except Exception as e: ok, what = False, "ERROR " + repr(e)
        print(f"{name}\t{'PASS' if ok else 'FAIL'}\t{what}", flush=True)
