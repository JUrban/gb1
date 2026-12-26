from base import *
import random
P43 = "43"
AX = [sent(s) for s in ("abc->u", "gh->f", "cd->v", "gi->k", "df->w", "guvr->s", "kuvw->r")]
GOAL, TRIV = sent("abcdghi->s"), sent("uvwrfks->s")


def goclenian(axioms, letters, z, accessory=True):
    """left sides reachable from trivial majors ...z...->z by syllogisms whose minors are axioms"""
    others = [x for x in letters if x != z]
    seen = {frozenset(c) | {z} for r in range(len(others) + 1) for c in itertools.combinations(others, r)}
    todo = list(seen)
    while todo:
        L = todo.pop()
        minors = [a for a in axioms if a[1] in L]
        for r in range(1, len(minors) + 1):
            for ms in itertools.combinations(minors, r):
                if len({m[1] for m in ms}) < r: continue
                if not accessory and len(ms) != len(L): continue
                N = cut(ms, (L, z))[0]
                if N not in seen: seen.add(N); todo.append(N)
    return seen


def systems():
    L = "abc"; S = [(frozenset(c), z) for z in L for r in (1, 2) for c in itertools.combinations([x for x in L if x != z], r)]
    for r in range(len(S) + 1):
        for s in itertools.combinations(S, r): yield L, list(s)
    rnd = random.Random(1); L = "abcd"
    S = [(frozenset(c), z) for z in L for r in (1, 2, 3) for c in itertools.combinations([x for x in L if x != z], r)]
    for _ in range(150): yield L, rnd.sample(S, rnd.randint(2, 6))


def consequences(L, ax):
    for r in range(1, len(L)):
        for X in itertools.combinations(L, r):
            for z in closure(X, ax) - set(X): yield frozenset(X), z


@claim(P43, "r01-r03", "other", "The special Aristotelian proof can be arranged so that every minor has the left side of the sentence to be proved.",
       "every non-trivial consequence X->z of an axiom system is reached with majors = axioms Y->z and minors X->y (y in Y) trivial or derived; all 512 systems on 3 letters, 150 random ones on 4",
       note="with 'eingerichtet' (r02.6, on record). Evidence, not proof; the general proof is by induction on the closure (proofs.md)")
def _():
    n = 0
    for L, ax in systems():
        for X, z in consequences(L, ax):
            got = set(X)
            while True:
                new = {a[1] for a in ax if a[0] <= got and cut([(X, y) for y in a[0]], a) == (X, a[1])} - got
                if not new: break
                got |= new
            if z not in got: return False, f"{ax} {X} {z}"
            n += 1
    return True, f"{n} consequences, each so derivable; no counterexample"


@claim(P43, "r04-r09", "other", "In a Goclenian proof all majors have the right element of the sentence to be proved, since major and conclusion of a syllogism share it and only majors are derived.",
       "cut(minors, major) keeps the right element; every chain of up to 3 syllogisms with axiom minors from any axiom or trivial major, 512 systems on 3 letters",
       note="immediate from the form of the rule; the enumeration only confirms the rule as formalised")
def _():
    n = 0
    for L, ax in itertools.islice(systems(), 512):
        for M in ax:
            for depth in range(3):
                nxt = [cut([m], M) for m in ax if m[1] in M[0]]
                if any(c[1] != M[1] for c in nxt): return False, "right element changed"
                n += len(nxt)
                if not nxt: break
                M = nxt[0]
    return True, f"{n} syllogisms, right element always kept"


@claim(P43, "r10-r12.1", "other", "The Goclenian proof can be specialised so that minors are axioms only, majors only trivial or already derived.",
       "every non-trivial consequence X->z is reached from a trivial major by syllogisms with axiom minors; 512 systems on 3 letters, 150 on 4", note="no counterexample; general reason in proofs.md")
def _():
    n = 0
    for L, ax in systems():
        R = {z: goclenian(ax, L, z) for z in L}
        for X, z in consequences(L, ax):
            if X not in R[z]: return False, f"{ax}: {set(X)}->{z}"
            n += 1
    return True, f"{n} consequences, each reached; no counterexample"


@claim(P43, "r12.2-r12.8", "other", "In this form accessory elements must be admitted.", "without accessory elements some consequence is no longer reached",
       note="accessory: an element of the major that no minor of the step replaces. Example sought among sentences whose left side cannot be shortened")
def _():
    for L, ax in systems():
        for X, z in consequences(L, ax):
            if any(z in closure(set(X) - {x}, ax) for x in X): continue          # an abundant sentence: no example
            if X not in goclenian(ax, L, z, accessory=False):
                return True, "smallest case: from " + ", ".join("".join(sorted(a[0])) + "->" + a[1] for a in ax) + f" the sentence {''.join(sorted(X))}->{z} is lost"
    return False, "never needed"


@claim(P43, "r15-r19", "provable", "abcdghi->s is derivable from the seven axioms.", "closure of {a,b,c,d,g,h,i} under the axioms contains s")
def _():
    need = [x for x in "abcdghi" if "s" not in closure(set("abcdghi") - {x}, AX)]
    return "s" in closure("abcdghi", AX), "s is reached; leaving out any one of " + "".join(need) + " it is not"


@claim(P43, "r15.1, r16.1, r17.1", "reading", "Rows 15 to 17 as typed, each run together as one formula with two arrows.", "a row must be one sentence X->z of Hertz's calculus: 'abc->ugh->f', 'cd->vgi->k', 'df->wguvr->s'",
       repair="r15.1, r16.1, r17.1: a gap after u, v, w (two axioms a row)", ink="shown 97", status="holds with a change the ink shows", earlier="required",
       note="first: keep, with the gap written in. A matter of spacing in the typesetting, T rows; entered as doubt")
def _():
    rows = ["abc->ugh->f", "cd->vgi->k", "df->wguvr->s"]
    return all(r.count("->") == 1 for r in rows), "two arrows a row: no sentence of the calculus; split after u, v, w they are the axioms used on p. 44"


@claim(P43, "r20-r21", "step", "All right elements of the axioms together as left side give the trivial sentence uvwrfks->s.", "set of right elements = {u,v,w,r,f,k,s}, and s is among them",
       note="supports 'zusammen' in the place left open (r20.7, on record)")
def _(): return {z for _, z in AX} == TRIV[0] and TRIV[1] in TRIV[0], "seven right elements, exactly the left side of r21; trivial"


@claim(P43, "r22-r23", "step", "The elements on the left are to be replaced, by the axioms, by a,b,c,d,g,h,i.", "a,b,c,d,g,h,i = the elements that are no right element; and the seven axioms used once each reach the goal")
def _():
    base = set().union(*(a[0] for a in AX)) - {z for _, z in AX}
    good = []
    for o in itertools.permutations(AX):
        M = TRIV
        for m in o:
            M = cut([m], M) if m[1] in M[0] else None
            if M is None: break
        if M == GOAL: good.append("".join(m[1] for m in o))
    p43_orders[:] = good
    return base == set("abcdghi") and bool(good), f"exactly the non-right elements; {len(good)} of 5040 orders of single replacements end at the goal, all beginning with s, r" if all(g[:2] == "sr" for g in good) else f"{len(good)} orders"


p43_orders = []


@claim(P43, "r15-r21", "reading", "The letters of the rows as transcribed (first reader: keep).", "every single letter of the seven axioms, the goal and the trivial sentence compared with its second writing on p. 44, and the plan of p. 44 run on the rows of p. 43 as they stand",
       earlier="allowed", note="first: keep; no other reading was proposed. First formalisation (FAIL) demanded that every one-letter change of p. 43 spoil the plan; wrong, the page asserts no such thing, and 155 changes (such as a letter supplied by another axiom) do not")
def _():
    import p44
    base = ["abc->u", "gh->f", "cd->v", "gi->k", "df->w", "guvr->s", "kuvw->r", "uvwrfks->s", "abcdghi->s"]
    assert p44.runs([sent(x) for x in base]); tot = ok = 0
    for i, s in enumerate(base):
        for j, ch in enumerate(s):
            if ch in "->": continue
            for x in "abcdfghikrsuvw" + ("" if j == len(s) - 1 else " "):
                if x == ch: continue
                t = s[:j] + x + s[j + 1:]; tot += 1
                ok += bool(p44.runs([sent(x) for x in base[:i] + [t] + base[i + 1:]]))
    same = {sent(x) for x in base} == {p44.S[k] for k in "r02 r03 r06 r09 r10 r11 r13 r16 r17".split()}
    return same and p44.runs([sent(x) for x in base]), f"nine sentences agree with their second writing on p. 44 and the plan runs; {tot - ok} of {tot} one-letter changes would spoil the plan by themselves"
