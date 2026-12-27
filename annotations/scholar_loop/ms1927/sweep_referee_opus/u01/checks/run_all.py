"""Referee's own checks for R002; no code of the first reader is used.
J01-J05 are complete decisions, not samples: each negated claim either speaks of one monadic
property (quantifier depth 2 with =), so cells of size 0,1,>=2 suffice (domain <= 4), or is a
purely existential sentence with at most 4 constants (domain <= 4)."""
import itertools
res = []
def J(name, ok, text):
    res.append(bool(ok))
    print(name, 'PASS' if ok else 'FAIL', text)
def subsets(D):
    D = list(D)
    return [frozenset(x for i, x in enumerate(D) if b >> i & 1) for b in range(2 ** len(D))]

# one property Q on a domain: "one and only one" against existence and uniqueness
def only_one(Q, D): return any(m in Q and all(k == m for k in D if k in Q) for m in D)
def exists(Q, D): return any(m in Q for m in D)
def unique(Q, D): return all(m == k for m in D for k in D if m in Q and k in Q)
cases = [(Q, range(n)) for n in range(1, 5) for Q in subsets(range(n))]
J('J01', all(not only_one(Q, D) or (exists(Q, D) and unique(Q, D)) for Q, D in cases),
  'one and only one -> existence and uniqueness, every property, domains 1-4 (complete)')
J('J02', all(not (exists(Q, D) and unique(Q, D)) or only_one(Q, D) for Q, D in cases),
  'existence and uniqueness -> one and only one, every property, domains 1-4 (complete)')

# relations: rows as bit masks, F[n] = set of followers of n
ok1 = ok2 = ok3 = ok4 = True
cnt = 0
for n in range(1, 5):
    D = range(n)
    for F in itertools.product(range(2 ** n), repeat=n):
        cnt += 1
        ax1 = all(bin(r).count('1') == 1 for r in F)
        e1 = all(F); u1 = all(not (r >> m & 1 and r >> k & 1) or m == k for r in F for m in D for k in D)
        ok1 &= ax1 == (e1 and u1)
        none = [m for m in D if not any(r >> m & 1 for r in F)]
        ok2 &= (len(none) == 1) == (bool(none) and all(a == b for a in none for b in none))
        three = all(m != l for a in D for b in D if a != b for m in D if F[a] >> m & 1 for l in D if F[b] >> l & 1)
        inj = all(a == b for a in D for b in D for m in D if F[a] >> m & 1 and F[b] >> m & 1)
        ok3 &= three == inj
        if ax1:   # the operation ' exists; one-to-one as a function
            s = [r.bit_length() - 1 for r in F]
            ok4 &= three == (len(set(s)) == n)
J('J03', ok1 and ok2, 'axioms 1) and 2) on the relation itself = their two parts, all %d relations on 1-4 things' % cnt)
J('J04', ok3, 'axiom 3) as worded = no two things share a follower, all %d relations (complete)' % cnt)
J('J05', ok4, "with 1): axiom 3) = the operation ' is one-to-one, all relations on 1-4 things")

# function instead of relation
fun1 = fun2 = True; witness = None
for n in range(1, 5):
    for s in itertools.product(range(n), repeat=n):
        graph = {(a, s[a]) for a in range(n)}
        fun1 &= all(sum((a, m) in graph for m in range(n)) == 1 for a in range(n))
        free = [m for m in range(n) if m not in s]
        if len(free) >= 2 and witness is None: witness = (s, free)
J('J06', fun1, 'graph of every function on 1-4 things satisfies both halves of 1)')
J('J07', witness is not None and witness[1] == [1, 2],
  'smallest function with two unfollowed things has 3 things and is constant: %s' % (witness,))

# predicate form and set form of 4), with separate families of predicates and of sets
def ind(fam, s, one): return all(len(S) == len(s) for S in fam if one in S and all(s[x] in S for x in S))
# direct double loop for 2 things, by the definition, no masks
dirok = True; gap = 0
subs = subsets(range(2)); fams = subsets(range(4))
for s in itertools.product(range(2), repeat=2):
    for a in fams:
        for b in fams:
            Ps = [subs[i] for i in a]; Ss = [subs[i] for i in b]
            p, q = ind(Ps, s, 0), ind(Ss, s, 0)
            if a <= b and q and not p: dirok = False
            if b <= a and p and not q: dirok = False
            if not a <= b and q and not p: gap += 1
J('J08', dirok,
  '4): each form gives the other when every predicate has its set / every set its predicate, all 1024 cases on 2 things')
J('J09', gap > 0, 'without the assumption the step sets -> predicates fails (%d pairs of families on 2 things), so it had to be stated' % gap)

# the two false formulas of K08 really are false somewhere
D = range(2); F = (3, 3)
J('J10', all(F) and not all(bin(r).count('1') == 1 for r in F),
  'two followers for everything: existence holds, 1) and its uniqueness fail')
print(sum(res), 'of', len(res), 'pass')
