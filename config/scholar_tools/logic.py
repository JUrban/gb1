r"""A small checker for claims of logic, for the computed ledger (config/scholar_ledger.md).

Formulas are written in a plain syntax, not in LaTeX:

    A, B1, x          names: a letter, then letters, digits, _ or '
    ~F                not
    F & G   F | G     and, or
    F -> G  F <-> G   implication (groups to the right), equivalence
    P(x,y)            a predicate with its arguments;  x = y  equality
    all x. F   ex x. F    quantifiers; the scope runs as far to the right as it can
    ( )               brackets

Binding strength, strongest first: ~ and the quantifiers, &, |, ->, <->.

FOUR TRAPS, found by readers who used this file:
  * Bernays (as Hilbert and Ackermann) binds "or" closer than "and":  A v B & C v D  on his page is (A | B) & (C | D).
    This file reads  A | B & C | D  the modern way, as A | (B & C) | D.  Put every bracket yourself, or set
    logic.OR_FIRST = True (after `import logic`; from_tex and every function below then read "|" closer than "&").
  * A quantifier takes everything to its right:  all x. P(x) -> Q  is  all x. (P(x) -> Q).  Bracket a quantified
    antecedent:  (all x. P(x)) -> Q.
  * One name may not stand both alone and with arguments (A and A(x)) in one formula: rename one of them.
  * valid_upto and counter return None when the formula HOLDS and a countermodel when it fails; satisfiable_upto
    returns a model or None.  Test with `is None`, never with `if valid_upto(...)`.

Two-valued propositional logic:   taut(s)  contradiction(s)  equiv(s, t)  follows([premises], s)  counter(s)
Substitution and inference:       subst(s, {"A": "B -> C"})  instance_of(s, schema)  mp(a, a_imp_b, b)
Many-valued tables:               matrix_taut(s, tables, designated, values)
Finite domains (predicate logic): valid_upto(s, n)  satisfiable_upto(s, n)   (no countermodel up to n is not a proof)
Letters a statement leaves open:  letters_open(s, n)   for each predicate place, the arguments with which s holds up to n:
                                  one tuple = the statement fixes the letters; several = only the ink can say which stands
Printing:                         show(parse(s))
From the page:                    from_tex(r"$\overline{A} \lor B$") gives "~(A) | B" for a plain propositional formula of
                                  text.md and None for anything else.  It knows nothing of his dots, of brackets left
                                  out or of what a letter stands for: look at what it returns before you use it.

Use it from a script in your folder:   import sys; sys.path.insert(0, "tools"); from logic import *
"""
import itertools, re

OR_FIRST = False      # True: "|" binds closer than "&", as on Bernays's pages

TOK = re.compile(r"\s*(<->|->|[~&|(),.=]|[A-Za-z][A-Za-z0-9_']*)")


def parse(s):
    toks = []; i = 0; s = s.strip()
    while i < len(s):
        m = TOK.match(s, i)
        if not m:
            raise ValueError(f"cannot read {s[i:i + 12]!r} in {s!r}")
        toks.append(m.group(1)); i = m.end()
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def take(t=None):
        x = peek()
        if x is None or (t is not None and x != t):
            raise ValueError(f"expected {t or 'more'} at token {pos[0]} of {s!r}")
        pos[0] += 1; return x

    def iff():
        f = imp()
        while peek() == "<->":
            take(); f = ("iff", f, imp())
        return f

    def imp():
        f = dis()
        if peek() == "->":
            take(); return ("imp", f, imp())
        return f

    lo, hi = (("&", "and"), ("|", "or")) if OR_FIRST else (("|", "or"), ("&", "and"))

    def dis():
        f = con()
        while peek() == lo[0]:
            take(); f = (lo[1], f, con())
        return f

    def con():
        f = unary()
        while peek() == hi[0]:
            take(); f = (hi[1], f, unary())
        return f

    def unary():
        t = peek()
        if t == "~":
            take(); return ("not", unary())
        if t in ("all", "ex"):
            take(); v = take(); take("."); return (t, v, iff())
        if t == "(":
            take(); f = iff(); take(")"); return f
        name = take()
        if not re.match(r"[A-Za-z]", name):
            raise ValueError(f"unexpected {name!r} in {s!r}")
        if peek() == "(":
            take(); args = [take()]
            while peek() == ",":
                take(); args.append(take())
            take(")"); return ("pred", name, tuple(args))
        if peek() == "=":
            take(); return ("eq", name, take())
        return ("var", name)

    f = iff()
    if pos[0] != len(toks):
        raise ValueError(f"left over at token {pos[0]} of {s!r}")
    return f


def _f(x):
    return parse(x) if isinstance(x, str) else x


def show(f):
    f = _f(f); k = f[0]
    if k == "var":
        return f[1]
    if k == "pred":
        return f"{f[1]}({','.join(f[2])})"
    if k == "eq":
        return f"{f[1]} = {f[2]}"
    if k == "not":
        return "~" + (show(f[1]) if f[1][0] in ("var", "pred", "not") else f"({show(f[1])})")
    if k in ("all", "ex"):
        return f"{k} {f[1]}. {show(f[2])}"
    op = {"and": "&", "or": "|", "imp": "->", "iff": "<->"}[k]
    return " ".join([show(f[1]) if f[1][0] in ("var", "pred", "not") else f"({show(f[1])})", op,
                     show(f[2]) if f[2][0] in ("var", "pred", "not") else f"({show(f[2])})"])


def atoms(f):
    f = _f(f)
    if f[0] == "var":
        return {f[1]}
    if f[0] in ("pred", "eq"):
        return set()
    return set().union(*[atoms(x) for x in f[1:] if isinstance(x, tuple)])


def value(f, v):
    """Two-valued value of a propositional formula under the assignment v (name -> True/False)."""
    f = _f(f); k = f[0]
    if k == "var":
        return bool(v[f[1]])
    if k == "not":
        return not value(f[1], v)
    if k == "and":
        return value(f[1], v) and value(f[2], v)
    if k == "or":
        return value(f[1], v) or value(f[2], v)
    if k == "imp":
        return (not value(f[1], v)) or value(f[2], v)
    if k == "iff":
        return value(f[1], v) == value(f[2], v)
    raise ValueError("value() is for propositional formulas; use valid_upto for predicates and quantifiers")


def _assignments(names):
    names = sorted(names)
    for bits in itertools.product((True, False), repeat=len(names)):
        yield dict(zip(names, bits))


def counter(s):
    """An assignment under which s is false, or None if s is a tautology."""
    f = _f(s)
    return next((v for v in _assignments(atoms(f)) if not value(f, v)), None)


def taut(s):
    return counter(s) is None


def contradiction(s):
    return taut(("not", _f(s)))


def equiv(s, t):
    return taut(("iff", _f(s), _f(t)))


def follows(premises, s):
    """Does s follow from the premises (propositional)?"""
    f = _f(s)
    for p in reversed([_f(p) for p in premises]):
        f = ("imp", p, f)
    return taut(f)


def subst(s, m):
    """Put formulas for propositional variables: subst("A -> B", {"A": "C & D"})."""
    f = _f(s); m = {k: _f(v) for k, v in m.items()}

    def go(f):
        if f[0] == "var":
            return m.get(f[1], f)
        if f[0] in ("pred", "eq"):
            return f
        if f[0] in ("all", "ex"):
            return (f[0], f[1], go(f[2]))
        return (f[0],) + tuple(go(x) for x in f[1:])
    return go(f)


def instance_of(s, schema):
    """Is s the schema with formulas put for its variables?  Returns the substitution (as strings) or None."""
    b = {}

    def go(p, f):
        if p[0] == "var":
            if p[1] in b:
                return b[p[1]] == f
            b[p[1]] = f; return True
        return p[0] == f[0] and len(p) == len(f) and all(go(x, y) if isinstance(x, tuple) and x and isinstance(x[0], str) and x[0] in
                                                         ("var", "not", "and", "or", "imp", "iff", "pred", "eq", "all", "ex") else x == y
                                                         for x, y in zip(p[1:], f[1:]))
    return {k: show(v) for k, v in b.items()} if go(_f(schema), _f(s)) else None


def mp(a, a_imp_b, b):
    """Is b got from a and a_imp_b by the rule of detachment (the three as they stand, sign for sign)?"""
    return _f(a_imp_b) == ("imp", _f(a), _f(b))


def matrix_value(f, v, tables):
    """Value in a many-valued table.  tables: {"not": {x: y}, "imp": {(x, y): z}, "and": ..., "or": ..., "iff": ...};
    a connective without a table is defined from the others in the usual way if it can be (say so in your note)."""
    f = _f(f); k = f[0]
    if k == "var":
        return v[f[1]]
    if k == "not":
        return tables["not"][matrix_value(f[1], v, tables)]
    if k not in tables:
        raise ValueError(f"no table for {k}")
    return tables[k][(matrix_value(f[1], v, tables), matrix_value(f[2], v, tables))]


def matrix_taut(s, tables, designated, values):
    """None if s takes a designated value under every assignment of the values, otherwise the first assignment
    under which it does not (with the value it takes)."""
    f = _f(s); names = sorted(atoms(f)); designated = set(designated)
    for vals in itertools.product(list(values), repeat=len(names)):
        v = dict(zip(names, vals)); x = matrix_value(f, v, tables)
        if x not in designated:
            return v, x
    return None


def _signature(f, bound=()):
    preds = {}; free = set()
    k = f[0]
    if k == "pred":
        preds[f[1]] = len(f[2]); free |= {a for a in f[2] if a not in bound}
    elif k == "eq":
        free |= {a for a in f[1:] if a not in bound}
    elif k in ("all", "ex"):
        p, fr = _signature(f[2], bound + (f[1],)); preds.update(p); free |= fr
    elif k != "var":
        for x in f[1:]:
            p, fr = _signature(x, bound); preds.update(p); free |= fr
    return preds, free


def holds(f, dom, interp, env):
    """Truth of f in a finite structure: interp maps a predicate to a set of tuples and a propositional variable
    to True/False; env maps individual variables to elements."""
    f = _f(f); k = f[0]
    if k == "var":
        return bool(interp[f[1]])
    if k == "pred":
        return tuple(env[a] for a in f[2]) in interp[f[1]]
    if k == "eq":
        return env[f[1]] == env[f[2]]
    if k == "not":
        return not holds(f[1], dom, interp, env)
    if k == "and":
        return holds(f[1], dom, interp, env) and holds(f[2], dom, interp, env)
    if k == "or":
        return holds(f[1], dom, interp, env) or holds(f[2], dom, interp, env)
    if k == "imp":
        return (not holds(f[1], dom, interp, env)) or holds(f[2], dom, interp, env)
    if k == "iff":
        return holds(f[1], dom, interp, env) == holds(f[2], dom, interp, env)
    if k == "all":
        return all(holds(f[2], dom, interp, {**env, f[1]: d}) for d in dom)
    if k == "ex":
        return any(holds(f[2], dom, interp, {**env, f[1]: d}) for d in dom)
    raise ValueError(k)


def _structures(f, n, limit):
    preds, free = _signature(f); props = sorted(atoms(f)); dom = list(range(n)); free = sorted(free)
    size = 2 ** len(props) * n ** len(free)
    for p, ar in preds.items():
        size *= 2 ** (n ** ar)
    if size > limit:
        raise ValueError(f"{size} structures on {n} elements is over the limit {limit}: fix some predicates yourself and use holds()")
    names = sorted(preds); tuples = {p: list(itertools.product(dom, repeat=preds[p])) for p in names}
    for bits in itertools.product(*[itertools.product((False, True), repeat=len(tuples[p])) for p in names]):
        interp = {p: {t for t, b in zip(tuples[p], bs) if b} for p, bs in zip(names, bits)}
        for pv in itertools.product((False, True), repeat=len(props)):
            interp.update(zip(props, pv))
            for ev in itertools.product(dom, repeat=len(free)):
                yield dom, dict(interp), dict(zip(free, ev))


def valid_upto(s, n, limit=2_000_000):
    """None if s holds in every structure with 1 to n elements (free variables taken as arbitrary), otherwise the
    first countermodel (number of elements, interpretation, values of the free variables)."""
    f = _f(s)
    for k in range(1, n + 1):
        for dom, interp, env in _structures(f, k, limit):
            if not holds(f, dom, interp, env):
                return k, interp, env
    return None


def satisfiable_upto(s, n, limit=2_000_000):
    """A structure with 1 to n elements in which s holds, or None."""
    f = _f(s)
    for k in range(1, n + 1):
        for dom, interp, env in _structures(f, k, limit):
            if holds(f, dom, interp, env):
                return k, interp, env
    return None


def places(s):
    """The predicate occurrences of a formula all of whose arguments are bound variables, in the order of writing:
    a list of (path into the tree, predicate, arguments as written, the variables bound at that place)."""
    out = []

    def walk(f, bound, path):
        k = f[0]
        if k == "pred":
            if f[2] and all(a in bound for a in f[2]):
                out.append((path, f[1], tuple(f[2]), tuple(dict.fromkeys(bound))))
        elif k in ("all", "ex"):
            walk(f[2], bound + (f[1],), path + (2,))
        elif k not in ("var", "eq"):
            for i, x in enumerate(f[1:], 1):
                walk(x, bound, path + (i,))

    walk(_f(s), (), ())
    return out


def _put(f, path, args):
    if not path:
        return ("pred", f[1], tuple(args))
    j = path[0]
    return f[:j] + (_put(f[j], path[1:], args),) + f[j + 1:]


def letters_open(s, n=2, limit=2_000_000):
    """What a statement leaves open in its letters.  For every place of places(s): the argument tuples, over the
    variables bound there, with which the formula holds in every structure with 1 to n elements.  Returns a list of
    (number of the place, predicate, arguments as written, [tuples that hold]).
    For a statement that holds, a place with one tuple is fixed by the statement: there a proof can choose between
    two readings that the ink allows.  A place with several tuples is not fixed: the statement is true with each of
    them, so no proof can say which one stands on the page, and only the ink can.  For a statement that fails, the
    tuples listed are the readings of that one place that would make it hold.
    (No countermodel up to n is not a proof: a tuple listed may still fail on a larger domain.)"""
    f = _f(s); out = []
    for i, (path, name, args, bound) in enumerate(places(f), 1):
        keep = [t for t in itertools.product(bound, repeat=len(args)) if valid_upto(_put(f, path, t), n, limit) is None]
        out.append((i, name, args, keep))
    return out


_TEX = re.compile(r"\\(?:mathfrak|frak)\s*\{\s*([A-Za-z])\s*\}|\\fr([A-Za-z])(?![A-Za-z])|\\([A-Za-z]+)|\\(.)|([A-Za-z])|(.)", re.S)
_TEXOP = {"to": "->", "seq": "->", "rightarrow": "->", "supset": "->", "vee": "|", "lor": "|", "wedge": "&", "land": "&",
          "sim": "<->", "leftrightarrow": "<->", "quad": " ", "qquad": " ", "big": "", "Big": "", "bigl": "", "bigr": "",
          "Bigl": "", "Bigr": "", "left": "", "right": ""}


def from_tex(s):
    """A plain propositional formula as text.md writes it, in the syntax of this checker; None if it is anything else."""
    s = s.strip(); m = re.fullmatch(r"[^$]{0,2}\$(.*)\$[^$]{0,2}", s, re.S)
    if m:
        s = m.group(1)
    elif "$" in s:
        return None
    toks = [m.groups() for m in _TEX.finditer(s)]; pos = [0]

    def group(stop):
        out = []
        while pos[0] < len(toks):
            fr1, fr2, cmd, esc, let, ch = toks[pos[0]]; pos[0] += 1
            if fr1 or fr2:
                out.append("f" + (fr1 or fr2)); name = True
            elif cmd == "overline":
                while pos[0] < len(toks) and (toks[pos[0]][5] or "x").isspace():
                    pos[0] += 1
                if pos[0] < len(toks) and toks[pos[0]][5] == "{":
                    pos[0] += 1; inner = group("}")
                else:
                    inner = group(1)
                if inner is None:
                    return None
                out.append("~(" + inner + ")")
            elif cmd is not None:
                if cmd not in _TEXOP:
                    return None
                out.append(" " + _TEXOP[cmd] + " ")
            elif esc is not None:
                if esc in ",;! ":
                    out.append(" ")
                elif esc == "&":
                    out.append(" & ")
                elif esc in "{}":
                    out.append("(" if esc == "{" else ")")
                else:
                    return None
            elif let:
                out.append(let)
            elif ch == stop:
                return "".join(out)
            elif ch in "([":
                out.append("(")
            elif ch in ")]":
                out.append(")")
            elif ch == "&":
                out.append(" & ")
            elif ch.isspace():
                out.append(" ")
            elif ch in "_'" or ch.isdigit():
                out.append("" if ch == "_" else ch)
            else:
                return None
            if stop == 1 and out and out[-1].strip():
                return "".join(out)
        return "".join(out) if stop is None else None
    f = group(None)
    if f is None or not f.strip():
        return None
    f = re.sub(r"\s+", " ", f).strip()
    try:
        t = parse(f)
    except ValueError:
        return None

    def plain(t):
        return t[0] == "var" or (t[0] in ("not", "and", "or", "imp", "iff") and all(plain(x) for x in t[1:]))
    return f if plain(t) else None
