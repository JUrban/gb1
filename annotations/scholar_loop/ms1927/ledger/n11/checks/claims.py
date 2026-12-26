import itertools
from kripke import parse, counter, stip, heyting, models, force
import logic
A, E = "(all x. P(x))", "(ex x. P(x))"
An, En = "(all x. ~P(x))", "(ex x. ~P(x))"
R = {}
def claim(n):
    def d(f): R[n] = f; return f
    return d
def classical(s, n=5):
    c = logic.valid_upto(s, n); return c is None, f"classical: {'no countermodel up to %d' % n if c is None else 'countermodel ' + str(c[:2])}"
def intu(s, **kw):
    c = counter(s, **kw); return c is None, ("no Kripke countermodel up to 3 worlds, 3 things" if c is None else f"Kripke countermodel {c}")
def refused(s, **kw):
    ok, t = intu(s, **kw); return not ok, t
def both(*rs): return all(r[0] for r in rs), "; ".join(r[1] for r in rs)
# truth over 1..100 for ALL 2^100 properties: it depends only on the number k of the numbers that have E
def hundred(f): 
    bad = [k for k in range(101) if not f([i < k for i in range(100)])]
    return not bad, f"k = 0..100 numbers with E, 101 cases, bad {bad[:3]}"

@claim(1)
def _():
    def conj(v):
        r = True
        for x in v: r = r and x
        return r
    return hundred(lambda v: (not any(not x for x in v)) == conj(v))
@claim(2)
def _():
    def disj(v):
        r = False
        for x in v: r = r or x
        return r
    return hundred(lambda v: (sum(v) >= 1) == disj(v))
@claim(3)
def _(): return hundred(lambda v: all(v) != any(not x for x in v))
@claim(4)
def _(): return hundred(lambda v: any(v) != all(not x for x in v))
@claim(5)
def _():
    fs = [f"{A} | {En}", f"{E} | {An}", f"~{A} <-> {En}", f"~{E} <-> {An}"]
    return both(*[classical(f, 4) for f in fs], *[intu(f, decidable=True, constant=True) for f in fs])
@claim(6)
def _(): return intu(f"{E} -> ~~{E}")
@claim(7)
def _(): return intu(f"~{E} -> ~{E}")
@claim(8)
def _(): return intu(f"{A} -> ~{En}")
N = lambda a: "1" * a                                   # numerals as rows of strokes, page 57
less = lambda a, b: len(a) < len(b) and b.startswith(a)  # a is a proper beginning of b
@claim(9)
def _(): return less(N(2), N(3)), "11 is a proper beginning of 111"
@claim(10)
def _():
    bad = [a for a in range(1, 401) if not less(N(a), N(a).replace("1", "11"))]
    return not bad, f"a = 1..400, exceptions {bad}; (a = 0 would fail: {less('', '')})"
@claim(11)
def _():
    bad = [(a, b) for a in range(1, 121) for b in range(1, 121) if less(N(a), N(b)) + (a == b) + less(N(b), N(a)) != 1]
    return not bad, f"for a, b up to 120 exactly one of a<b, a=b, b<a; exceptions {len(bad)}"
@claim(12)
def _():
    bad = [(a, b) for a in range(1, 121) for b in range(1, 121) if less(N(a), N(b)) and not less(N(a), N(b) + "1")]
    return not bad, f"a, b up to 120, exceptions {len(bad)}"
f1, f2 = f"~{A} -> {En}", f"~{E} -> {An}"
@claim(13)
def _(): return both(classical(f1), intu(f1, decidable=True, constant=True))
@claim(14)
def _(): return both(classical(f2), intu(f2, decidable=True, constant=True))
@claim(15)
def _(): return both(classical(f"{En} -> ~{A}"), classical(f"{An} -> ~{E}"), intu(f"{En} -> ~{A}"), intu(f"{An} -> ~{E}"))
@claim(16)
def _():
    good = []
    for q, r in (("all", "ex"), ("ex", "all")):
        for b in itertools.product((0, 1), repeat=4):
            s = f"{'~' * b[0]}({q} x. {'~' * b[1]}P(x)) <-> {'~' * b[2]}({r} x. {'~' * b[3]}P(x))"
            if logic.valid_upto(s, 3) is None: good.append((q, b))
    return all((q, (1, 0, 0, 1)) in good for q in ("all", "ex")) and len(good) == 8, f"of 16 bar patterns for each formula {len(good) // 2} are laws; the pattern read is one"
@claim(17)
def _(): return refused(f1, decidable=True)
@claim(18)
def _(): return "(oder für zwei zahlzeichen eine beziehung B(a,b))".count("(") == "(oder für zwei zahlzeichen eine beziehung B(a,b))".count(")"), "two brackets opened, two closed"
@claim(20)
def _(): return both(classical(f"{En} <-> ~{A}"), intu(f"{En} -> ~{A}"))
@claim(21)
def _():
    a, b = intu(f"~({A} & {En})"), refused(f"{A} | {En}", decidable=True)
    return a[0] and b[0], f"both cannot hold: {a[1]}; one must hold: {b[1]}"
@claim(24)
def _(): return intu(f"~{E} <-> {An}")
@claim(25)
def _():
    a, b = intu(f"~({E} & {An})"), refused(f"{An} | {E}", decidable=True)
    return a[0] and b[0], f"both cannot hold: {a[1]}; one must hold: {b[1]}"
@claim(26)
def _(): return both(refused(f"~{A} | {A}", decidable=True), refused(stip(parse(f"~{A} | {A}")), decidable=True), classical(f"~{A} | {A}"))
@claim(27)
def _(): return both(refused(f"~{E} | {E}", decidable=True), refused(stip(parse(f"~{E} | {E}")), decidable=True), classical(f"~{E} | {E}"))
def alg():
    for ups, top, imp in heyting():
        n = lambda a: imp(a, frozenset())
        yield all(a | n(a) == top for a in ups), all(n(n(a)) <= a for a in ups)
@claim(28)
def _():
    r = list(alg()); return all(a == b for a, b in r) and any(not a for a, b in r), f"{len(r)} Heyting algebras (orders of up to 4 points): the two laws hold or fail together; fail in {sum(not a for a, b in r)}"
@claim(29)
def _():
    d = [refused(stip(parse(f"~~{q} -> {q}")), decidable=True) for q in (A, E)]
    return all(x[0] for x in d), f"double negation with the stipulated opposites, P decidable: all: {d[0][1]}; ex: {d[1][1]}"
@claim(30)
def _():
    a, b = refused(f"~~{A} -> {A}", decidable=True), refused(f"~~{A} -> {A}")
    return a[0], f"P decidable: {a[1]}; P arbitrary: {b[1]}"
@claim(31)
def _(): return both(classical(f"~~{E} -> {E}"), refused(f"~~{E} -> {E}", decidable=True))
@claim(32)
def _():
    fs = [f"{A} | ~{A}", f"{E} | ~{E}"]
    return both(*[refused(f, decidable=True) for f in fs], *[intu(f"~~({f})") for f in fs])
@claim(33)
def _():
    # minimal logic: "not a" is a -> F with F any element; a & ~a -> b is lost if F is not the least element
    least = all(a == b for a, b in alg()); loose = 0
    for ups, top, imp in heyting(3):
        for F in ups:
            if all(a | imp(a, F) == top for a in ups) and not all(imp(imp(a, F), F) <= a for a in ups): loose += 1
    return least and loose > 0, f"with a & ~a -> b equivalent in all algebras; without it excluded middle holds and double negation fails in {loose} algebras"
@claim(34)
def _(): return [61, 62, 63, 64] == [p - 1 for p in (62, 63, 64, 65)] and 65 == 64 + 1, "ms number = folder number - 1 on all four; the arrow leads to the next page"
# proviso, not on the page
@claim(35)
def _(): return refused(f"{A} | {En}", constant=True)
