"""Engine for pp. 47-50.  A formula standing alone is a general judgement ("everything is ..."), +(F) says "something is
F", -(F) "nothing is F".  With three predicates a thing has one of 8 types, and only which types occur matters for such
sentences; so the 256 sets of occurring types decide every claim exactly (no bound on the domain).  The empty domain is
left out unless said.  Formulas are read out of pageNNN/text.md itself, so what is checked is what stands there."""
import os, re, sys, itertools
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
import logic
from logic import parse, value, from_tex

def cells(page, row):
    for l in open(os.path.join(HERE, f"page{page:03d}", "text.md"), encoding="utf8"):
        if l.startswith(f"r{row:02d} |"):
            t = re.sub(r"(?<![\w.])\d+:", "", l.split("|", 2)[2])
            out = []
            for f in re.findall(r"\$([^$]*)\$", t):
                out += [re.sub(r"\s+", " ", x).strip() for x in re.split(r"\s,\s*(?:\\ )?|,\s+(?=-)|\\ (?=\S)|(?<=M) (?=B \\vee)|\\ ", f) if x.strip(" \\,")]
            return out

def unbar(t):
    """take off an overline that covers a whole formula with a connective: the drawn line of inference"""
    if t.startswith(r"\overline{"):
        d = 0
        for i, c in enumerate(t):
            d += (c == "{") - (c == "}")
            if c == "}" and d == 0:
                inner = t[10:i].strip()
                if i == len(t) - 1 and re.search(r"\\to|\\&|\+", inner):
                    return inner
                break
    return t

def conv(t):
    t = t.strip()
    s = t[0] if t[0] in "+-" else ""
    f = from_tex(t[1:] if s else t)
    if f is None: raise ValueError(t)
    return s + ("(" + f + ")" if s else f)

def F(page, row, k=0, line=True):
    """k-th formula of the row as a judgement; line=False keeps a whole-formula overline as a negation bar"""
    t = cells(page, row)[k]
    return conv(unbar(t) if line else t)

NAMES = ("S", "P", "M")
def vec(s, names=NAMES, empty=False):
    s = s.strip(); q = s[0] if s[0] in "+-" else ""
    f = parse(s[1:] if q else s)
    tm = 0
    for i, v in enumerate(itertools.product((False, True), repeat=3)):
        if value(f, dict(zip(names, v))): tm |= 1 << i
    r = 0
    for m in range(0 if empty else 1, 256):
        ok = {"": m & ~tm == 0, "+": m & tm != 0, "-": m & tm == 0}[q]
        r |= ok << m
    return r
AB = ("A", "B", "M")
def fol(ps, c, names=NAMES, empty=False):
    a = ~0
    for p in ps: a &= vec(p, names, empty)
    return a & ~vec(c, names, empty) == 0
def eqv(a, b, names=NAMES): return vec(a, names) == vec(b, names)

def form(s, x, y, names=NAMES):
    v = vec(s, names)
    for l, t in (("a", f"{x} -> {y}"), ("e", f"{x} -> ~{y}"), ("i", f"+({x} & {y})"), ("o", f"+({x} & ~{y})")):
        if v == vec(t, names): return l
    return None
FIG = {1: (("M","P"),("S","M")), 2: (("P","M"),("S","M")), 3: (("M","P"),("M","S")), 4: (("P","M"),("M","S"))}
def mood(fig, maj, mn, c):
    ls = [form(maj, *FIG[fig][0]), form(mn, *FIG[fig][1]), form(c, "S", "P")]
    return None if None in ls else "".join(ls)
def sent(l, x, y): return {"a": f"{x} -> {y}", "e": f"{x} -> ~{y}", "i": f"+({x} & {y})", "o": f"+({x} & ~{y})"}[l]
def mooded(fig, m): return [sent(m[0], *FIG[fig][0]), sent(m[1], *FIG[fig][1]), sent(m[2], "S", "P")]
MOODS = [(f, "".join(m)) for f in (1,2,3,4) for m in itertools.product("aeio", repeat=3)]
def valid_moods(extra=()):
    return [(f, m) for f, m in MOODS if fol(mooded(f, m)[:2] + list(extra), mooded(f, m)[2])]

T1 = ("M -> P", "S -> M", "S -> P")
T2 = ("M -> P", "+(S & M)", "+(S & P)")
def sub(s, m): return re.sub(r"[A-Z]", lambda k: m.get(k.group(), k.group()), s)
def orbit(T, signs="SPM", swap=True):
    """all instances of T by S/non-S, P/non-P, M/non-M and exchange of S and P -> {(fig, mood): how}"""
    out = {}
    for sw in ((0, 1) if swap else (0,)):
        for neg in itertools.product((0, 1), repeat=len(signs)):
            m = {"S": "S", "P": "P", "M": "M"}
            for x, n in zip(signs, neg):
                if n: m[x] = "~" + x
            if sw: m = {"S": m["P"], "P": m["S"], "M": m["M"]}
            a, b, c = (sub(t, m) for t in T)
            for f in FIG:
                for maj, mn in ((a, b), (b, a)):
                    r = mood(f, maj, mn, c)
                    if r: out.setdefault((f, r), []).append((sw, "".join(x for x, n in zip(signs, neg) if n)))
    return out

def variants(s):
    """the formula with the bar of one letter put on or taken off"""
    out = []
    for m in re.finditer(r"[A-Z]", s):
        out.append(s[:m.start()] + "~" + s[m.start():])
    return out
def sharp(ps, c, extra=(), names=NAMES):
    """how many one-bar misreadings of the step would break it"""
    n = b = 0
    al = list(ps) + [c]
    for i, s in enumerate(al):
        for v in variants(s):
            x = al[:]; x[i] = v; n += 1
            b += not fol(x[:-1] + list(extra), x[-1], names)
    return f"{b} of {n} one-bar misreadings would break it"
