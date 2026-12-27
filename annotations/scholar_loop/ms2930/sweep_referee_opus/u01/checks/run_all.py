"""Referee's own checks for R251 to R253; no code of the first reader is used.
A structure: n things, A = set of A-things, el[c] = bit mask of the things that stand in epsilon to c.
Identity is real identity (so 108 r21 holds)."""
from itertools import product


def typing(n, A, el):          # 108 r22, bracket: x e y -> A(x) & A(y)
    return all((el[c] & ~A) == 0 and (el[c] == 0 or A >> c & 1) for c in range(n))


def things(n, A):
    return [i for i in range(n) if A >> i & 1]


def nulls(n, A, el):           # 1): A-things with no A-thing as element
    return [c for c in things(n, A) if el[c] & A == 0]


def adj(n, A, el):             # 2): x e k <-> x e g or x = h, for all things x
    T = things(n, A)
    ext = {el[k] for k in T}
    return all(el[g] | 1 << h in ext for g in T for h in T)


def adj_null(n, A, el, h):     # only the instance 0+(h) of 2), for every null thing
    ext = {el[k] for k in things(n, A)}
    return all(el[g] | 1 << h in ext for g in nulls(n, A, el))


def exten(n, A, el):           # 108 r23 for A-things (left to right is trivial for identity)
    T = things(n, A)
    return len({el[c] for c in T}) == len(T)


def unit(n, A, el, a):         # some A-thing has a as its only element
    return any(el[c] == 1 << a for c in things(n, A))


def same_sets(n, el, a, b):
    return all((el[x] >> a & 1) == (el[x] >> b & 1) for x in range(n))


def structures(top):
    for n in range(1, top + 1):
        for A in range(1 << n):
            for el in product(range(1 << n), repeat=n):
                yield n, A, el


out = []


def rep(k, ok, text):
    print(k, 'PASS' if ok else 'FAIL', text)


# J01: the corollary itself, instance by instance.  Full 2) has no finite model with 1),
# so only the instance 0+(a) that the proof uses is assumed: then finite cases are not vacuous.
seen = bad = full = 0
for n, A, el in structures(3):
    if not typing(n, A, el) or not nulls(n, A, el):
        continue
    full += adj(n, A, el)
    for a in things(n, A):
        if adj_null(n, A, el, a):
            seen += 1
            bad += not unit(n, A, el, a)
rep('J01', seen > 0 and bad == 0, f'typing, 1), instance 0+(a) of 2) give (a): {seen} cases to 3 things, {bad} fail')

# J02: hereditarily finite sets by code; c = 0+(a) has exactly a as element
ok = all([x for x in range(300) if (0 | 1 << a) >> x & 1] == [a] for a in range(200))
clo = all(((g | 1 << h) >> x & 1) == ((g >> x & 1) or x == h) for g in range(64) for h in range(64) for x in range(70))
rep('J02', ok and clo, 'coded finite sets: 2) holds for g, h < 64 and 0+(a) = {a} for a < 200')

# J03: typing is needed in the step "x e 0 is false": drop it and the instance no longer gives (a)
cx = None
for n, A, el in structures(3):
    if nulls(n, A, el) and exten(n, A, el):
        for a in things(n, A):
            if adj_null(n, A, el, a) and not unit(n, A, el, a) and not typing(n, A, el):
                cx = cx or (n, A, el, a)
rep('J03', cx is not None, f'without the typing the step fails: n, A, elements, a = {cx}')

# J04: at most one thing with a as sole element, from r23 alone (no typing)
bad = seen = 0
for n, A, el in structures(3):
    if exten(n, A, el):
        for a in things(n, A):
            c = [x for x in things(n, A) if el[x] == 1 << a]
            seen += len(c)
            bad += len(c) > 1
rep('J04', seen > 0 and bad == 0, f'r23 alone: (a) is unique ({seen} cases, {bad} fail)')

# J05: uniqueness of 0 does not follow from r23 and 1) alone
cx = None
for n, A, el in structures(3):
    if exten(n, A, el) and len(nulls(n, A, el)) > 1:
        cx = (n, A, el)
        break
rep('J05', cx is not None, f'r23 without typing: two different things satisfy 1): n, A, elements = {cx}')

# J06: with the typing it does
bad = seen = 0
for n, A, el in structures(3):
    if exten(n, A, el) and typing(n, A, el) and nulls(n, A, el):
        seen += 1
        bad += len(nulls(n, A, el)) != 1
rep('J06', seen > 0 and bad == 0, f'r23 with typing: 0 is unique ({seen} cases, {bad} fail)')

# J07: the two-thing model of the answer, p = {p}, q = {p, q}
el = (1, 3)
ok = (typing(2, 3, el) and adj(2, 3, el) and exten(2, 3, el) and not nulls(2, 3, el)
      and not same_sets(2, el, 0, 1) and unit(2, 3, el, 0) and not unit(2, 3, el, 1))
rep('J07', ok, 'model p={p}, q={p,q}: typing, r22, r23, 2) hold, 1) fails, only (q) is missing')

# J08: remark on r22, one pair at a time: a unit set of a is enough
bad = seen = 0
for n, A, el in structures(3):
    for a in things(n, A):
        if unit(n, A, el, a):
            for b in things(n, A):
                if same_sets(n, el, a, b):
                    seen += 1
                    bad += a != b
rep('J08', seen > 0 and bad == 0, f'(a) exists and a, b lie in the same sets: a = b ({seen} cases, {bad} fail)')

# J09: the remark really needs 1): four things, all with a and b as elements
el = (0b0011, 0b0111, 0b1011, 0b1111)
ok = (typing(4, 15, el) and adj(4, 15, el) and exten(4, 15, el) and not nulls(4, 15, el)
      and same_sets(4, el, 0, 1))
rep('J09', ok, 'four-thing model: typing, r21, r23, 2) hold, 1) fails, things 0 and 1 lie in the same sets')

# J10: 1), 2) and the typing have no model to 3 things, so a joint finite test would be empty
rep('J10', full == 0, f'typing, 1) and full 2) together: {full} models to 3 things')
