"""Helpers: tables with 3 values, condensed detachment (proof terms), a bounded proof search."""
import sys, os, itertools, heapq, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import logic
from logic import parse, show, taut, counter, instance_of

# ---- formulas as nested tuples of logic.py; propositional variables ("var", name)
def rename(f, tag, m=None):
    if m is None: m = {}
    if f[0] == "var":
        return ("var", m.setdefault(f[1], "%s%d" % (tag, len(m))))
    return (f[0],) + tuple(rename(x, tag, m) for x in f[1:])

def walk(t, s):
    while t[0] == "var" and t[1] in s: t = s[t[1]]
    return t

def occurs(v, t, s):
    t = walk(t, s)
    if t[0] == "var": return t[1] == v
    return any(occurs(v, x, s) for x in t[1:])

def unify(a, b, s):
    a = walk(a, s); b = walk(b, s)
    if a == b: return True
    if a[0] == "var":
        if occurs(a[1], b, s): return False
        s[a[1]] = b; return True
    if b[0] == "var": return unify(b, a, s)
    if a[0] != b[0] or len(a) != len(b): return False
    return all(unify(x, y, s) for x, y in zip(a[1:], b[1:]))

def apply(t, s):
    t = walk(t, s)
    if t[0] == "var": return t
    return (t[0],) + tuple(apply(x, s) for x in t[1:])

def cd(major, minor):
    """Condensed detachment: the most general result of substitution and detachment, or None."""
    M = rename(major, "x"); m = rename(minor, "y")
    if M[0] == "var": return rename(("var", "x0"), "v")
    if M[0] != "imp": return None
    s = {}
    if not unify(M[1], m, s): return None
    return rename(apply(M[2], s), "v")

def size(f): return 1 if f[0] == "var" else 1 + sum(size(x) for x in f[1:])

def match(pat, f, b):
    """one-way matching: pat with substitution b is f"""
    if pat[0] == "var":
        g = b.get(pat[1])
        if g is None: b[pat[1]] = f; return True
        return g == f
    return pat[0] == f[0] and all(match(x, y, b) for x, y in zip(pat[1:], f[1:]))

def prove(axioms, goals, seconds=20, maxsize=24, extra=None):
    """axioms: {name: formula string}; goals: {name: formula string}.  Saturation by weight, condensed detachment.
    Returns {goal: proof term} for those reached; a proof term is a name or (major, minor)."""
    t0 = time.time(); seen = {}; heap = []; n = 0
    def add(f, pr):
        nonlocal n
        if f in seen or size(f) > maxsize: return
        seen[f] = pr; n += 1; heapq.heappush(heap, (size(f), n, f))
    for k, a in axioms.items(): add(rename(parse(a), "v"), k)
    G = {k: parse(g) for k, g in goals.items()}; found = {}; active = []
    def test(f):
        for k, g in G.items():
            if k not in found and match(f, g, {}): found[k] = seen[f]
    while heap and len(found) < len(G) and time.time() - t0 < seconds:
        _, _, f = heapq.heappop(heap); test(f)
        if any(match(g, f, {}) for g in active): continue
        active.append(f)
        for g in list(active):
            for M, m in ((f, g), (g, f)):
                r = cd(M, m) if M[0] == 'imp' else None
                if r is not None: add(r, (seen[M], seen[m]))
                if time.time() - t0 > seconds: break
    return found

def result(term, env):
    """Replay a proof term: the most general formula it proves (env: name -> formula string or tuple)."""
    if isinstance(term, str):
        f = env[term]; return rename(parse(f) if isinstance(f, str) else f, "v")
    M, m = result(term[0], env), result(term[1], env)
    r = cd(M, m) if M and m else None
    if r is None: raise ValueError("no detachment at %r" % (term,))
    return r

def proves(term, env, goal):
    return instance_of(parse(goal), result(term, env)) is not None

# ---- three-valued tables: values 0..n-1, value 0 designated
def comp(s, order):
    """Python lambda of tables and values for the formula s."""
    def go(f):
        k = f[0]
        if k == "var": return "abcdefgh"[order.index(f[1])]
        if k == "not": return "N[%s]" % go(f[1])
        t = {"imp": "I", "and": "K", "or": "D", "iff": "E"}[k]
        return "%s[%s][%s]" % (t, go(f[1]), go(f[2]))
    return go(parse(s))

def holds_fn(s):
    vs = sorted(logic.atoms(parse(s)))
    code = "lambda I,N,K,D,E,R,des: all(%s in des %s)" % (
        comp(s, vs), " ".join("for %s in R" % "abcdefgh"[i] for i in range(len(vs))))
    return eval(code)

def detach_closed(I, R, des): return all(not (a in des and I[a][b] in des) or b in des for a in R for b in R)

def separate(keep, drop, neg=False, n=3, seconds=25, des_sets=None):
    """A table (imp, not) with n values in which all of `keep` hold and `drop` fails (detachment sound), or None."""
    t0 = time.time(); R = range(n); K = [holds_fn(s) for s in keep]; d = holds_fn(drop)
    order = sorted(range(len(keep)), key=lambda i: ("~" in keep[i], len(logic.atoms(parse(keep[i])))))
    ki = [K[i] for i in order if "~" not in keep[i]]; kn = [K[i] for i in order if "~" in keep[i]]
    Ns = list(itertools.product(R, repeat=n)) if neg else [None]
    for des in des_sets or [{0}, {0, 1}]:
        for e in itertools.product(R, repeat=n * n):
            if time.time() - t0 > seconds: return None
            I = [e[i * n:i * n + n] for i in R]
            if not detach_closed(I, R, des): continue
            if not all(k(I, None, None, None, None, R, des) for k in ki): continue
            if "~" not in drop and d(I, None, None, None, None, R, des): continue
            for N in Ns:
                if all(k(I, N, None, None, None, R, des) for k in kn) and not d(I, N, None, None, None, R, des):
                    return I, N, sorted(des)
    return None

def linear(P):
    """Premises and end formula splitting: P1 -> (P2 -> ... E) for every length."""
    f = parse(P); pre = []; yield [], f
    while f[0] == "imp":
        pre.append(f[1]); f = f[2]; yield list(pre), f

def proper(s):
    """His 'eigentliche Implikationsformel': for some splitting the end formula comes from the premises by repetition
    and detachment alone, the premises being variables or right-bracketed implications.  Returns the splitting."""
    def right(p):
        while p[0] == "imp":
            if p[1][0] != "var": return False
            p = p[2]
        return p[0] == "var"
    for pre, e in linear(s):
        if not pre or not all(right(p) for p in pre): continue
        have = set(pre); new = True
        while new:
            new = {f[2] for f in have if f[0] == "imp" and f[1] in have} - have; have |= new
        if e in have: return [show(p) for p in pre], show(e)
    return None

# ---- proof terms by abstraction: hypotheses are strings starting with "?"
def has(x, t): return t == x or (isinstance(t, tuple) and any(has(x, u) for u in t))

def lam(x, t, b):
    """Discharge the hypothesis x in the proof term t; b: proof terms of the basis (I, K, B, C, S; S only if x is used twice)."""
    if t == x: return b["I"]
    if not has(x, t): return (b["K"], t)
    u, v = t
    if v == x and not has(x, u): return u
    if not has(x, u): return ((b["B"], u), lam(x, v, b))
    if not has(x, v): return ((b["C"], lam(x, u, b)), v)
    return ((b["S"], lam(x, u, b)), lam(x, v, b))

def lams(xs, t, b):
    for x in reversed(xs): t = lam(x, t, b)
    return t

def result_m(term, env):
    """result() with sharing of equal parts."""
    memo = {}
    def go(t):
        if t in memo: return memo[t]
        if isinstance(t, str): r = rename(parse(env[t]), "v")
        else:
            r = cd(go(t[0]), go(t[1]))
            if r is None: raise ValueError("no detachment")
        memo[t] = r; return r
    return go(term)

def derived(term, env, goal):
    """True if the proof term, replayed from the axioms env, gives the goal (or something more general)."""
    try: return match(result_m(term, env), parse(goal), {})
    except ValueError: return False

def iprove(goal, b):
    """Implicational formulas derivable without V: complete search (backchaining, loop check).  Proof term or None."""
    cnt = [0]
    def go(ctx, g, path):
        xs = []; ctx = dict(ctx)
        while g[0] == "imp":
            if g[1] not in ctx: cnt[0] += 1; ctx[g[1]] = "?h%d" % cnt[0]; xs.append(ctx[g[1]])
            else: cnt[0] += 1; xs.append("?h%d" % cnt[0])
            g = g[2]
        key = (frozenset(ctx), g)
        if key in path: return None
        for h, name in ctx.items():
            args = []; t = h
            while t[0] == "imp": args.append(t[1]); t = t[2]
            if t != g: continue
            term = name
            for a in args:
                s = go(ctx, a, path | {key})
                if s is None: term = None; break
                term = (term, s)
            if term is not None: return lams(xs, term, b)
        return None
    return go({}, parse(goal) if isinstance(goal, str) else goal, frozenset())

def solve_tables(keep, drop, n, des=(0,), seconds=30, neg=True):
    """Backtracking search for tables of -> and ~ with n values: keep hold, detachment sound, drop fails."""
    R = range(n); des = set(des); T = {}; t0 = time.time()
    cells = [("I", a, b) for a in R for b in R] + ([("N", a) for a in R] if neg else [])
    def ev(f, v):
        if f[0] == "var": return v[f[1]]
        if f[0] == "not":
            a = ev(f[1], v); return a if isinstance(a, tuple) else T.get(("N", a), ("N", a))
        a = ev(f[1], v)
        if isinstance(a, tuple): return a
        b = ev(f[2], v)
        if isinstance(b, tuple): return b
        return T.get(("I", a, b), ("I", a, b))
    inst = [(parse(s), dict(zip(sorted(logic.atoms(parse(s))), v))) for s in keep
            for v in itertools.product(R, repeat=len(logic.atoms(parse(s))))]
    dr = parse(drop); names = sorted(logic.atoms(dr))
    def step(open_, dv):
        if time.time() - t0 > seconds: raise TimeoutError
        rest = []; pick = None; best = None; cnt = {}
        for f, v in open_:
            r = ev(f, v)
            if isinstance(r, tuple): rest.append((f, v)); cnt[r] = cnt.get(r, 0) + 1
            elif r not in des: return False
        r = ev(dr, dv)
        if isinstance(r, tuple): pick = r
        elif r in des: return False
        if pick is None:
            if not cnt: 
                for c in cells: T.setdefault(c, 0)
                return True
            pick = max(cnt, key=cnt.get)
        for x in R:
            if pick[0] == "I" and pick[1] in des and x in des and pick[2] not in des: continue
            T[pick] = x
            if step(rest, dv): return True
            del T[pick]
        return False
    try:
        for v in itertools.product(R, repeat=len(names)):
            T.clear()
            if step(inst, dict(zip(names, v))):
                I = [[T[("I", a, b)] for b in R] for a in R]; N = [T[("N", a)] for a in R] if neg else None
                if detach_closed(I, R, des): return I, N, sorted(des)
        return "none"
    except TimeoutError: return "time"

def cells_two_place(H, slot, I, n, des):
    """All values for each cell x,y of a table for &, or, ~ that satisfy the three formulas of its group (each of
    these formulas looks at one cell at a time)."""
    R = range(n); out = {}
    F = [parse(s) for s in H]
    def ev(f, v, x, y, z):
        if f[0] == "var": return v[f[1]]
        a, b = ev(f[1], v, x, y, z), ev(f[2], v, x, y, z)
        if f[0] == slot: return z if (a, b) == (x, y) else None
        return None if a is None or b is None else I[a][b]
    for x in R:
        for y in R:
            good = []
            for z in R:
                if all(ev(f, dict(zip(sorted(logic.atoms(f)), v)), x, y, z) in set(des) | {None}
                       for f in F for v in itertools.product(R, repeat=len(logic.atoms(f)))): good.append(z)
            out[x, y] = good
    return out
