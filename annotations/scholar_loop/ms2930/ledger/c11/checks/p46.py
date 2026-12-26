from base import *
P46 = "46"
AFTER45 = "a predicate standing alone taken as said of all things (p. 45 is held back; p. 47 uses AvM so)"
FORM = {"a": ("ALL", "{0} -> {1}"), "e": ("ALL", "{0} -> ~{1}"), "i": ("SOME", "{0} & {1}"), "o": ("SOME", "{0} & ~{1}")}
FIG = {1: ("MP", "SM"), 2: ("PM", "SM"), 3: ("MP", "MS"), 4: ("PM", "MS")}
ROWS = {1: [("barb", "aaa"), ("cel", "eae"), ("dar", "aii"), ("ferio", "eio")],
        2: [("ces", "eae"), ("camest", "aee"), ("fest", "eio"), ("bar", "aoo")],
        3: [("darap", "aai"), ("disa", "iai"), ("datisi", "aii"), ("fel", "eao"), ("boc", "oao"), ("feriso", "eio")],
        4: [("bamal", "aai"), ("camenes", "aee"), ("dim", "iai"), ("fesap", "eao"), ("fresison", "eio")]}
BRACKET = {(3, "aai"), (3, "eao"), (4, "aai"), (4, "eao")}
_M = [m for m in class_models("SMP", empty=True)]
_T = {}
for _x, _y in ("MP", "PM", "SM", "MS", "SP"):
    for _k, (_q, _s) in FORM.items():
        _f = parse(_s.format(_x, _y)); _T[_k, _x + _y] = sum(1 << i for i, m in enumerate(_M) if (ALL if _q == "ALL" else SOME)(_f, m))
FULL = (1 << len(_M)) - 1
NONEMPTY = sum(1 << i for i, m in enumerate(_M) if all(SOME(x, m) for x in "SMP"))


def valid(mood, fig, world=FULL):
    return world & _T[mood[0], fig[0]] & _T[mood[1], fig[1]] & ~_T[mood[2], "SP"] == 0


def everything(world): return {(f, "".join(m)) for f in FIG for m in itertools.product("aeio", repeat=3) if valid(m, FIG[f], world)}


@claim(P46, "r02-r03.5", "equivalence", "+(A) (some things are A) is the negation of -A.", "in every model of A: SOME(A) = not ALL(~A)", note=AFTER45)
def _(): return all(SOME("A", m) == (not ALL("~A", m)) for m in class_models("A", True)), "in all models of one predicate, the empty domain included"


@claim(P46, "r04", "equivalence", "+(-A) is the negation of A.", "in every model of A: SOME(~A) = not ALL(A)", note=AFTER45)
def _(): return all(SOME("~A", m) == (not ALL("A", m)) for m in class_models("A", True)), "in all models of one predicate"


@claim(P46, "r02.4-r03.14", "equivalence", "'Some things are A' and 'there are things with the property A' say the same.", "-", note="two wordings of one definition")
def nc(): return "definition in words"


@claim(P46, "r05-r09", "step", "Rule: from A->B and +(A) follows +(B) (all men are mortal, there are men; there are mortals).", "valid('(all x. A(x) -> B(x)) & (ex x. A(x)) -> (ex x. B(x))'), and all models of A,B",
       note="exhaustive for one-place predicates, hence a proof")
def _():
    ok = all(SOME("B", m) for m in class_models("AB", True) if ALL("A -> B", m) and SOME("A", m))
    conv = all(SOME("A", m) for m in class_models("AB", True) if ALL("A -> B", m) and SOME("B", m))
    return ok and not conv and valid_upto("(all x. A(x) -> B(x)) & (ex x. A(x)) -> (ex x. B(x))", 4) is None, "holds in all 16 models; from +(B) to +(A) it would fail"


@claim(P46, "r10-r14", "other", "The calculus is to be developed only as far as the Aristotelian inferences require.", "-", note="programme; which rules suffice is the matter of pp. 47-50")
def nc_(): return "statement of intention"


@claim(P46, "r12.1", "reading", "The unread sign is a | e, the universal forms.", "a and e (columns affirmative, negative) are the two forms with ALL in r16; the moods of r18-r21 use exactly the vowels a,e,i,o",
       repair="r12.1: ¤ -> a | e", ink="shown 98", status="holds with a change the ink shows", earlier="required", note="first: change; the text as it stands has no formula to compute. Vowel = form is the traditional use, confirmed by r18-r21")
def _():
    used = {c for r in ROWS.values() for _, m in r for c in m}
    ok = all(valid(m, FIG[f], NONEMPTY) for f, r in ROWS.items() for _, m in r)
    perms = [p for p in itertools.permutations("aeio") if all(valid([dict(zip("aeio", p))[c] for c in m], FIG[f], NONEMPTY) for f, r in ROWS.items() for _, m in r)]
    return used == set("aeio") and ok and perms == [tuple("aeio")], "of the 24 ways to give the four forms the letters a,e,i,o only the usual one makes all 19 moods valid"


@claim(P46, "r14.3+", "reading", "In the lower row of the cross stand i | o, the particular forms (no token in the text).", "same computation as for r12.1; i and o are the forms with SOME in r17",
       repair="after r14.3: nothing -> i | o", ink="shown 98", status="holds with a change the ink shows", earlier="required", note="first: change")
def _(): return all(FORM[c][0] == "SOME" for c in "io") and all(FORM[c][0] == "ALL" for c in "ae"), "a, e universal and i, o particular as the braces say"


@claim(P46, "r16-r17", "equivalence", "The four forms: a A->B, e A->-B, i +(A&B), o +(A&-B); so o is the negation of a, i the negation of e.", "in every model: SOME(A & ~B) = not ALL(A -> B); SOME(A & B) = not ALL(A -> ~B)",
       note="contradiction of the diagonals follows from r03, r04; the page does not state it")
def _():
    ok = all(SOME("A & ~B", m) == (not ALL("A -> B", m)) and SOME("A & B", m) == (not ALL("A -> ~B", m)) for m in class_models("AB", True))
    return ok, "both diagonals contradictory in all 16 models"


@claim(P46, "r16-r17", "reading", "Bars only over the second B of each row.", "the 16 ways to bar or not to bar B in the four cells: columns affirmative/negative, diagonals contradictory, all 19 moods valid", earlier="allowed", note="first: keep; the fragments r16.1-7 are one formula")
def _():
    good = []
    for bars in itertools.product((0, 1), repeat=4):
        T = {}
        for (k, (q, s)), b in zip(FORM.items(), bars):
            for xy in ("MP", "PM", "SM", "MS", "SP"):
                g = ("{0} -> " if q == "ALL" else "{0} & ") + ("~" if b else "") + "{1}"; f = parse(g.format(*xy))
                T[k, xy] = sum(1 << i for i, m in enumerate(_M) if (ALL if q == "ALL" else SOME)(f, m))
        if all(NONEMPTY & T[m[0], FIG[f][0]] & T[m[1], FIG[f][1]] & ~T[m[2], "SP"] == 0 for f, r in ROWS.items() for _, m in r): good.append(bars)
    return good == [(0, 1, 0, 1)], f"{len(good)} of 16 placings makes all 19 moods valid: " + " ".join("".join("B-"[b] for b in g) for g in good).replace("-", "(-B)")


@claim(P46, "r18-r21", "count", "Nineteen moods, 4 + 4 + 6 + 5 in the four figures.", "number of names a row; p. 47 speaks of 19 cases", note="the names are abbreviated; the moods they stand for are filled in from memory of the tradition, the written vowels agree")
def _():
    vow = all(m.startswith("".join(c for c in n if c in "aeiou")[:3]) for r in ROWS.values() for n, m in r)
    n = [len(r) for r in ROWS.values()]; return sum(n) == 19 and vow, "+".join(map(str, n)) + " = 19; vowels of every written name agree with its mood"


def mood_row(f, row):
    @claim(P46, row, "provable", f"The moods of row {row[:3]} are valid inferences of figure {f}: " + ", ".join(n for n, _ in ROWS[f]) + ".",
           "premises of the figure in the forms of r16-r17, conclusion S-P; all 256 sets of inhabited kinds of S,M,P with non-empty S,M,P", note="exhaustive, hence a proof; terms non-empty")
    def _(): return all(valid(m, FIG[f], NONEMPTY) for _, m in ROWS[f]), " ".join(m for _, m in ROWS[f]) + " valid" + ("" if all(valid(m, FIG[f]) for _, m in ROWS[f]) else "; without the assumption not: " + " ".join(m for _, m in ROWS[f] if not valid(m, FIG[f])))


mood_row(1, "r18"); mood_row(2, "r19"); mood_row(3, "r20.1-r20.6"); mood_row(4, "r21.1-r21.5")


@claim(P46, "r20.7-r21.7", "other", "The four names in brackets (darapti, felapton, bamalip, fesapo) are a class apart.", "bracketed names = the listed moods that are invalid if S, M or P may be empty",
       note="the page gives no reason for the brackets; this is the reason that p. 47 (15 and 19 cases) requires")
def _():
    listed = {(f, m) for f, r in ROWS.items() for _, m in r}; e = everything(FULL)
    return listed - e == BRACKET and listed & e == e and len(e) == 15, f"exactly these four; the other {len(e)} are all the combinations of 256 valid without the assumption; with it {len(everything(NONEMPTY))}"


@claim(P46, "r20.6", "reading", "The name 'feriso' stands for ferison.", "mood eio in the third figure", earlier="allowed", note="first: keep, slip or abbreviation; the missing n carries no claim")
def _(): return valid("eio", FIG[3]), "eio valid in figure III, also with empty terms"


@claim(P46, "r22-r26", "table", "The four figures: I MP SM, II PM SM, III MP MS, IV PM MS, conclusion SP.", "the 24 ways to assign the four rows of names to the four figures: which make every name valid?")
def _():
    g = [p for p in itertools.permutations(FIG) if all(valid(m, FIG[p[f - 1]], NONEMPTY) for f, r in ROWS.items() for _, m in r)]
    return g == [(1, 2, 3, 4)], f"only the written order (of 24)" if len(g) == 1 else f"{len(g)} assignments"


@claim(P46, "r24.6-r24.15", "reading", "The major premises are MP, PM, MP, PM; in the fourth the cancelled M P is replaced by P M.", "fourth figure with major MP instead of PM: do the five moods of r21 stay valid?", earlier="allowed",
       note="first: keep, tokens 1 to 15 one line. The cancelled reading is refuted, so the correction on the paper is needed")
def _():
    bad = [n for n, m in ROWS[4] if not valid(m, ("MP", "MS"), NONEMPTY)]
    return bool(bad), "as read all valid; with MP these fail: " + ", ".join(bad)
