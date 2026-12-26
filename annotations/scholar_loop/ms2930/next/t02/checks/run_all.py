"""Item: page 022 r20 "auch nur eine Abhaengigkeit".  Steps of derivations and values of tables are checked by code of
this file alone; the derivations and tables themselves come from units/c06/checks (deriv.py, tables.txt)."""
import os, sys, itertools
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(T, "checks"), os.path.join(T, "units/c06/checks")]
from deriv import AX, I2_from_rest, I3_from_rest
from aux import Rec, linear, stored
from logic import parse, show
n = [0, 0]
def check(name, f):
    try: ok, note = f()
    except Exception as e: ok, note = False, repr(e)
    n[0] += 1; n[1] += bool(ok); print("K%02d %s %s: %s" % (n[0], "PASS" if ok else "FAIL", name, note))
# --- own verifier
def match(p, f, s):
    if p[0] == "var": return s.setdefault(p[1], f) == f
    return p[0] == f[0] and len(p) == len(f) and all(match(a, b, s) for a, b in zip(p[1:], f[1:]))
def verify(L, allowed, goal):
    """every line an instance of an allowed axiom or got by detachment from two EARLIER-justified lines (no circle)"""
    used = set(); good = set(); todo = list(range(len(L)))
    while todo:
        rest = []
        for i in todo:
            f, why = L[i]
            if isinstance(why, str):
                if why not in allowed or not match(parse(AX[why]), f, {}): return False, "line %d" % i
                used.add(why); good.add(i)
            elif why[0] in good and why[1] in good:
                if L[why[0]][0] != ("imp", L[why[1]][0], f): return False, "line %d" % i
                good.add(i)
            else: rest.append(i)
        if len(rest) == len(todo): return False, "circle"
        todo = rest
    ok = match(L[-1][0], parse(goal), {})
    return ok, "%d lines, from %s" % (len(L), " ".join(sorted(used)))
def value(f, T, v):
    if f[0] == "var": return v[f[1]]
    a = [value(x, T, v) for x in f[1:]]; return T[f[0]][a[0] if len(a) == 1 else tuple(a)]
def names(f): return {f[1]} if f[0] == "var" else set().union(*map(names, f[1:]))
def valid(s, T, D, k):
    f = parse(s); N = sorted(names(f)); return all(value(f, T, dict(zip(N, c))) in D for c in itertools.product(range(k), repeat=len(N)))
def indep(X, others):
    for Y, k, D, om, T in stored():
        if Y != X: continue
        try:
            if all(y in D for x in D for y in range(k) if T["imp"][x, y] in D) and not valid(AX[X], T, D, k) and all(valid(AX[o], T, D, k) for o in others): return k
        except KeyError: pass
FIRST = [a for a in AX if a != "V2b"]; SECOND = [a for a in AX if a != "V2"]; B5 = ["I1", "I4", "V1", "V2", "V3"]
sub = lambda ks: {k: AX[k] for k in ks}
R3 = Rec(**sub(B5)); I3_from_rest(R3)
R2 = Rec(**sub(B5 + ["I3"])); I2_from_rest(R2)
def d3(): return verify(linear(sub(B5), R3.src, "I3x"), B5, AX["I3"])
def d2(): return verify(linear(sub(B5 + ["I3"]), R2.src, "I2x"), B5 + ["I3"], AX["I2"])
def both():
    import re
    ren = lambda src, pre, S: re.sub(r"[A-Za-z][A-Za-z0-9_']*", lambda m: pre + m.group(0) if m.group(0) in S else m.group(0), src)
    lem = {"p" + k: ren(v, "p", R3.src) for k, v in R3.src.items()}
    lem.update({"q" + k: re.sub(r"\bI3\b", "pI3x", ren(v, "q", R2.src)) for k, v in R2.src.items()})
    return verify(linear(sub(B5), lem, "qI2x"), B5, AX["I2"])
def tables(axs, dep):
    r = {X: indep(X, [o for o in axs if o != X]) for X in axs}; no = [X for X in axs if not r[X]]
    return no == dep, "%d of %d independent of all the rest by table; none stored for %s" % (len(axs) - len(no), len(axs), " ".join(no))
check("second formula of I follows from the others (the sentence r20-r21 holds)", d2)
check("third formula of I follows from I1 I4 V1-3 as well, so 'only one' (nur eine) is false", d3)
check("second formula of I follows even without the third: both can be left out", both)
check("no other dependence, V 2 in the first form: 'exactly two' is true", lambda: tables(FIRST, ["I2", "I3"]))
check("with A->~~A for V 2 the second formula is independent, so the sentence needs the first form",
      lambda: ((k := indep("I2", [o for o in SECOND if o != "I2"])) is not None, "table with %s values" % k))
from geom import mask, comps, stroke
def strokes():
    a = stroke(comps(mask("page022/rows/r20_a.jpg", (440, 80, 620, 190)))[0]); big = [c for c in comps(mask("page022/rows/r20_a.jpg", (440, 20, 620, 190))) if len(c) > 300]
    s = min((stroke(c) for c in big), key=lambda t: t[2]); nn = []
    c = comps(mask("page024/rows/r18_a.jpg", (200, 20, 310, 140)))[0]; nn.append(stroke(c))
    for f in ("p084_l08_w08", "p038_l16_w03", "p081_l20_w04"): nn.append(stroke(comps(mask("gallery/Hs973-212_%s.png" % f))[0]))
    return s[0] < min(x[0] for x in nn) - 5 and s[2] > 1.5 * max(x[2] for x in nn), \
        "slope %.0f deg, bow %.3f; four 'nicht': slope %.0f-%.0f, bow %.3f-%.3f" % (s[0], s[2], min(x[0] for x in nn), max(x[0] for x in nn), min(x[2] for x in nn), max(x[2] for x in nn))
check("the long stroke before 'nur' is flatter and more bowed than 'nicht'", strokes)
print("%d of %d pass" % (n[1], n[0]))
