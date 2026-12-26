"""Ledger checks for pages 1-4.  Run in the folder:  python -I -B checks/run_all.py"""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import follows, valid_upto

B = (False, True)
AND = lambda a, b: a and b
OR = lambda a, b: a or b
IMP = lambda a, b: (not a) or b


def shared_laws(dot, plus):
    """Laws of ordinary arithmetic that the pairing (dot, plus) fails to have, on truth values.
    one / zero are looked for among the truth values (neutral for dot / plus, zero absorbing)."""
    T = list(itertools.product(B, repeat=3)); bad = []
    for n, f in (("dot", dot), ("plus", plus)):
        if any(f(a, b) != f(b, a) for a, b, _ in T): bad.append("comm " + n)
        if any(f(a, f(b, c)) != f(f(a, b), c) for a, b, c in T): bad.append("assoc " + n)
    if any(dot(a, plus(b, c)) != plus(dot(a, b), dot(a, c)) for a, b, c in T): bad.append("distributive")
    if not any(one != zero and all(dot(a, one) == a and plus(a, zero) == a and dot(a, zero) == zero for a in B)
               for one in B for zero in B): bad.append("distinct 0 and 1")
    return bad


def L02():
    marks = [1, 2, 3]                       # p.2 r05.5, p.3 r09.1, p.4 r14.1
    return marks == list(range(1, len(marks) + 1)) and len(marks) >= 2, "marks 1, 2, 3 without gap: three reasons"


def L03():
    lecture = 1929; last = (lecture - 1) // 100 * 100      # last year of the preceding century
    works = {"Frege Grundlagen": 1884, "Schroeder": 1890, "Frege Grundgesetze": 1893, "Peano": 1896}
    return all(last - 25 < y <= last for y in works.values()), "1884, 1890, 1893, 1896 (or 1895) all in 1876-1900"


def L05():
    b = shared_laws(OR, AND)
    return not b, "oder=dot, und=plus: comm., assoc., a(b+c)=ab+ac, 0, 1 all hold"


def L06():
    b = shared_laws(AND, OR)
    return not b, "und=dot, oder=plus: the same laws hold"


def L07():
    n = range(5); laws = {
        "aa=a": (lambda d, p, a, b, c: d(a, a) == a), "a+a=a": (lambda d, p, a, b, c: p(a, a) == a),
        "a+bc=(a+b)(a+c)": (lambda d, p, a, b, c: p(a, d(b, c)) == d(p(a, b), p(a, c)))}
    num = {k: all(f(lambda x, y: x * y, lambda x, y: x + y, *t) for t in itertools.product(n, repeat=3)) for k, f in laws.items()}
    log = {k: all(f(d, p, *t) for d, p in ((AND, OR), (OR, AND)) for t in itertools.product(B, repeat=3)) for k, f in laws.items()}
    return all(log.values()) and not any(num.values()), "aa=a, a+a=a, a+bc=(a+b)(a+c) hold in logic, fail in numbers 0..4"


def L08():
    ok = True
    for one, d, p in ((True, AND, OR), (False, OR, AND)):
        v = lambda x: int(x == one)
        ok &= all(v(d(a, b)) == v(a) * v(b) and v(p(a, b)) == min(1, v(a) + v(b)) for a in B for b in B)
    return ok, "both codings: one connective = product, the other = sum cut off at 1"


def L09():
    stand = not shared_laws(OR, AND); alt = shared_laws(OR, OR)
    return stand and bool(alt), "'und' passes; the cancelled 'oder' (oder for both signs) fails: " + ", ".join(alt)


def L10():
    return not shared_laws(OR, AND) and not shared_laws(AND, OR), "dot,plus passes; plus,dot would pass too"


def L11():
    skel = follows(["A", "B"], "C")         # propositional form of the syllogism
    types = list(itertools.product(B, repeat=3))         # (S, M, P): one-place, no identity: 8 types suffice
    ok = True
    for r in range(1, 9):
        for dom in itertools.combinations(types, r):
            if all(IMP(m, p) for s, m, p in dom) and all(IMP(s, m) for s, m, p in dom):
                ok &= all(IMP(s, p) for s, m, p in dom)
    c = valid_upto("(all x. M(x) -> P(x)) & (all x. S(x) -> M(x)) -> (all x. S(x) -> P(x))", 3)
    return ok and c is None and not skel, "syllogism valid in all 255 type models; its form A,B/C is no tautology"


def L13():
    r00 = "(The mathem. analysis of Logic"; r01 = "1847)"
    bal = lambda s: s.count("(") == s.count(")")
    return not bal(r00) and not bal(r01) and bal(r00 + r01), "each row unbalanced, together one bracket"


def L14():
    y = [1890, 1891, 1895]
    return y == sorted(set(y)) and len(y) >= 2, "3 increasing years, plural 'Baende'"


def L15():
    y = [1893, 1903]
    return y == sorted(set(y)) and len(y) >= 2, "2 increasing years, plural 'Baende'"


def L16():
    return 1884 < min(1893, 1903), "1884 < 1893"


def L17():
    f = lambda peano: [1847, 1890, 1893, peano] == sorted([1847, 1890, 1893, peano])
    return f(1896) and f(1895), "order of first years holds with 1896 and with 1895"


def L18():
    items = 1                                 # r14.4-r15.9: one deviation, one keyword
    return items >= 2, "plural needs at least 2 items, 1 is given"


def L19():
    items = 1; standing = items >= 2; proposal = items == 1
    return proposal and not standing, "plural fails, singular passes"


def L20():
    cells = [(True, True), (True, False), (False, True), (False, False)]
    tabs = [dict(zip(cells, v)) for v in itertools.product(B, repeat=4)]
    mp = [t for t in tabs if all(b for a in B for b in B if a and t[a, b])]
    both = [t for t in mp if all(t[a and b, a] for a in B for b in B)]
    ok = len(mp) == 8 and len(both) == 1 and both[0] == {(a, b): IMP(a, b) for a, b in cells}
    return ok, f"16 tables; detachment leaves {len(mp)}, A&B->A identical leaves {len(both)}: false antecedent gives true"


if __name__ == "__main__":
    for k in sorted(n for n in dict(globals()) if len(n) == 3 and n[0] == "L" and n[1:].isdigit()):
        ok, what = globals()[k]()
        print(f"{k}\t{'PASS' if ok else 'FAIL'}\t{what}")
