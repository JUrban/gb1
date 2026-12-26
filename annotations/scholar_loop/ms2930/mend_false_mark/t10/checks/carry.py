"""Step 1 of answer_v2.md carried out: a derivation with substitutions at any place becomes one in which every
line is an instance of an axiom or a detachment.  A substitution line is a node (conclusion, "sub", proof, t)."""
from conserv import inst, variables, AX

def after(s, t):
    """the substitution 'first t, then s'"""
    r = dict(s); r.update({v: inst(f, s) for v, f in t.items()}); return r

def judge(p, allowed):
    """number of lines if every line is an axiom instance, a detachment or a substitution made on a line, else None"""
    seen, st = set(), [p]
    while st:
        q = st.pop()
        if id(q) in seen: continue
        seen.add(id(q))
        if q[1] == "ax":
            if q[2] not in allowed or inst(AX[q[2]], q[3]) != q[0]: return None
        elif q[1] == "mp":
            if q[3][0] != ("imp", q[2][0], q[0]): return None
            st += [q[2], q[3]]
        elif q[1] == "sub":
            if inst(q[2][0], q[3]) != q[0]: return None
            st.append(q[2])
        else: return None
    return len(seen)

def carry(p, s=None):
    """claim (*) of step 1, by its three cases: from a derivation p of X one of sX without substitution lines"""
    memo = {}
    def go(q, s):
        s = {v: f for v, f in s.items() if f != ("var", v)}
        key = (id(q), tuple(sorted(s.items())))
        if key not in memo:
            if q[1] == "ax": r = (inst(q[0], s), "ax", q[2], after(s, q[3]))
            elif q[1] == "mp": r = (inst(q[0], s), "mp", go(q[2], s), go(q[3], s))
            else: r = go(q[2], after(s, q[3]))
            memo[key] = r
        return memo[key]
    return go(p, s or {})

def late(p):
    """is some substitution made on a line that was obtained by detachment (and does it change the line)?"""
    seen, st = set(), [p]
    while st:
        q = st.pop()
        if id(q) in seen: continue
        seen.add(id(q))
        if q[1] == "sub":
            if q[2][1] == "mp" and q[0] != q[2][0]: return True
            st.append(q[2])
        elif q[1] == "mp": st += [q[2], q[3]]
    return False

def unify(a, b):
    """most general substitution (idempotent) that makes a and b equal, or None"""
    s, st = {}, [(a, b)]
    while st:
        x, y = st.pop(); x, y = inst(x, s), inst(y, s)
        if x == y: continue
        if y[0] == "var" and x[0] != "var": x, y = y, x
        if x[0] == "var":
            if x[1] in variables(y): return None
            o = {x[1]: y}; s = {v: inst(f, o) for v, f in s.items()}; s[x[1]] = y
        elif x[0] == y[0] and len(x) == len(y): st += list(zip(x[1:], y[1:]))
        else: return None
    return s
