# columns page, place, kind, assertion, form given to the program, repair, ink, status, earlier decision, note; used by run_all.py ledger
H, NC, FP, CH, OP = "holds as read", "not checkable", "fails on the paper", "holds with a change the ink shows", "open"
D = "-"
def row(i, pg, pl, kind, says, form, rep=D, ink=D, st=H, dec=D, note=D): T[i] = [pg, pl, kind, says, form, rep, ink, st, dec, note]
T = {}
SY = "the syllogism of page 31 (union of the minors' antecedents and the accessory rest of the major) computed from the rows, and the Horn implication by truth table"
TR = "consequent is an element of the antecedent"
row("L01", 34, "r01-r05", "step", "From ab->r, bcd->s and the major rs->w follows abcd->w.", SY)
row("L02", 34, "r07-r08", "axiom", "The two sentences are trivial.", TR)
row("L03", 34, "r07-r11", "step", "From the two trivial minors and ab->r follows abcd->r.", SY)
row("L04", 34, "r12-r14", "axiom", "The three sentences are trivial.", TR)
row("L05", 34, "r12-r17", "step", "From the three trivial minors and bcd->s follows abcd->s.", SY)
row("L06", 34, "r17-r21", "step", "From abcd->r, abcd->s and rs->w follows abcd->w.", SY, note="abcd->s is taken from r17, where it stands as a conclusion; the page does not write it again")
row("L07", 34, "r06-r21", "equivalence", "The second figure replaces the first: same premises, same conclusion, all minors with the antecedent of the conclusion.", "set comparison of the sentences in the rows named")
row("L08", 34, "r24-r25", "axiom", "The two sentences are trivial.", TR)
row("L09", 34, "r24-r27.1", "step", "They are collected to abcd->ab.", "same antecedent, consequents united")
row("L10", 34, "r27-r28", "step", "abcd->ab and ab->r give abcd->r by the chain inference.", "consequent of the first = antecedent of the second")
row("L11", 34, "r29.4", "step", "abcd->s results in the same way.", "collect abcd->b, c, d to abcd->bcd, then chain with r15", note="the intermediate sentences are supplied, the page leaves them out")
row("L12", 34, "r28-r31", "step", "abcd->r and abcd->s are collected to abcd->rs.", "same antecedent, consequents united")
row("L13", 34, "r31-r34", "step", "abcd->rs and rs->w give abcd->w by the chain inference.", "consequent of the first = antecedent of the second")
row("L14", 34, "r22-r34", "other", "One can always proceed in this way: every syllogism is collecting plus chain inference.", "all syllogisms with a major of 1-3 out of 5 elements and minors with 1-2 elements in the antecedent", note="no counterexample in the range; the general proof is immediate (proofs.md)")
row("L15", 35, "r05-r10", "step", "From abef->t, bcd->s, ab->r and rstu->v follows abcdefu->v.", SY, note="u is accessory, as on page 32")
for i, a, p, s in (("L16", "r11", 1, "r05"), ("L17", "r12.1", 2, "r06"), ("L18", "r13", 3, "r07"), ("L19", "r14", 4, "r08")):
    row(i, 35, a, "equivalence", f"P{p} is the implication formula belonging to the sentence of {s}.", f"{s} turned into nested implications, compared sign for sign")
row("L20", 35, "r12.9-r13.7", "equivalence", "K is the implication formula belonging to the conclusion r10.", "r10 turned into nested implications, compared sign for sign")
row("L21", 35, "r15-r16", "count", "P5 to P11 are the seven variables A, B, C, D, E, F, U; there are eleven premises.", "list of the antecedents of K compared with the list of r15-r16")
DT = "closure of the listed premises under detachment only, no substitution; each premise left out in turn"
row("L22", 35, "r19", "step", "T is obtained from P1, P5, P6, P9, P10.", DT)
row("L23", 35, "r20", "step", "S is obtained from P2, P7, P8, P9.", DT, "r20.4: P9 -> P6 (that is P2, P6, P7, P8)", "not shown, 97", FP, "required",
    "first kept the ink and called it a slip: confirmed. The last index has the open bowl on the left and the hook below, like the 9 of r15 and r19, unlike the 6 of r15, r19, r21. Slip of the pen: he meant 6, 7, 8. Among all changes of one index only 9 to 6 works")
row("L24", 35, "r21", "step", "R is obtained from P3, P5, P6.", DT)
row("L25", 35, "r22", "step", "V is obtained from P4, R, S, T, P11.", DT)
row("L26", 35, "r17-r19", "provable", "V is derivable from P1 to P11 by the inference schema alone, without substitution.", "closure of the eleven premises under detachment", note="holds in spite of the slip L23")
row("L27", 35, "r23", "provable", "P1->(P2->...->(P11->V)) is a proper implication formula in the sense of page 23, hence identical and derivable from group I.", "form of the premises checked; truth table; three-valued table of page 24", note="derivability from group I follows from page 23 and is not itself run through the axioms")
row("L28", 35, "r23-r24", "equivalence", "The formula of r24 is, in other writing, that of r23.", "both written out and compared sign for sign", note="no transformation is needed, the two are one formula")
row("L29", 35, "r02-r04", "other", "The principle of every Hertz syllogism is such a formula.", "all syllogisms with a major of 1-3 out of 5 elements and minors with 1-2 elements in the antecedent, as detachment problems", note="no counterexample in the range; general proof in proofs.md")
row("L30", 35, "r26", "reading", "The struck formula at the foot was to be the formula of the example.", "(A->(B->(E->(F->T))))->((B->(C->(D->S)))->((A->(B->R))->(R->(S->(T->(U->V)))))), typed from first/page035/changes.tsv", "conclusion K to be added, as in r24", "not shown, 97", FP, "allowed",
    "first: the struck formula read as P1->(P2->(P3->P4)); it is that formula, and it is not identical, which explains why he cancelled it and wrote r24. The page asserts nothing of it")
row("L31", 36, "r03-r09", "step", "From rs->u, st->v and uv->w follows rst->w.", SY)
row("L32", 36, "r04-r12", "step", "From ab->r, bcd->s, cd->t and the derived major rst->w follows abcd->w.", SY)
row("L33", 36, "r13-r22", "step", "Left column: ab->r, bcd->s, rs->u give abcd->u.", SY)
row("L34", 36, "r24-r30.1", "step", "Left column: bcd->s, cd->t, st->v give bcd->v.", SY)
row("L35", 36, "r31.1-r38", "step", "Left column: abcd->u, bcd->v, uv->w give abcd->w.", SY)
row("L36", 36, "r14, r16, r23, r25, r26.5, r31.2, r32", "axiom", "The seven sentences are trivial.", TR)
row("L37", 36, "r14-r21", "step", "Right column: abcd->a, abcd->b, ab->r give abcd->r.", SY)
row("L38", 36, "r23-r30.2", "step", "Right column: abcd->b, c, d and bcd->s give abcd->s.", SY)
row("L39", 36, "r31.2-r36.2", "step", "Right column: abcd->c, d and cd->t give abcd->t.", SY)
row("L40", 36, "r36.2-r40", "step", "Right column: abcd->t, abcd->s, st->v give abcd->v.", SY)
row("L41", 36, "r41-r43", "step", "Right column: abcd->r, abcd->s, rs->u give abcd->u.", SY)
row("L42", 36, "r43-r45", "step", "Right column: abcd->u, abcd->v, uv->w give abcd->w.", SY)
row("L43", 36, "r02-r45", "other", "The derived major is eliminated in both columns, with the same result.", "every major looked up among the six sentences not derived on the page")
row("L44", 36, "r02", "other", "Derived majors can always be eliminated.", "closure under immediate inference and syllogism compared with the closure using axioms as majors only", note="exhaustive on 3 elements, a sample on 4; general proof in proofs.md")
row("L45", 36, "r39.3", "reading", "A conclusion under the line was cancelled.", "conclusion of r36.2, r39.1, r39.2 computed", "r39.3: r | t | v", "unclear, 55 for t", OP, D,
    "first left it open: still open. The only correct conclusion is abcd->v, so a cancelled r or t was an error and needs no other reason; the ink shows a stem with a cross-stroke and a foot, which speaks for t, but the cancelling stroke can be the cross-stroke")
row("L46", 37, "r01-r02", "other", "Here all majors are axioms and the minors are trivial or derived.", "every premise of the right column of page 36 classified in the order of the proof", note="formalisation corrected once: the first version took both columns and failed, because ab->r, bcd->s, cd->t are axioms and minors in the left column; the sentence describes the right column, with which page 36 ends")
row("L47", 37, "r03-r10", "other", "In the other normal form the minors are axioms.", "the five minors looked up among the axioms of page 36")
row("L48", 37, "r03.8-r03.13", "reading", "This form was present in the original arrangement.", "r04-r10 compared with the three proofs of page 36", dec="allowed", note="first: Anordnung for Anwendung (r03.12), doubt. The inferences are those of r03-r12 on page 36, only the arrangement differs from the columns; this agrees with the proposal but the calculation cannot refute the other word")
row("L49", 37, "r04-r07", "step", "From rs->u, st->v, uv->w follows rst->w.", SY)
row("L50", 37, "r07-r12", "step", "From ab->r, bcd->s, cd->t and rst->w follows what stands under the line.", "conclusion computed and looked for in r12", "before r12.1: nothing -> $a b c d \\to w$.", "shown, 99", CH, "required", "first: formula missing in the transcription, doubt. The figure has no conclusion as transcribed; the formula and a full stop stand plainly under the line")
row("L51", 37, "r12", "other", "The form continues directly: each conclusion is the major of the next inference.", "conclusion of the first inference = major of the second; no accessory elements")
row("L52", 37, "r03", "other", "It is a normal form: every derivable sentence can be had with axioms as minors only.", "closure with axioms as minors, accessory elements allowed, up to added elements in the antecedent", note="exhaustive on 3 elements, a sample on 4; page 43 states the need for accessory elements")
row("L53", 37, "r13-r16", "equivalence", "To come from another sentence of the system by the immediate inference and to arise by adding an element is the same.", "one element added against any number added, in all closed systems on 2, 3, 4 elements", note="needs a closed system; the counts 4, 45, 2271 are those of the closed families with the empty set")
row("L54", 37, "r17", "other", "There is an independent inabundant axiom system.", "all closed systems on 2, 3, 4 elements: inabundant sentences, dependent ones struck out one after another", note="for finitely many elements only; pages 38-40 give infinite systems where it is false or open, so the heading needs the word finite")
row("L55", 37, "r18-r19", "other", "Abundant sentences can be avoided in proving inabundant ones.", "all closed systems on 2-4 elements with two inabundant axiom systems each, all 512 axiom systems on 3 elements", note="derived sentences only: an abundant axiom cannot always be avoided (example in the output). Trivial sentences not used")
row("L56", 37, "r21-r22", "equivalence", "A, B may be replaced by A, 'if A, then B'.", "A & B <-> A & (A->B)")
row("L57", 37, "r21.4-r21.8", "reading", "Let A and B be derivable; the replacement produces independence.", "G the other axioms, all truth functions of two variables for G, A, B; G|-A and G|-B; is each of A, A->B independent of the rest?", "r21.6: und -> aus", "shown, 93", CH, "required",
    "first: aus for und, doubt. As transcribed the replacement never gives independence. The sign is the one between T, S, R, V and their premises on page 35, a short stroke with a bowl; und (page 35 r22.1) has two bends and a foot")
row("L58", 37, "r20-r23", "other", "Let A be derivable from B; the replacement of A, B by A, A->B is a trivial way of producing independence.", "same calculation with G,B|-A", note="needs two provisos: A does not follow from the others, B does not follow from the others with A. 'B aus A' never works, so the direction is A aus B; 'A oder B' works only in the cases of A aus B. Classical two-valued logic is used")
row("L59", 37, "r23-r24", "provable", "A->B is abundant here, because B already holds in the system.", "B |- A->B; A->B as the sentence B (empty antecedent) with one element added", note="A->B is not itself identical, so the property comes from the system and not from the formula alone; agrees with the doubt on record")
row("L60", 34, "r01.1", "reading", "The first premise is ab->r, the blotted third letter does not count.", "r01 compared with r09, r27.2 and page 36; both possible letters c and d tried", dec="allowed", note="first kept ab->r. The inference r01-r05 holds with abc or abd as well, but r09, r27 and page 36 require ab->r; the ink has a heavily blotted letter, d or t in shape")
row("L61", 36, "r32.1", "reading", "The corrected last letter is d.", "inference r31.2, r32, r34 with d and with t", dec="required", note="first kept d. With t the inference has no minor for d")
row("L62", 37, "r21.3, r21.4, r22.4", "reading", "'zB' and 'so' for the transcribed words.", "-", st=NC, dec="allowed", note="first: doubts on words; no calculation depends on them")
with open(ROOT + "/ledger.tsv", "w", encoding="utf-8") as f:
    for i, _ in CLAIMS:
        t = T[i]; c = [i, "page%03d" % t[0], t[1], t[2], t[3], t[4], res[i], *t[5:]]
        assert len(c) == 12 and not any("\t" in str(x) or "\n" in str(x) for x in c), i
        f.write("\t".join(map(str, c)) + "\n")
