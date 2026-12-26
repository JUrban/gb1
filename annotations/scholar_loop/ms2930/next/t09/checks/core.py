"""Own small tools, independent of units/c06: formulas, tables, detachment."""
import itertools, re
AX = {"I1": "A>(B>A)", "I2": "(A>(A>B))>(A>B)", "I3": "(A>(B>C))>(B>(A>C))", "I4": "(B>C)>((A>B)>(A>C))",
      "II1": "(A&B)>A", "II2": "(A&B)>B", "II3": "(A>B)>((A>C)>(A>(B&C)))",
      "III1": "A>(A|B)", "III2": "B>(A|B)", "III3": "(B>A)>((C>A)>((B|C)>A))",
      "IV1": "(A=B)>(A>B)", "IV2": "(A=B)>(B>A)", "IV3": "(A>B)>((B>A)>(A=B))",
      "V1": "(A>B)>(~B>~A)", "V2": "(A>~A)>~A", "V2b": "A>~~A", "V3": "~~A>A"}
ORDER = list(AX)
GROUP = {k: re.match(r"IV|I+|V", k).group() for k in AX}

def P(s):
    """fully bracketed syntax: letters, ~x, x op y with op in > & | ="""
    s = s.replace(" ", ""); i = 0
    def unit():
        nonlocal i
        c = s[i]; i += 1
        if c == "~": return ("~", unit())
        if c == "(":
            f = both(); assert s[i] == ")", s; i += 1; return f
        assert c.isalpha(), s; return c
    def both():
        nonlocal i
        f = unit()
        if i < len(s) and s[i] in ">&|=":
            o = s[i]; i += 1; f = (o, f, unit())
        return f
    f = both(); assert i == len(s), s; return f
AXF = {k: P(v) for k, v in AX.items()}

def letters(f): return {f} if isinstance(f, str) else set().union(*map(letters, f[1:]))
def val(f, v, T):
    if isinstance(f, str): return v[f]
    if f[0] == "~": return T["~"][val(f[1], v, T)]
    return T[f[0]][val(f[1], v, T)][val(f[2], v, T)]
def fails(f, n, D, T):
    """first assignment giving f an undistinguished value, or None"""
    L = sorted(letters(f))
    for vs in itertools.product(range(n), repeat=len(L)):
        if val(f, dict(zip(L, vs)), T) not in D: return dict(zip(L, vs))
    return None
def detaches(n, D, T): return all(T[">"][x][y] not in D for x in D for y in range(n) if y not in D)
def subst(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(subst(x, m) for x in f[1:])
def show(f, top=True):
    if isinstance(f, str): return f
    if f[0] == "~": return "~" + show(f[1], False)
    s = show(f[1], False) + f[0] + show(f[2], False)
    return s if top else "(" + s + ")"
