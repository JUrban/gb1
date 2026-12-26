from common import *

def pairs_ok(b_function, x_in_domain):
    """b = any set of pairs over {0,1,2} (x and y range over the same three things); compare the two definitions."""
    D = range(3); P = [(x, y) for x in D for y in D]; bad = None; cnt = 0
    for bits in range(1 << 9):
        b = {p for i, p in enumerate(P) if bits >> i & 1}
        if b_function and any(len([1 for p in b if p[0] == x]) > 1 for x in D): continue
        for x in D:
            if x_in_domain and not any(p[0] == x for p in b): continue
            for y in D:
                cnt += 1
                one = any(z == (x, y) for z in b)
                two = all(u == y for u in D for z in b if z == (x, u))
                if one != two and bad is None: bad = (sorted(b), x, y)
    return bad, cnt

@claim("L01")
def _():
    raw, _n = pairs_ok(False, False); f, _n = pairs_ok(True, False); g, c = pairs_ok(True, True)
    return raw is not None and f is not None and g is None, (
        f"first form (any b, x): counterexample b={raw[0]}, x={raw[1]}, y={raw[2]}; b function, x outside: b={f[0]}, x={f[1]}; "
        f"b function and x in its domain: equal in all {c} cases")

def recursion(n, k):
    """All steps g: (x,y)->z with x<n, y,z<k; all start values a; count the f on 0..n with f(0)=a, f(x+1)=g(x,f(x))."""
    seen = set(); tot = 0
    for tab in itertools.product(range(k), repeat=n * k):
        g = lambda x, y: tab[x * k + y]
        for a in range(k):
            c = sum(f[0] == a and all(f[x + 1] == g(x, f[x]) for x in range(n)) for f in itertools.product(range(k), repeat=n + 1))
            seen.add(c); tot += 1
    return seen, tot

@claim("L02")
def _():
    s1, t1 = recursion(2, 3); s2, t2 = recursion(3, 2); s3, t3 = recursion(0, 3)
    return s1 == s2 == s3 == {1}, f"exactly one f in all {t1 + t2 + t3} cases (n=0,2 with 3 values; n=3 with 2 values)"

@claim("L03")
def _():
    # exactly one z is needed: relation without z -> no f; relation with two z -> several f
    def cnt(rel, n=2, k=3, a=0):
        return sum(f[0] == a and all(rel(x, f[x], f[x + 1]) for x in range(n)) for f in itertools.product(range(k), repeat=n + 1))
    none = cnt(lambda x, y, z: x == 0 and z == y); two = cnt(lambda x, y, z: z != y)
    return none == 0 and two > 1, f"no z for some (x,y): {none} functions; two z: {two} functions"

@claim("L04")
def _():
    # f(y), f((y)) against f(y), f(f(y)); condition z = (y), start a, f on 0..n, values <= n+a
    n = 3; k = 6; std = []; alt = []
    for a in (0, 1, 2):
        F = [f for f in itertools.product(range(k), repeat=n + 1) if f[0] == a]
        std.append(sum(all(f[y + 1] == f[y] + 1 for y in range(n)) for f in F))
        alt.append(sum(all(f[y] <= n and f[f[y]] == f[y] + 1 for y in range(n)) for f in F))
    return std == [1, 1, 1] and alt != [1, 1, 1], f"f((y)): {std} functions for a=0,1,2; f(f(y)): {alt}"

def Z(x, U):
    """Intersection of the subsets m of U that contain x and with y every element of y."""
    out = None
    for bits in range(1 << len(U)):
        m = {u for i, u in enumerate(U) if bits >> i & 1}
        if x in m and all(e in m for y in m for e in y):
            out = m if out is None else out & m
    return out
U = [num(i) for i in range(7)] + [frozenset([num(0), num(1)]), frozenset([num(2), num(0)])]

@claim("L05")
def _():
    ok = all(Z(num(x), U) == {num(i) for i in range(x + 1)} for x in range(7))
    return ok, "Z(x) = {0,...,x} for x = 0..6, in a universe with two sets that are no numbers"

@claim("L06")
def _():
    # which letter is defined?  a fresh one: relation 'at most'; x: always true; y: caught by the bound y
    fresh = {(n, x) for n in range(5) for x in range(5) if num(n) in Z(num(x), U)} == {(n, x) for n in range(5) for x in range(5) if n <= x}
    trivial = all(num(x) in Z(num(x), U) for x in range(5))
    return fresh and trivial, "n (or any fresh letter): n<=x; x: true of every x, so no definition"

@claim("L07")
def _():
    # sets of pairs f_n; F = {(n, f_n(n))}; steps depending on place and value
    N = 5; ok = True; t = 0
    for g in (lambda x, y: y + 1, lambda x, y: x * y + 2, lambda x, y: (x + 1) * y, lambda x, y: x):
        for a in range(3):
            fs = [{(0, a)}]
            for n in range(N):
                v = dict(fs[-1])[n]; fs.append(fs[-1] | {(n + 1, g(n, v))})
            F = {(n, dict(fs[n])[n]) for n in range(N + 1)}; d = dict(F); t += 1
            ok &= len(d) == len(F) == N + 1 and d[0] == a and all(d[n + 1] == g(n, d[n]) for n in range(N)) and all(set(fs[n]) <= F for n in range(N + 1))
    return ok, f"F is single-valued, extends every f_n and satisfies the recursion, {t} cases up to n=5"

@claim("L08")
def _():
    ok = all(num(n + 1) not in Z(num(n), U) and Z(num(n + 1), U) == Z(num(n), U) | {num(n + 1)} for n in range(6))
    return ok, "(n) not in Z(n) and Z((n)) = Z(n) + (n), n = 0..5"

@claim("L09")
def _():
    # clause 'wo noch (y) zum Definitionsbereich gehoert': dropping it asks a value outside the domain
    n = 2; k = 4
    without = sum(f[0] == 0 and all(y + 1 <= n and f[y + 1] == f[y] + 1 for y in range(n + 1)) for f in itertools.product(range(k), repeat=n + 1))
    withit = sum(f[0] == 0 and all(f[y + 1] == f[y] + 1 for y in range(n + 1) if y + 1 <= n) for f in itertools.product(range(k), repeat=n + 1))
    return withit == 1 and without == 0, f"with the clause {withit} function, without it {without}"

@claim("L10")
def _(): return None, "position of a closing bracket after a definition; no claim depends on it"
