"""Writes ledger.tsv, changes.tsv and done.txt (the verdicts are taken from run_all, not typed)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import run_all

H = "holds as read"; C = "holds with a change the ink shows"; N = "not checkable"
P42 = r"r22.3: ¤ → $\sim\!(p\,\&-q)$"; P43a = r"r17.1: ¤ → $d\,f \seq w \quad g\,u\,v\,r \seq s$"
P43b = r"r22.13: ¤ → $a\,b\,c\,d\,g\,h\,i$"; P44a = r"r31.1: ¤ → $A\,\&\,C \seq B\,\&\,C$"
P44b = r"r26.1: $\overline{\overline{B} \seq \overline{A}}$ → $\overline{B} \seq \overline{A}$"; P46 = r"r12.1: ¤ → $a \mid e$"
# id: page, place, kind, assertion, given to the program, repair, ink, status, note
R = [
("L01", 42, "r01", "table", "With this negation the formulas added in the remark on page 41 still have the distinguished value.", "A->w, f->A, w->A|~A, A&~A->f over w,f,a,b,c with ~w=f, ~f=w, ~a=b, ~b=c, ~c=a", "-", "-", H, "the tables for ->, &, v are those of page 41, machine-read there; they give all results of page 42"),
("L02", 42, "r01", "table", "The valuation satisfies the other axioms and the weak schema, but not II 3.", "I, II 1-2, III of page 22 always w; schema A->B, A->C / A->B&C and detachment keep w; II 3 not", "-", "-", H, "axiom I 4 taken in the form (B->C)->((A->B)->(A->C)); group IV left out (no table for equivalence)"),
("L03", 42, "r02–r03", "provable", "If the formulas V are added, II 3 becomes derivable.", "D = ~(A->~B): D->A, D->B, A->(B->D) tautologies in -> and ~; weak schema gives D->A&B; then II 3 follows", "-", "-", H, "uses the known completeness of I with V for formulas in -> and ~ alone (cited, not checked); the cross-check that the table must refute V holds"),
("L04", 42, "r04–r08", "table", "Without the value c the formulas of the distributive law always have the value w.", "p&(q|r) -> (p&q)|(p&r) and (p|q)&(p|r) -> p|(q&r) over w,f,a,b", "-", "-", H, "the four values are closed under ->, &, v; I, II 1-2, III stay w as well, so the independence proof is complete"),
("L05", 42, "r06–r08", "table", "The value c has to be left out for this purpose.", "the two distributive laws over w,f,a,b,c are not always w", "-", "-", H, "both fail at a,b,c"),
("L06", 42, "r09–r10", "table", "II 3 does not always have the value w in the reduced valuation.", "(A->B)->((A->C)->(A->B&C)) over w,f,a,b", "-", "-", H, "first failing assignment found is the one of rows 11 to 13"),
("L07", 42, "r10–r13", "step", "Putting w, a, b for A, B, C in II 3 gives the formula of row 12.", "subst(II 3, A=w, B=a, C=b) equals (w->a)->((w->b)->(w->a&b)) sign for sign", "-", "-", H, "confirms the doubtful tokens r12.1–7 and r13.1; ink looked at, same"),
("L08", 42, "r12–r14", "table", "The value is worked out in steps and is f.", "(w->a)->((w->b)->(w->a&b)) = a->(b->a&b) = a->(b->f) = a->f = f, inner parts too", "-", "-", H, "confirms the doubtful tokens r13.2–8; in the ink a sign before the second a is struck out"),
("L09", 42, "r15", "axiom", "The formula named is III 3, which holds in the valuation.", "(B->A)->((C->A)->(B|C->A)) two-valued tautology and always w with four and with five values", "-", "-", H, "his 'or' binds closer than the arrow; brackets put"),
("L10", 42, "r16–r17", "step", "The corresponding substitution f, a, b for A, B, C gives the formula of row 17.", "subst(III 3, A=f, B=a, C=b) equals (a->f)->((b->f)->(a|b->f)) sign for sign", "-", "-", H, "-"),
("L11", 42, "r17–r18", "table", "The value is worked out in steps and is w.", "row 17 = f->(f->(w->f)) = f->(f->f) = f->w = w, inner parts too", "-", "-", H, "-"),
("L12", 42, "r19", "other", "In this respect there is no duality.", "over w,f,a,b II 3 fails and its dual III 3 never fails", "-", "-", H, "-"),
("L13", 42, "r22.3", "reading", "The formula is strict implication written with the two negations of row 20.", "all 27 formulas n(n p & n q), n one of nothing, - (not), ~ (impossible), against 'necessarily p materially implies q' in all reflexive models up to 3 worlds", P42, "shown 97", C, "exactly one candidate passes; the overview of the page had been seen before the search was run, so the search confirms and did not predict"),
("L14", 42, "r24", "equivalence", "Material implication is -(p & -q).", "~(p & ~q) equivalent to p -> q", "-", "-", H, "-"),
("L15", 43, "r06–r08", "step", "In every inference the right side of the major agrees with that of the conclusion.", "the 4 inferences of page 44", "-", "-", H, "checked on the worked example; in general it is the form of the rule"),
("L16", 43, "r04–r05", "step", "In the Goclenian proof all majors have the right side of the sentence to be proved.", "the 4 majors of page 44; each is the conclusion of the inference before", "-", "-", H, "checked on the worked example"),
("L17", 43, "r02–r03", "provable", "The Aristotelian proof can be arranged so that all minors have the same front as the sentence to be proved.", "forward proof of abcdghi->s: every minor abcdghi->x, every major an axiom of rows 15 to 18", "-", "-", H, "example only; uses r17 as repaired in L20"),
("L18", 43, "r10–r12", "provable", "The Goclenian proof can be specialised: minors only axioms, majors only trivial or already derived.", "1500 random systems of 2 to 6 axioms on 7 letters: derivable if and only if such a proof is found by exhaustive search", "-", "-", H, "evidence, not a proof; the proof is short: replace the letters backwards in the order in which they were derived"),
("L19", 43, "r12", "provable", "One must then allow accessory elements.", "example of rows 15 to 19: search from all trivial fronts of right sides, every element of the major replaced at each step", "-", "-", H, "accessory element as defined on pages 31 f.: a member of the major's front that no minor yields; g is one in every step"),
("L20", 43, "r15–r19", "provable", "The sentence of row 19 is to be derived from the axioms given.", "abcdghi->s from the five axioms that are read (rows 15, 16, 18)", P43a, "shown 97", C, "two axioms are missing, one ending in w, one in s; with them see L22"),
("L21", 43, "r17.1", "reading", "The unread row holds the two missing axioms.", "right sides wanted by row 21; sums of page 44 rows 3, 5, 8, 14; closure of the axioms", P43a, "shown 97", C, "computed before the row was seen: rows 20 f. fix the two right sides; the left sides are a family (127 and 64) until rows 2 and 11 of page 44 are used, then one candidate; the ink shows it"),
("L22", 43, "r19", "provable", "The sentence follows from all axioms.", "closure of abcdghi under the 7 axioms contains s", P43a, "shown 97", C, "no axiom can be spared"),
("L23", 43, "r20–r21", "step", "The trivial sentence has in front all right sides of the axioms.", "set of the right sides of the 7 axioms equals u,v,w,r,f,k,s; s stands in front", P43a, "shown 97", C, "the order too is that of the columns: u v w r, then f k s"),
("L24", 43, "r22.13", "reading", "The elements in front must be replaced with the help of the axioms by this complex.", "letters of the 7 axioms that are no right side; front of row 19", P43b, "shown 97", C, "computed before the row was seen: exactly one candidate (as a set, the order being that of row 19)"),
("L25", 44, "r02–r05", "step", "First inference: s in front is replaced.", "guvr->s, uvwrfks->s / guvwrfk->s", "-", "-", H, "generalised syllogism of page 31: replaced letters out, their left sides in, repeated letters once"),
("L26", 44, "r05–r08", "step", "Second inference: r in front is replaced.", "kuvw->r, guvwrfk->s / guvwfk->s", "-", "-", H, "confirms the doubtful row 6"),
("L27", 44, "r08–r14", "step", "Third inference: u, v, w, k are replaced together.", "abc->u, cd->v, df->w, gi->k, guvwfk->s / abcdfgi->s", "-", "-", H, "confirms rows 12 and 13, which are one formula cut in two by the segmentation"),
("L28", 44, "r14–r17", "step", "Last inference: f is replaced; the sentence is proved.", "gh->f, abcdfgi->s / abcdghi->s", "-", "-", H, "confirms rows 15 and 16, one formula cut in two"),
("L29", 44, "r02–r16", "count", "The minors are exactly the axioms of page 43.", "the 7 minors of page 44 against the 7 axioms", "-", "-", H, "each used once; the struck row 1 is the axiom that is used later in row 6"),
("L30", 44, "r23, r25, r27", "step", "From A->B and B->C follows A->C, also read as statements on predicates.", "propositional consequence; all x. form up to 3 elements", "-", "-", H, "the bar under row 25 is the line of inference; no countermodel up to 3"),
("L31", 44, "r24, r26", "step", "From A->B follows the formula of row 26 as transcribed.", "A->B / ~(~B->~A)", P44b, "shown 96", C, "refuted; the long bar in the transcription is the line of inference drawn under row 24, it reaches beyond the formula at both ends; in the ink of row 26 it stands clear above the two short bars"),
("L32", 44, "r24, r26", "step", "From A->B follows the contrapositive.", "A->B / ~B->~A; all x. form up to 3 elements", P44b, "shown 96", C, "no countermodel up to 3"),
("L33", 44, "r31.1", "reading", "The formula under the line follows from A->B in row 30.", "A->B / A&C->B&C; all x. form up to 3 elements", P44a, "shown 97", C, "first formalisation wrong: before the ink was seen the formula was taken as second premise of the spoken inference of rows 29 to 32, candidate B->C; the ink refutes that: the formulas at the left are a separate rule. What may stand under the line is a family; the calculation did not find the reading, it only confirms it"),
("L34", 46, "r02–r03", "domain", "+(A), some things are A, is the negation of the general statement not-A.", "(ex x. A(x)) <-> ~(all x. ~A(x)) up to 4 elements", "-", "-", H, "decided: 2 elements suffice for one predicate"),
("L35", 46, "r04", "domain", "+(not-A) is the negation of the general statement A.", "(ex x. ~A(x)) <-> ~(all x. A(x)) up to 4 elements", "-", "-", H, "decided"),
("L36", 46, "r06–r09", "step", "From A->B and +(A) follows +(B); the example in words has the same form.", "(all x. A->B) & (ex x. A) -> (ex x. B) up to 4 elements", "-", "-", H, "decided: 4 elements suffice for two predicates"),
("L37", 46, "r12.1", "reading", "The upper row of the square holds the general forms, the lower the particular ones.", "which of a, e, i, o are kept when the domain shrinks (general) or grows (particular), 1 to 3 elements", P46, "shown 93", C, "one candidate pair; no independent finding: the note of the row already named the letters and the overview had been seen. The upright is the line of the table, typed as in row 17"),
("L38", 46, "r16–r17", "equivalence", "The table gives a, e, i, o as formulas, contradictories standing crosswise.", "(all A->B) <-> ~(ex A&~B) and (all A->~B) <-> ~(ex A&B) up to 4 elements", "-", "-", H, "decided; a, e, i, o in the places of rows 12 and 14"),
("L39", 46, "r18–r21", "table", "The names in the four rows are the valid inferences of the four figures.", "vowels of each name tested in the figure of its row (rows 24, 25), all sets of inhabited types, classes not empty", "-", "-", H, "abbreviations completed by the traditional names; 19 names (4, 4, 6, 5)"),
("L40", 46, "r20–r21", "table", "The four names in brackets are a class apart.", "names whose inference fails when classes may be empty", "-", "-", H, "exactly the four bracketed names"),
("L41", 46, "r18–r21", "count", "There are 19 such inferences in Aristotle's sense, 15 without the assumption that the classes are not empty (page 47 says so).", "all 256 combinations of forms and figures", "-", "-", H, "the numbers 15 and 19, doubtful in page 47 as read, are confirmed; 5 weakened moods are left out by tradition"),
("L42", 46, "r22–r26", "table", "The four figures are the arrangements of the middle term.", "pairs of premises (MP or PM) with (SM or MS), conclusion SP", "-", "-", H, "confirms the doubtful row 24; in figure IV a first M is struck out"),
("L43", 42, "r25", "other", "Struck sentence: this too does not give the ordinary meaning of the hypothetical sentence.", "-", "-", "-", N, "informal, and struck out on the paper"),
("L44", 46, "r10–r14", "other", "The calculus is to be developed only as far as the Aristotelian inferences need it.", "-", "-", "-", N, "a statement of intention"),
]
CH = {
42: [("r22.3", "change", r"$\sim\!(p \,\&-q)$", 97, "wavy stroke, bracket, p with long stem, &, a small sign blotted out, a straight dash, q, bracket; row 24 below has the same with a straight dash in front", "L13")],
43: [("r17.1", "change", r"$d\,f \seq w \quad g\,u\,v\,r \seq s$", 97, "d, f with crossed stem, arrow, w; after a gap g, u, v, r, arrow, s: two formulas in the two columns of rows 15 and 16", "L20"),
     ("r22.13", "change", r"$a\,b\,c\,d\,g\,h\,i$", 97, "seven small letters written closely at the end of the row: a b c d, g with loop below, h, dotted i", "L24")],
44: [("r31.1", "change", r"$A\,\&\,C \seq B\,\&\,C$", 97, "A, &, C with loop, arrow, B, &, C, under the line drawn below row 30", "L33"),
     ("r26.1", "doubt", r"$\overline{B} \seq \overline{A}$", 96, "two short bars, one over B, one over A; the long stroke above them is the line of inference under row 24, wider than the formula", "L31")],
46: [("r12.1", "change", r"$a \mid e$", 93, "small a and small e, left and right of the upright of a cross; i and o stand below it (row 14, where the tokens leave them out)", "L37")],
}

if __name__ == "__main__":
    out = []; n = dict(PASS=0, FAIL=0, nc=0)
    for i, page, place, kind, says, given, rep, ink, status, note in R:
        if status == N: v = "not checkable"; n["nc"] += 1
        else:
            v = "PASS" if getattr(run_all, i)()[0] else "FAIL"; n[v] += 1
        row = [i, f"page{page:03d}", place, kind, says, given, v, rep, ink, status, "-", note]
        assert len(row) == 12 and not any("\t" in x or "\n" in x or not x for x in row), i
        out.append("\t".join(row))
    open(os.path.join(ROOT, "ledger.tsv"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    for p, rows in CH.items():
        with open(os.path.join(ROOT, f"page{p:03d}", "changes.tsv"), "w", encoding="utf-8") as fh:
            for r in rows: fh.write("\t".join(map(str, r)) + "\n")
    line = f"claims {len(out)}, PASS {n['PASS']}, FAIL {n['FAIL']}, not checkable {n['nc']}, repairs shown in the ink 6"
    open(os.path.join(ROOT, "done.txt"), "w").write(line + "\nunread formulas 5, read 5, left unread 0\n")
    print(line)
