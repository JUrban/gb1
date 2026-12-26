"""Candidates for the unread formulas, computed from the context (run before the ink of the rows was read,
except page 42, whose overview had been seen)."""
import itertools, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import logic

LET = "abcdfghikrsuvw"
# the axioms of page 43 as read (rows 15, 16, 18)
AX_READ = [("abc", "u"), ("gh", "f"), ("cd", "v"), ("gi", "k"), ("kuvw", "r")]
TARGET = ("abcdghi", "s")
TRIV = ("uvwrfks", "s")            # page 43 row 21


def closure(start, axioms):
    known = set(start); ch = True
    while ch:
        ch = False
        for l, r in axioms:
            if r not in known and set(l) <= known:
                known.add(r); ch = True
    return known


def derivable(seq, axioms):
    return seq[1] in closure(seq[0], axioms)


def right_sides():
    """Row 20 f.: the trivial sentence has in front all right sides of the axioms.  Which are missing in the rows read?"""
    return sorted(set(TRIV[0]) - {r for _, r in AX_READ})


def cut(seq, letter, left):
    """Replace a letter in front by the left side of the axiom that yields it."""
    return "".join(sorted(set(seq) - {letter} | set(left)))


def s(x):
    return "".join(sorted(set(x)))


def row17_w_family():
    """Left sides Y with which page 44 row 08 (guvwfk) goes over into row 14 (abcdfgi) when u, v, w, k are replaced."""
    out = []
    for n in range(1, 8):
        for Y in itertools.combinations("abcdfgi", n):
            q = "guvwfk"
            for l, r in [("abc", "u"), ("cd", "v"), ("".join(Y), "w"), ("gi", "k")]:
                q = cut(q, r, l)
            if q == s("abcdfgi"):
                out.append("".join(Y))
    return out


def row17_s_family():
    """Left sides Z of an axiom Z -> s with which row 03 (uvwrfks) goes over into row 05 (guvwrfk)."""
    out = []
    for n in range(1, 8):
        for Z in itertools.combinations("guvwrfk", n):
            if cut("uvwrfks", "s", "".join(Z)) == s("guvwrfk"):
                out.append("".join(Z))
    return out


def row22():
    """Letters that no axiom yields among all letters of the axioms: what must stand in front at the end."""
    ax = AX_READ + [("df", "w"), ("guvr", "s")]
    letters = {x for l, r in ax for x in l + r}
    return "".join(sorted(letters - {r for _, r in ax}))


def row31():
    """X with A -> B, X / A -> C, X an implication between two of A, B, C and their negations, X not enough alone."""
    lits = ["A", "B", "C", "~A", "~B", "~C"]; out = []
    for p, q in itertools.permutations(lits, 2):
        x = f"{p} -> {q}"
        if logic.follows(["A -> B", x], "A -> C") and not logic.follows([x], "A -> C") and not logic.contradiction(x):
            out.append(x)
    return out


# strict implication: '-' ordinary negation, '~' impossibility, read in all reflexive models with up to 3 worlds
def models():
    for n in (1, 2, 3):
        W = range(n)
        pairs = [(i, j) for i in W for j in W if i != j]
        for bits in itertools.product((0, 1), repeat=len(pairs)):
            R = {(i, i) for i in W} | {p for p, b in zip(pairs, bits) if b}
            for vp in itertools.product((0, 1), repeat=n):
                for vq in itertools.product((0, 1), repeat=n):
                    yield n, R, vp, vq


def strict():
    """n1(n2 p & n3 q), each n one of nothing, '-', '~': which equal 'necessarily (p materially implies q)' everywhere?"""
    signs = ["", "-", "~"]; cands = [c for c in itertools.product(signs, repeat=3)]
    ok = set(cands)
    for n, R, vp, vq in models():
        W = range(n)
        def ap(sg, v):
            if sg == "": return tuple(v)
            if sg == "-": return tuple(1 - x for x in v)
            return tuple(int(all(not v[j] for j in W if (i, j) in R)) for i in W)
        want = tuple(int(all((not vp[j]) or vq[j] for j in W if (i, j) in R)) for i in W)
        for c in list(ok):
            a = ap(c[1], vp); b = ap(c[2], vq)
            if ap(c[0], [x & y for x, y in zip(a, b)]) != want:
                ok.discard(c)
    return sorted(f"{a}({b}p & {c}q)" for a, b, c in ok)


if __name__ == "__main__":
    print("target derivable from the axioms as read:", derivable(TARGET, AX_READ))
    print("right sides missing:", right_sides())
    w = row17_w_family(); z = row17_s_family()
    print("p43 r17, Y -> w:", len(w), "pass; df among them", "df" in w)
    print("p43 r17, Z -> s:", len(z), "with g:", sum("g" in x for x in z), "guvr", "guvr" in ["".join(sorted(x)) for x in z] or any(set(x) == set("guvr") for x in z))
    print("with df->w and guvr->s:", derivable(TARGET, AX_READ + [("df", "w"), ("guvr", "s")]))
    print("p43 r22:", row22())
    print("p44 r31:", row31())
    print("p42 r22:", strict())
