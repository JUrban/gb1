"""R139: derivations in minimal intuitionistic predicate logic, checked rule by rule.
Formulas: ('F',) a fixed unspecified atom (absurdity), ('E',t), ('imp',a,b), ('all',v,a), ('ex',v,a).
Negation ~a is a -> F.  No rule for F, no excluded middle, no double negation."""
import os, re, sys

F = ('F',)
def E(t): return ('E', t)
def imp(a, b): return ('imp', a, b)
def neg(a): return imp(a, F)
def All(v, a): return ('all', v, a)
def Ex(v, a): return ('ex', v, a)

def free(f):
    k = f[0]
    if k == 'F': return set()
    if k == 'E': return {f[1]}
    if k == 'imp': return free(f[1]) | free(f[2])
    return free(f[2]) - {f[1]}

def sub(f, v, t):
    k = f[0]
    if k == 'F': return f
    if k == 'E': return E(t) if f[1] == v else f
    if k == 'imp': return imp(sub(f[1], v, t), sub(f[2], v, t))
    if f[1] == v: return f
    assert f[1] != t, "variable capture"
    return (k, f[1], sub(f[2], v, t))

class Bad(Exception): pass

def check(p, ctx):
    """Return the formula proved by p from the assumptions ctx (name -> formula)."""
    r = p[0]
    if r == 'hyp':
        if p[1] not in ctx: raise Bad("no such assumption")
        return ctx[p[1]]
    if r == 'impI':                      # name, formula, proof
        return imp(p[2], check(p[3], {**ctx, p[1]: p[2]}))
    if r == 'impE':                      # proof of a->b, proof of a
        f, a = check(p[1], ctx), check(p[2], ctx)
        if f[0] != 'imp' or f[1] != a: raise Bad("detachment")
        return f[2]
    if r == 'allE':                      # proof, term
        f = check(p[1], ctx)
        if f[0] != 'all': raise Bad("not a universal")
        return sub(f[2], f[1], p[2])
    if r == 'exE':                       # proof of ex, new variable, name, proof of goal
        f = check(p[1], ctx)
        if f[0] != 'ex': raise Bad("not an existential")
        a = p[2]
        if any(a in free(g) for g in ctx.values()) or a in free(f): raise Bad("variable not new")
        g = check(p[4], {**ctx, p[3]: sub(f[2], f[1], a)})
        if a in free(g): raise Bad("variable escapes")
        return g
    raise Bad("unknown rule")

H = lambda n: ('hyp', n)
ex = Ex('x', E('x'))
every = All('x', E('x'))
none = All('x', neg(E('x')))
exnot = Ex('x', neg(E('x')))

GOALS = [
 ("item 1, impossibility = not(ex)", imp(ex, neg(neg(ex))),
  ('impI', 'h', ex, ('impI', 'n', neg(ex), ('impE', H('n'), H('h'))))),
 ("item 1, impossibility = every thing lacks E", imp(ex, neg(none)),
  ('impI', 'h', ex, ('impI', 'n', none,
     ('exE', H('h'), 'a', 'e', ('impE', ('allE', H('n'), 'a'), H('e')))))),
 ("item 2, impossibility = not(ex)", imp(neg(ex), neg(ex)),
  ('impI', 'n', neg(ex), H('n'))),
 ("item 2, impossibility = every thing lacks E", imp(none, neg(ex)),
  ('impI', 'n', none, ('impI', 'h', ex,
     ('exE', H('h'), 'a', 'e', ('impE', ('allE', H('n'), 'a'), H('e')))))),
 ("item 3", imp(every, neg(exnot)),
  ('impI', 'u', every, ('impI', 'h', exnot,
     ('exE', H('h'), 'a', 'e', ('impE', H('e'), ('allE', H('u'), 'a')))))),
]

results = []
def report(ok, text):
    results.append(ok)
    print("K%02d %s %s" % (len(results), "PASS" if ok else "FAIL", text))

for name, goal, proof in GOALS:
    try: ok = check(proof, {}) == goal
    except Bad: ok = False
    report(ok, "derivation checked: " + name)

# controls: the checker refuses wrong steps
def refused(p, ctx={}):
    try: check(p, ctx)
    except Bad: return True
    return False
report(refused(('exE', H('h'), 'a', 'e', H('e')), {'h': ex}), "control: witness may not escape")
report(refused(('exE', H('h'), 'a', 'e', H('k')), {'h': ex, 'k': E('a')}), "control: witness must be new")
report(refused(('impE', H('n'), H('n')), {'n': neg(ex)}), "control: wrong detachment refused")

# the three items stand in struck rows of the page text
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = open(os.path.join(here, "units/n11/page062/text.md"), encoding="utf-8").read()
rows = {m.group(1): m.group(2) for m in re.finditer(r"^(r\d\d) \| (.*)$", text, re.M)}
struck = all(not re.sub(r"~~.*?~~", "", rows[r]).strip() for r in ("r16", "r17", "r18", "r19", "r20"))
report(struck, "rows r16-r20 of page 062 are struck throughout in text.md")

print("%d of %d pass" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
