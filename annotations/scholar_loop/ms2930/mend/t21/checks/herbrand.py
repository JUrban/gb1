"""A step checker without equality built in.  prove(premises, goal): negate the goal, Skolemise, form clauses, put in
ground terms (constants, then one application of the Skolem functions), and look for a truth assignment.
None exists -> the goal follows from the premises (sound, by Herbrand).  "Not shown" is no disproof."""
import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import parse

def nnf(f, pos, env, univ, ctr):
    k = f[0]
    if k == "not": return nnf(f[1], not pos, env, univ, ctr)
    if k == "imp": return nnf(("or", ("not", f[1]), f[2]), pos, env, univ, ctr)
    if k == "iff": return nnf(("and", ("imp", f[1], f[2]), ("imp", f[2], f[1])), pos, env, univ, ctr)
    if k in ("and", "or"):
        a, b = nnf(f[1], pos, env, univ, ctr), nnf(f[2], pos, env, univ, ctr)
        if (k == "and") == pos: return a + b
        return [x | y for x in a for y in b]
    if k in ("all", "ex"):
        ctr[0] += 1
        if (k == "all") == pos:
            v = ("V", ctr[0]); return nnf(f[2], pos, {**env, f[1]: v}, univ + [v], ctr)
        return nnf(f[2], pos, {**env, f[1]: ("F", ctr[0], tuple(univ))}, univ, ctr)
    name, args = atom(f)
    return [frozenset([(pos, name, tuple(env.get(a, ("F", a, ())) for a in args))])]

def atom(f):
    if f[0] == "eq": return "=", (f[1], f[2])
    if f[0] == "pred": return f[1], tuple(f[2])
    if f[0] == "var": return f[1], ()
    raise ValueError(f)

def sub(t, s):
    return s[t] if t[0] == "V" else ("F", t[1], tuple(sub(a, s) for a in t[2]))
def vars_(t):
    return {t} if t[0] == "V" else set().union(*[vars_(a) for a in t[2]], set())
def funs(t):
    return set() if t[0] == "V" else {(t[1], len(t[2]))}.union(*[funs(a) for a in t[2]], set())

def sat(cl):
    """True if the ground clauses have a satisfying assignment (search with unit propagation and learning)."""
    cl = [list(c) for c in cl]; val = {}; trail = []; lev = {}; why = {}; watch = {}; act = {}
    for c in cl:
        for l in c: act[abs(l)] = act.get(abs(l), 0) + 1 / len(c)
    def assign(l, r, d):
        val[abs(l)] = l > 0; lev[abs(l)] = d; why[abs(l)] = r; trail.append(l)
    def ev(l):
        v = val.get(abs(l)); return None if v is None else v == (l > 0)
    q = [0]
    def add(c):
        for l in c[:2]: watch.setdefault(l, []).append(c)
    def propagate(d):
        while q[0] < len(trail):
            n = -trail[q[0]]; q[0] += 1; keep = []; ws = watch.get(n, [])
            for k, c in enumerate(ws):
                if c[0] == n: c[0], c[1] = c[1], c[0]
                if ev(c[0]) is True: keep.append(c); continue
                for m in range(2, len(c)):
                    if ev(c[m]) is not False:
                        c[1], c[m] = c[m], c[1]; watch.setdefault(c[1], []).append(c); break
                else:
                    keep.append(c)
                    if ev(c[0]) is False: watch[n] = keep + ws[k + 1:]; return c
                    assign(c[0], c, d)
            watch[n] = keep
        return None
    for c in cl:
        if not c: return False
        if len(c) == 1:
            if ev(c[0]) is False: return False
            if ev(c[0]) is None: assign(c[0], None, 0)
        else: add(c)
    d = 0; inc = 1.0
    while True:
        conf = propagate(d)
        if conf is not None:
            if d == 0: return False
            learnt = set(); seen = set(); cnt = 0; i = len(trail) - 1; c = conf; p = None
            while True:
                for l in c:
                    v = abs(l)
                    if l != p and v not in seen and lev[v] > 0:
                        seen.add(v); act[v] = act.get(v, 0) + inc
                        if lev[v] == d: cnt += 1
                        else: learnt.add(l)
                while abs(trail[i]) not in seen: i -= 1
                p = trail[i]; i -= 1; cnt -= 1
                if cnt == 0: break
                c = why[abs(p)]
            inc *= 1.05
            rest = sorted(learnt, key=lambda l: -lev[abs(l)]); d = lev[abs(rest[0])] if rest else 0
            while trail and lev[abs(trail[-1])] > d: val.pop(abs(trail.pop()))
            q[0] = len(trail); c = [-p] + rest
            if len(c) > 1: add(c)
            assign(-p, c if len(c) > 1 else None, d)
        else:
            free = [v for v in act if v not in val]
            if not free: return True
            d += 1; assign(-max(free, key=act.get), None, d)

def prove(premises, goal, depth=1, limit=60000):
    ctr = [0]; cls = []
    for p in premises: cls += nnf(parse(p), True, {}, [], ctr)
    cls += nnf(parse(goal), False, {}, [], ctr)
    cls = [c for c in cls if not any((not s, n, a) in c for s, n, a in c)]
    fs = set()
    for c in cls:
        for l in c:
            for t in l[2]: fs |= funs(t)
    T = {("F", f, ()) for f, n in fs if n == 0} or {("F", "c", ())}
    for d in range(depth + 1):
        num = {}; ground = set(); n_inst = 0
        for c in cls:
            vs = sorted(set().union(*[vars_(t) for l in c for t in l[2]], set()))
            n_inst += len(T) ** len(vs)
            if n_inst > limit: return False
            for tup in itertools.product(sorted(T, key=str), repeat=len(vs)):
                s = dict(zip(vs, tup)); g = set()
                for sg, nm, a in c:
                    i = num.setdefault((nm, tuple(sub(t, s) for t in a)), len(num) + 1); g.add(i if sg else -i)
                if not any(-x in g for x in g): ground.add(frozenset(g))
        if not sat(ground): return True
        T |= {("F", f, a) for f, n in fs if n for a in itertools.product(sorted(T, key=str), repeat=n)}
    return False
