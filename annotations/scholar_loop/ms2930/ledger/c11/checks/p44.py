from base import *
P44 = "44"
S = {k: sent(v) for k, v in dict(r02="guvr->s", r03="uvwrfks->s", r05="guvwrfk->s", r06="kuvw->r", r08="guvwfk->s", r09="abc->u", r10="cd->v",
                                 r11="df->w", r13="gi->k", r14="abcdfgi->s", r16="gh->f", r17="abcdghi->s").items()}


def runs(l):
    """axioms u f v k w s r (p. 43 order), trivial sentence, goal: does the plan of p. 44 lead from the one to the other?"""
    u, f, v, k, w, s, r, tr, goal = l
    if tr[1] not in tr[0] or {x[1] for x in l[:7]} != tr[0]: return False
    for ms in ([s], [r], [u, v, w, k], [f]):
        tr = cut(ms, tr)
        if tr is None: return False
    return tr == goal


def step(page_rows, minors, major, concl, note="-"):
    @claim(P44, page_rows, "step", "Syllogism: " + " and ".join("".join(sorted(S[m][0])) + "->" + S[m][1] for m in minors) + " applied to the sentence before gives the line under the stroke.",
           f"cut([{', '.join(minors)}], {major}) = {concl}, left sides as sets", note=note)
    def _():
        g = cut([S[m] for m in minors], S[major]); acc = sorted(S[major][0] - {S[m][1] for m in minors})
        return g == S[concl], "conclusion exact; accessory elements " + "".join(acc)


step("r02-r05", ["r02"], "r03", "r05")
step("r06-r08", ["r06"], "r05", "r08")
step("r09-r14", ["r09", "r10", "r11", "r13"], "r08", "r14", "four minors at once; r12 is the right part of r13")
step("r15-r17", ["r16"], "r14", "r17", "r15 is the middle part of r16")


@claim(P44, "r01-r17", "step", "The minors of p. 44 are the axioms, the first major the trivial sentence, the last line the task of p. 43.", "sentences of r02 r06 r09 r10 r11 r13 r16 = the seven axioms; r03 trivial; r17 = p. 43 r19")
def _():
    from p43 import AX, GOAL, TRIV
    return {S[k] for k in "r02 r06 r09 r10 r11 r13 r16".split()} == set(AX) and S["r03"] == TRIV and S["r17"] == GOAL, "seven axioms, each used once; trivial start; goal reached"


@claim(P44, "r01", "other", "The struck-out first line: starting with kuvw->r does not lead to the goal if each axiom is used once.", "all 720 orders beginning with the axiom for r: does one end at abcdghi->s?",
       note="explains the cancellation; the page only strikes the line out")
def _():
    from p43 import AX, GOAL, TRIV
    r = [a for a in AX if a[1] == "r"][0]; rest = [a for a in AX if a[1] != "r"]; good = 0; stuck = set()
    for o in itertools.permutations(rest):
        M = cut([r], TRIV)
        for m in o:
            if m[1] in M[0]: M = cut([m], M)
        good += M == GOAL; stuck.add("r" in M[0])
    return good == 0 and stuck == {True}, "none; r always comes back with the axiom for s"


@claim(P44, "r02-r17", "reading", "The letters of the machine-read rows (first reader: keep), and the pieces r12, r13, r15, r16 as parts of gi->k and gh->f.",
       "every letter of the twelve lines exchanged for each other of the 14 letters or left out: do the four syllogisms still hold?", earlier="allowed",
       note="first: keep; computed from the four steps of p. 44 alone, without p. 43")
def _():
    names = list(S); lines = {k: "".join(sorted(S[k][0])) + "->" + S[k][1] for k in names}
    plan = [(["r02"], "r03", "r05"), (["r06"], "r05", "r08"), (["r09", "r10", "r11", "r13"], "r08", "r14"), (["r16"], "r14", "r17")]
    tot, good = 0, []
    for k in names:
        s = lines[k]
        for j, ch in enumerate(s):
            if ch in "->": continue
            for x in "abcdfghikrsuvw" + ("" if j == len(s) - 1 else " "):
                if x == ch: continue
                T = dict(S); T[k] = sent(s[:j] + x + s[j + 1:]); tot += 1
                if all(cut([T[m] for m in ms], T[M]) == T[c] for ms, M, c in plan): good.append(f"{k} {ch}->{x.strip() or 'none'}")
    sens = tot - len(good)
    left = sorted({g.split()[0] for g in good})
    p44_free[:] = good
    return all(cut([S[m] for m in ms], S[M]) == S[c] for ms, M, c in plan), f"{sens} of {tot} one-letter changes break a step; the {len(good)} others lie in {' '.join(left)} and are excluded by p. 43"


p44_free = []


def entails(prem, concl, names):
    n = 0
    for m in class_models(names):
        n += 1
        if all(ALL(p, m) for p in prem) and not ALL(concl, m): return False, n, m
    return True, n, None


@claim(P44, "r23, r25, r27", "step", "Rule: from A->B and B->C follows A->C (A, B, C predicates of one subject).", "all sets of inhabited kinds for A,B,C: everything is A->B, everything is B->C, so everything is A->C", note="exhaustive for one-place predicates, hence a proof")
def _():
    ok, n, m = entails(["A -> B", "B -> C"], "A -> C", "ABC"); return ok, f"holds in all {n} models; r25's typed underline is the inference stroke"


@claim(P44, "r24, r26", "step", "Rule: from A->B follows, as r26 is typed, the negation of the whole formula -B->-A.", "from 'A -> B' to '~(~B -> ~A)', the long bar taken as negation",
       repair=r"r26.1: \overline{\overline{B} \to \overline{A}} -> inference stroke over \overline{B} \to \overline{A}", ink="shown 97", status="holds with a change the ink shows", earlier="required",
       note="first: keep, with the remark that the long stroke is the inference line. Formalisation literal on purpose; T row, entered as doubt")
def _():
    ok, n, m = entails(["A -> B"], "~(~B -> ~A)", "AB"); return ok, "holds" if ok else "refuted in a domain of one thing"


@claim(P44, "r24, r26", "step", "Rule: from A->B follows -B->-A (contraposition).", "from 'A -> B' to '~B -> ~A', all models of A,B; and the converse direction", ink="shown 97", status="holds with a change the ink shows",
       repair="r26.1: as in the line before", note="with the long stroke as inference line")
def _():
    ok, n, _m = entails(["A -> B"], "~B -> ~A", "AB"); return ok, f"holds in all {n} models"


@claim(P44, "r30, r31.1", "step", "Rule: from A->B follows, as r31 is typed, the negation of A&C->B&C.", "from 'A -> B' to '~(A & C -> B & C)', the long bar taken as negation",
       repair=r"r31.1: \overline{A \& C \to B \& C} -> inference stroke over A \& C \to B \& C", ink="shown 97", status="holds with a change the ink shows", earlier="required",
       note="first: keep, with the remark that the long stroke is the inference line. T row, entered as doubt")
def _():
    ok, n, m = entails(["A -> B"], "~(A & C -> B & C)", "ABC"); return ok, "holds" if ok else "refuted in a domain of one thing"


@claim(P44, "r30, r31.1", "step", "Rule: from A->B follows A&C->B&C.", "from 'A -> B' to 'A & C -> B & C', all models of A,B,C", ink="shown 97", status="holds with a change the ink shows", repair="r31.1: as in the line before",
       note="with the long stroke as inference line")
def _():
    ok, n, _m = entails(["A -> B"], "A & C -> B & C", "ABC"); return ok, f"holds in all {n} models"


@claim(P44, "r29, r31.2-r32", "step", "In words: if B-being follows from A-being and C-being from B-being, then C-being follows from A-being.", "valid('(all x. A(x)->B(x)) & (all x. B(x)->C(x)) -> (all x. A(x)->C(x))') on domains of 1 to 4",
       note="the verbal form of r23-r27, there decided exhaustively; r29.9 'forlg' is a typing slip for 'folgt' (first)")
def _(): return valid_upto("(all x. A(x) -> B(x)) & (all x. B(x) -> C(x)) -> (all x. A(x) -> C(x))", 4) is None, "no countermodel up to 4"
