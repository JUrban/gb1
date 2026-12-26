"""Shared helpers: formulas are taken from pageNNN/text.md token by token, so nothing is retyped."""
import os, re, sys, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import *
import logic

def row(page, r):
    """The row as typed, token numbers taken out."""
    for line in open(f"{ROOT}/page{page:03d}/text.md", encoding="utf-8"):
        m = re.match(rf"r{r:02d} \| . \| (.*)", line)
        if m:
            return re.sub(r"(^|\s)\d+:", r"\1", m.group(1)).strip()

def maths(page, r, k=0):
    """The k-th $...$ of a row, without the dollars and without a full stop at the end."""
    return re.findall(r"\$(.*?)\$", row(page, r))[k].strip().rstrip(".")

def P(tex):
    """LaTeX -> checker syntax with the checker's own binding (& before v)."""
    return from_tex("$" + tex + "$")

def parse_v(s):
    """Parse with HIS binding: v closer than &, & closer than ->."""
    toks = re.findall(r"->|[~&|()]|[A-Za-z][A-Za-z0-9]*", s); pos = [0]
    peek = lambda: toks[pos[0]] if pos[0] < len(toks) else None
    def nxt():
        pos[0] += 1; return toks[pos[0] - 1]
    def un():
        t = nxt()
        if t == "~": return ("not", un())
        if t == "(":
            f = imp(); assert nxt() == ")"; return f
        return ("var", t)
    def lev(op, name, sub):
        def g():
            f = sub()
            while peek() == op:
                nxt(); f = (name, f, sub())
            return f
        return g
    dis = lev("|", "or", un); con = lev("&", "and", dis)
    def imp():
        f = con()
        if peek() == "->":
            nxt(); return ("imp", f, imp())
        return f
    f = imp(); assert pos[0] == len(toks), "rest unread"
    return f

def I(a, b): return ("imp", parse(a) if isinstance(a, str) else a, parse(b) if isinstance(b, str) else b)
def N(a): return ("not", parse(a) if isinstance(a, str) else a)
def ok(c, msg): return ("PASS" if c else "FAIL"), msg
