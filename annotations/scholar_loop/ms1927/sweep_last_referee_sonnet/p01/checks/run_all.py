"""Referee's own checks for R106. Run: /project/rocm-venv/bin/python -I -B checks/run_all.py
Independent of the first reader's code. El is a tuple ext: ext[y] = bit mask of the elements of y."""
import itertools

res = []


def check(ok, text):
    res.append(bool(ok))
    print(f"J{len(res):02d} {'PASS' if ok else 'FAIL'} {text}")


def rels(n):
    return itertools.product(range(1 << n), repeat=n)


def parts(m):
    s = m
    while True:
        yield s
        if not s:
            return
        s = (s - 1) & m


def union_of(e, fam, n):
    u = 0
    for y in range(n):
        if fam >> y & 1:
            u |= e[y]
    return u


def sep(e):
    have = set(e)
    return all(p in have for a in e for p in parts(a))


def union_set(e, n):
    have = set(e)
    return all(union_of(e, a, n) in have for a in e)


def free_union(e, n):
    have = set(e)
    return all(union_of(e, f, n) in have for f in range(1 << n))


def adj(e, n):
    have = set(e)
    return all(a | 1 << x in have for a in e for x in range(n) if not a >> x & 1)


M = {n: list(rels(n)) for n in (1, 2, 3, 4)}
SEP = {n: [e for e in M[n] if sep(e)] for n in M}

check(all(any(union_set(e, n) for e in SEP[n]) for n in M),
      "step 1: separation + union of the elements of a set have models with 1..4 things")
check(all(any(free_union(e, n) for e in SEP[n]) for n in M),
      "step 4 limit: separation + UNRESTRICTED union (no 1b) also has models with 1..4 things")
check(not any(adj(e, n) for n in M for e in SEP[n]),
      "step 5: no relation on 1..4 things has separation and 1b")
check(all(
      not (a >> b & 1) for n in M for e in SEP[n] for a in e for b in range(n)
      if e[b] == sum(1 << x for x in range(n) if a >> x & 1 and not e[x] >> x & 1)),
      "step 3: in every separation model on 1..4 things, {x in a: x not in x} is not in a")

# hereditarily finite sets as real nested sets, against the binary coding
V = [frozenset()]
levels = []
for r in range(4):
    V = [frozenset(c) for k in range(len(V) + 1) for c in itertools.combinations(V, k)]
    levels.append(V)
V4, V5 = levels[2], levels[3]
memo = {}


def code(s):
    if s not in memo:
        memo[s] = sum(1 << code(y) for y in s)
    return memo[s]


check(len(V5) == 65536 and sorted(code(s) for s in V5) == list(range(65536)),
      "lemma (*): coding is a bijection from the 65536 sets of rank <= 4 onto 0..65535, elements matching")


def U(a):
    return frozenset(x for y in a for x in y)


def P(a):
    l = list(a)
    return frozenset(frozenset(c) for k in range(len(l) + 1) for c in itertools.combinations(l, k))


S4, S5 = set(V4), set(V5)
check(all(U(a) in S4 and all(p in S4 for p in P(a)) and P(a) in S5 and all((a | {x}) in S5 for x in V4)
          for a in V4), "step 2: separation, union, power set, adjunction on the 16 sets of rank <= 3, as real sets")


def bits(a):
    return [i for i in range(a.bit_length()) if a >> i & 1]


def choice_ok(a):
    fam = bits(a)
    if any(f == 0 for f in fam) or any(f & g for f, g in itertools.combinations(fam, 2)):
        return True
    c = 0
    for f in fam:
        c |= f & -f
    return all(bin(c & f).count("1") == 1 for f in fam)


check(all(choice_ok(a) for a in range(1 << 16)), "step 2: representatives exist for disjoint non-empty sets, codes < 65536")

nat = [0]
for _ in range(4):
    nat.append(nat[-1] | 1 << nat[-1])
check(all(nat[i + 1] > nat[i] and not nat[i] >> nat[i] & 1 for i in range(4)) and nat[:5] == [0, 1, 3, 11, 2059],
      "step 2/6: x+(x) from 0 gives strictly growing codes 0,1,3,11,2059, so no code satisfies axiom 5")


# the first reader's K11 assertion with a wrong 'parts' routine
def wrong_parts(a):
    return range(1 << len(bits(a)))


def S(xs):
    return sum(1 << x for x in set(xs))


k11 = (all(S(bits(b)) == b and b <= a for a in range(1024) for b in wrong_parts(a))
       and all(len(set(wrong_parts(a))) == 2 ** len(bits(a)) for a in range(1024)))
check(k11 and any(b & ~5 for b in wrong_parts(5)),
      "first reader's K11 assertion still holds when the listed numbers are not parts of a (too weak)")

print(f"{sum(res)} of {len(res)} checks pass")
