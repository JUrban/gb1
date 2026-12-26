"""Formulas straight from pageNNN/text.md into the syntax trees of tools/logic.py.
His convention: (x), (Ex) and the bar bind the next unit only; & and v bind closer than ->, -> closer than ~.
fm("078","r08") reads the row; fm("078","r06",...) joins the tokens of a row; pieces starting with -> need a left side."""
import re, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import *

def row(page, r):
    for l in open(f"{ROOT}/page{page}/text.md", encoding="utf8"):
        if l.startswith(r + " |"):
            return l.split("|", 2)[2].strip()
    raise KeyError((page, r))

def raw(page, r, toks=None):
    """formula text of the row (all tokens, or the numbered ones), signs unchanged"""
    ps = re.split(r"(?:^|\s)(\[?~{0,2}\[?)(\d+):", " " + row(page, r))
    out = {}
    for i in range(1, len(ps), 3):
        out[int(ps[i + 1])] = ps[i + 2]
    keys = toks or sorted(out)
    s = " ".join(out[k] for k in keys)
    s = s.replace("$", " ").replace("~~", "").replace("?]", " ").replace("[", " ").strip()
    return s.rstrip(".,").strip()

T = re.compile(r"\\mathfrak\{([A-Z])\}|\\(overline|to|seq|vee|lor|sim|&)|([A-Za-z])|([(){},])|(\s+)|(.)")
def toks(s):
    o = []
    for m in T.finditer(s):
        fr, cmd, let, br, sp, bad = m.groups()
        if bad: raise ValueError(f"{bad!r} in {s!r}")
        if sp: continue
        o.append(fr or ({"seq": "to", "lor": "vee"}.get(cmd, cmd)) or let or br)
    return o

def rd(s):
    t = toks(s); i = 0
    def pk(k=0): return t[i + k] if i + k < len(t) else None
    def tk(x=None):
        nonlocal i
        c = pk()
        if c is None or (x and c != x): raise ValueError(f"want {x} at {i} of {t}")
        i += 1; return c
    def quant():
        nonlocal i
        if pk() == "(" and pk(1) in tuple("xyzuv") and pk(2) == ")":
            v = pk(1); i += 3; return ("all", v)
        if pk() == "(" and pk(1) == "E" and pk(3) == ")":
            v = pk(2); i += 4; return ("ex", v)
    def args():
        tk("("); a = [tk()]
        while pk() == ",": tk(); a.append(tk())
        tk(")"); return tuple(a)
    def atom():
        n = tk()
        if not n.isupper(): raise ValueError(n)
        if pk() == "(" and pk(1) in tuple("abcxyzuv") and pk(2) in (",", ")"): return ("pred", n, args())
        return ("var", n)
    def un():
        q = quant()
        if q: return q + (un(),)
        if pk() == "overline":
            tk(); tk("{"); q = quant()
            if q: tk("}"); return ("not", q + (un(),))
            f = iff(); tk("}")
            g, d = f, 1
            while g[0] == "not": g = g[1]; d += 1
            if g[0] == "var" and pk() == "(" and pk(1) in tuple("abcxyzuv") and pk(2) in (",", ")"):
                f = ("pred", g[1], args())
                for _ in range(d - 1): f = ("not", f)
            return ("not", f)
        if pk() == "(":
            tk(); f = iff(); tk(")"); return f
        return atom()
    def lev(op, tag, nxt):
        f = nxt()
        while pk() == op: tk(); f = (tag, f, nxt())
        return f
    def con(): return lev("&", "and", un)
    def dis(): return lev("vee", "or", con)
    def imp():
        f = dis()
        if pk() == "to": tk(); return ("imp", f, imp())
        return f
    def iff(): return lev("sim", "iff", imp)
    f = iff()
    if i != len(t): raise ValueError(f"left over {t[i:]} in {s!r}")
    return f

def fm(page, *rows):
    """one formula from one or several places: "r08" or ("r06", [2])"""
    return rd(" ".join(raw(page, *( (r,) if isinstance(r, str) else r)) for r in rows))
