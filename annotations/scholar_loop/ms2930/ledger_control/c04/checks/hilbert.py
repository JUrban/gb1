"""Detachment proofs as terms: a constant is an axiom (fresh substitution instance), an application is a detachment.
The most general formula a term proves is found by unification (condensed detachment); lambda is removed with S and K."""
import itertools, sys
sys.path.insert(0, "tools")
from logic import parse, instance_of
fresh = itertools.count()
def lam(xs, b):
    for x in reversed(xs.split()): b = _abs(x, b)
    return b
def occurs(x, t): return t == x if isinstance(t, str) else occurs(x, t[0]) or occurs(x, t[1])
def _abs(x, t):
    if t == x: return (("S", "K"), "K")
    if not occurs(x, t): return ("K", t)
    if t[1] == x and not occurs(x, t[0]): return t[0]
    return (("S", _abs(x, t[0])), _abs(x, t[1]))
def ap(*ts):
    r = ts[0]
    for t in ts[1:]: r = (r, t)
    return r
def walk(t, s):
    while t[0] == "var" and t[1] in s: t = s[t[1]]
    return t
def occ(v, t, s):
    t = walk(t, s)
    return t[1] == v if t[0] == "var" else any(occ(v, x, s) for x in t[1:])
def unify(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b: return
    if a[0] == "var":
        if occ(a[1], b, s): raise ValueError("detachment impossible")
        s[a[1]] = b; return
    if b[0] == "var": return unify(b, a, s)
    if a[0] != b[0]: raise ValueError("detachment impossible")
    for x, y in zip(a[1:], b[1:]): unify(x, y, s)
def full(t, s):
    t = walk(t, s)
    return t if t[0] == "var" else (t[0],) + tuple(full(x, s) for x in t[1:])
def rename(f):
    n = next(fresh)
    def go(f): return ("var", f"{f[1]}_{n}") if f[0] == "var" else (f[0],) + tuple(go(x) for x in f[1:])
    return go(f)
def proves(term, target, ax):
    """ax: name -> formula.  Returns the number of detachments, or None if the term does not prove the target."""
    s = {}; n = [0]
    def go(t):
        if isinstance(t, str): return rename(parse(ax[t]))
        f, a = go(t[0]), go(t[1]); r = ("var", f"r_{next(fresh)}"); n[0] += 1
        unify(f, ("imp", a, r), s); return r
    try: got = full(go(term), s)
    except ValueError: return None
    return n[0] if instance_of(parse(target), got) is not None else None

KS = {"K": "A -> (B -> A)", "S": "(A -> (B -> C)) -> ((A -> B) -> (A -> C))"}
COMM = "(A -> (B -> C)) -> (B -> (A -> C))"
CON, DNI, DNE, TR = "(A -> B) -> (~B -> ~A)", "A -> ~~A", "~~A -> A", "(~B -> ~A) -> (A -> B)"
LUK = {"L1": "(A -> B) -> ((B -> C) -> (A -> C))", "L2": "(~A -> A) -> A", "L3": "A -> (~A -> B)"}
def chain(ax, steps):
    """steps: (name, term, formula); every proved formula may be used afterwards.  Returns (ok, list of failures, detachments)"""
    ax = dict(ax); bad = []; n = 0
    for name, term, f in steps:
        k = proves(term, f, ax)
        if k is None: bad.append(name)
        else: n += k
        ax[name] = f
    return not bad, bad, n
def comm(): return chain(KS, [("comm", lam("x y z", ap("x", "z", "y")), COMM)])
EFQ = ("efq", lam("n", ap("c", ap("K", "n"))), "~A -> (A -> B)")
def three_from_one():
    return chain({**KS, "c": TR}, [EFQ,
        ("dne", lam("x", ap("c", ap("efq", "x"), "x")), DNE),
        ("dni", ap("c", "dne"), DNI),
        ("con", lam("f", ap("c", lam("x", ap("dni", ap("f", ap("dne", "x")))))), CON)])
def one_from_three():
    return chain({**KS, "con": CON, "dni": DNI, "dne": DNE},
        [("c", lam("h a", ap("dne", ap("con", "h", ap("dni", "a")))), TR)])
def luk_from_frege():
    return chain({**KS, "c": TR}, [EFQ, ("L1", lam("f g a", ap("g", ap("f", "a"))), LUK["L1"]),
        ("L3", lam("a n", ap("efq", "n", "a")), LUK["L3"]),
        ("L2", lam("h", ap("c", lam("n", ap("efq", "n", ap("h", "n"))), "h")), LUK["L2"])])
def frege_from_luk():
    sy = lambda f, g: ap("L1", f, g)
    return chain(LUK, [
        ("m2", sy(sy("L1", ap("L1", "L3")), "L1"), "(A -> ~B) -> (((A -> C) -> D) -> (B -> D))"),
        ("m3", sy("L3", "m2"), "A -> (((~A -> B) -> C) -> (D -> C))"),
        ("m4", sy(ap("L1", ap("m3", "L2", "L2")), "L2"), "(((~A -> A) -> A) -> B) -> B"),
        ("K", sy("m3", "m4"), KS["K"]),
        ("m6a", sy(sy("K", "m2"), "m4"), "~(A -> B) -> ((A -> B) -> B)"),
        ("m6", sy("L1", sy(ap("L1", "m6a"), "L2")), "(A -> (A -> B)) -> (A -> B)"),
        ("m7a", sy(sy("K", "L1"), "m6"), "B -> ((B -> C) -> C)"),
        ("comm", sy("L1", ap("L1", "m7a")), COMM),
        ("m8", ap("comm", "L1"), "(A -> B) -> ((C -> A) -> (C -> B))"),
        ("S", sy("comm", sy("m8", ap("m8", "m6"))), KS["S"]),
        ("c", sy("m2", "m4"), TR)])
