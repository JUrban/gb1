"""All claims of pages 34-37.  python -I -B checks/run_all.py        prints one line a claim
                              python -I -B checks/run_all.py ledger writes ledger.tsv as well (columns 1-6,7 computed, rest from META)
Every formula is taken out of pageNNN/text.md as it stands there; nothing is retyped unless the claim says so."""
import os, re, sys, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, HERE)
import logic as Lg

# ---------------------------------------------------------------- reading the page
def rows(page):
    d = {}
    for l in open(f"{ROOT}/page{page:03d}/text.md", encoding="utf-8"):
        m = re.match(r"r(\d\d) \| (\S) \| (.*)", l)
        if m: d[int(m[1])] = re.sub(r"(?<![\w{])\d+:", "", m[3])
    return d
P = {p: rows(p) for p in (34, 35, 36, 37)}
def forms(p, r): return [x.strip() for x in re.findall(r"\$([^$]*)\$", P[p][r])]
def S(p, r, k=1):
    """k-th sentence U -> V of a row: (set of letters, string of letters after the arrow)"""
    f = [x for x in forms(p, r) if "\\to" in x][k - 1]
    u, v = f.split("\\to"); return frozenset(u.split()), "".join(v.split())
def F(p, r, k=1):
    return [x for x in forms(p, r) if "\\to" in x][k - 1].replace("\\to", "->")
def idx(p, r):
    return [int(a or b) for a, b in re.findall(r"mathfrak\{P\}_(?:\{(\d+)\}|(\d))", P[p][r])]
def sh(s): return "".join(sorted(s[0])) + "->" + s[1]

# ---------------------------------------------------------------- Hertz's rules (pages 31, 34)
def syl(minors, major):
    """conclusion of the syllogism, None if a minor's consequent is not in the major's antecedent"""
    heads = {v for u, v in minors}
    if not heads <= major[0]: return None
    return frozenset().union(*[u for u, v in minors]) | (major[0] - heads), major[1]
def accessory(minors, major): return major[0] - {v for u, v in minors}
def trivial(s): return set(s[1]) <= s[0]
def horn(s): return "(" + " & ".join(sorted(s[0])) + ") -> (" + " & ".join(s[1]) + ")"
def step(minors, major, concl):
    g = syl(minors, major); ok = g == concl
    sem = Lg.follows([horn(x) for x in minors] + [horn(major)], horn(concl))
    acc = "".join(sorted(accessory(minors, major))) if g else "?"
    return ok and sem, f"{', '.join(map(sh, minors))}; {sh(major)} gives {sh(g) if g else 'nothing'}, page has {sh(concl)}; accessory: {acc or 'none'}"
def collect(ss, concl):
    ok = len({u for u, v in ss}) == 1 and concl[0] == ss[0][0] and set(concl[1]) == {v for u, v in ss}
    return ok, f"{', '.join(map(sh, ss))} collect to {sh(concl)}"
def chain(x, y, z):
    return set(x[1]) == y[0] and z == (x[0], y[1]), f"{sh(x)}, {sh(y)} chain to {sh(z)}"

# ---------------------------------------------------------------- closed systems on n elements
def subsets(n): return range(1, 1 << n)          # antecedents, not empty
def closed_families(n):
    full = (1 << n) - 1; mid = [x for x in range(1, full)]
    for bits in range(1 << len(mid)):
        fam = [0, full] + [m for i, m in enumerate(mid) if bits >> i & 1]; st = set(fam)
        if all(a & b in st for a, b in itertools.combinations(fam, 2)): yield fam
def cl(fam, U):
    r = -1
    for c in fam:
        if c & U == U: r = c if r == -1 else r & c
    return r
def sentences(fam, n):
    """closed system of the family: all U -> v"""
    return {(U, v) for U in subsets(n) for v in range(n) if cl(fam, U) >> v & 1}
def reach(ax, U):
    while True:
        V = U
        for W, w in ax:
            if W & V == W: V |= 1 << w
        if V == U: return U
        U = V
def closure(ax, n): return {(U, v) for U in subsets(n) for v in range(n) if reach(ax, U) >> v & 1}
def triv(s): return s[0] >> s[1] & 1
def abundant(s, sys_): return any((s[0] & ~(1 << i), s[1]) in sys_ for i in range(8) if s[0] >> i & 1)
def abundant_any(s, sys_): return any(U != s[0] and U & s[0] == U for U, v in sys_ if v == s[1])
def brute_closure(ax, n):
    """closure under the immediate inference and the syllogism with one minor, starting from axioms and trivial sentences"""
    T = set(ax) | {(U, v) for U in subsets(n) for v in range(n) if U >> v & 1}
    while True:
        new = {(U | 1 << i, v) for U, v in T for i in range(n)}
        for (U, r) in T:
            for (V, w) in T:
                if V >> r & 1: new.add((U | V & ~(1 << r), w))
        if new <= T: return T
        T |= new
def all_systems(n):
    nontriv = [(U, v) for U in subsets(n) for v in range(n) if not U >> v & 1]
    for bits in range(1 << len(nontriv)): yield [s for i, s in enumerate(nontriv) if bits >> i & 1]
def goclenian(ax, n):
    """sentences got from an axiom as first major with axioms as minors only, accessory elements allowed"""
    T = set(ax); todo = list(ax)
    while todo:
        V, w = todo.pop()
        for U, r in ax:
            if V >> r & 1:
                s = (U | V & ~(1 << r), w)
                if s not in T: T.add(s); todo.append(s)
    return T
def strike(ss, n, order):
    ax = list(order)
    for s in list(order):
        rest = [x for x in ax if x != s]
        if reach(rest, s[0]) >> s[1] & 1: ax = rest
    return ax

# ---------------------------------------------------------------- propositional side (pages 23, 35, 37)
def detach(prem):
    T = {Lg._f(x) for x in prem}
    while True:
        new = {f[2] for f in T if f[0] == "imp" and f[1] in T} - T
        if not new: return T
        T |= new
def nest(s): return "->(".join([x.upper() for x in s[0]] + [s[1].upper()]) + ")" * (len(s[0]))
def nested(p, r):
    f = forms(p, r)[0]; u, v = f.split("\\to")
    return Lg._f(" -> ".join([x.upper() for x in u.split()] + [v.strip().upper()]))
def nestset(f):
    a = []
    while f[0] == "imp": a.append(f[1]); f = f[2]
    return a, f
PR = {1: Lg._f(F(35, 11)), 2: Lg._f(F(35, 12)), 3: Lg._f(F(35, 13)), 4: Lg._f(F(35, 14))}
K = Lg._f(F(35, 12, 2))
for r in (15, 16):
    for a, i in re.findall(r"\$([A-Z])\$: \[?\$\\mathfrak\{P\}_\{?(\d+)\}?\$", P[35][r]): PR[int(i)] = Lg._f(a)
def imp(fs, end):
    for f in reversed(fs): end = ("imp", f, end)
    return end
def from_idx(ix, goal, extra=()):
    return Lg._f(goal) in detach([PR[i] for i in ix] + list(extra))
def minimal(ix, goal, extra=()):
    return all(not from_idx([j for j in ix if j != i], goal, extra) for i in ix)

# truth functions of two variables as 4-bit numbers, for claims about arbitrary A, B and the other axioms G
FULL = 15
def f_imp(a, b): return ~a & FULL | b
def f_from(ps, c):
    x = FULL
    for p in ps: x &= p
    return x & ~c & FULL == 0
def indep(axs):
    return all(not f_from([y for j, y in enumerate(axs) if j != i], x) for i, x in enumerate(axs))
def triples(cond):
    for G, A, B in itertools.product(range(16), repeat=3):
        if cond(G, A, B): yield G, A, B
def replace_test(cond):
    n = ok = 0; ex = None
    for G, A, B in triples(cond):
        n += 1; good = not f_from([G, f_imp(A, B)], A) and not f_from([G, A], f_imp(A, B)); ok += good
        if not good and ex is None: ex = (G, A, B)
    return n, ok, ex

CLAIMS = []
def claim(id_):
    def deco(f): CLAIMS.append((id_, f)); return f
    return deco
exec(open(os.path.join(HERE, "claims.py"), encoding="utf-8").read())

if __name__ == "__main__":
    res = {}
    for i, f in CLAIMS:
        ok, what = f(); res[i] = "PASS" if ok is True else "FAIL" if ok is False else str(ok)
        print(f"{i}\t{res[i]}\t{what}")
    if "ledger" in sys.argv[1:]:
        import runpy
        runpy.run_path(os.path.join(HERE, "ledger_text.py"), {"res": res, "ROOT": ROOT, "CLAIMS": CLAIMS})
