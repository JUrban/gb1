"""Hertz's sentences as (frozenset of antecedent elements, consequent); formulas are taken from pageNNN/text.md."""
import itertools, os, re
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def token(page, place):
    r, t = place.split("."); n = int(t)
    for l in open(f"{HERE}/page{page}/text.md", encoding="utf8"):
        if l.startswith(r + " |"):
            body = l.split("|", 2)[2]
            m = re.search(rf"(?:^|\s){n}:(.*?)(?=\s{n + 1}:|$)", body.strip())
            return m.group(1)

def S(s):
    """'ab>c' -> sentence"""
    a, b = s.split(">"); return frozenset(a), b

def read(page, place):
    """All sentences of a token, as typed."""
    x = token(page, place).replace("\\underline", "").replace("\\seq", ">").replace("\\to", ">")
    x = re.sub(r"\\[,; ]|[${}.\s]", "", x)
    return [S(p) for p in x.split(",") if ">" in p]

def one(page, place):
    r = read(page, place); assert len(r) == 1, (page, place, r); return r[0]

def show(s): return "".join(sorted(s[0])) + "->" + s[1]
def trivial(s): return s[1] in s[0]

def syll(minors, major):
    """Hertz's syllogism: each minor's consequent is replaced in the major by the minor's antecedent.
    Every minor must be used.  Returns (conclusion, accessory elements)."""
    sup = {m[1] for m in minors}
    assert sup <= major[0], "a minor is not used"
    acc = major[0] - sup
    return (acc.union(*[m[0] for m in minors]), major[1]), acc

def follows(prem, s):
    """Does s hold whenever the premises do ('if all of the antecedent, then the consequent')?"""
    have = set(s[0]); go = True
    while go:
        go = False
        for a, b in prem:
            if a <= have and b not in have: have.add(b); go = True
    return s[1] in have

# --- simple sentences a -> b as pairs
def chain(R):
    R = set(R); go = True
    while go:
        new = {(a, d) for a, b in R for c, d in R if b == c} - R
        R |= new; go = bool(new)
    return frozenset(R)

def closed_systems(n):
    P = [(a, b) for a in range(n) for b in range(n)]
    for bits in range(1 << len(P)):
        R = {p for i, p in enumerate(P) if bits >> i & 1}
        if all((a, d) in R for a, b in R for c, d in R if b == c): yield frozenset(R)

def essential(R): return {s for s in R if s not in chain(R - {s})}
def unique(R):
    """exactly one independent axiom system (R finite): the indispensable sentences already generate R"""
    return chain(essential(R)) == R
def independent_bases(R):
    R = sorted(R); out = []
    for k in range(len(R) + 1):
        for B in itertools.combinations(R, k):
            if chain(B) == frozenset(R) and all(chain(set(B) - {s}) != frozenset(R) for s in B): out.append(set(B))
    return out
def has_cycle(R, least=2):
    """a cycle through at least `least` different elements; R is closed, so look at the classes"""
    return any(len({b for b in range(9) if (a, b) in R and (b, a) in R} | {a}) >= least for a in range(9)
               if least > 1 or (a, a) in R)
