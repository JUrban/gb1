"""Writes ledger.tsv: the words are here, PASS and FAIL come from run_all.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all as R
H, C, N = "holds as read", "holds with a change the ink shows", "not checkable"
# id: page, place, kind, assertion, formal claim, repair, ink, status, earlier decision, note
D = {
"L01": (5, "r23.1–r24.6", "provable", "With the arrow so defined, A and A→B are both true only if B is true.", "A, A -> B follows B; table of ->", "-", "-", H, "-", "the demand is the soundness of detachment"),
"L02": (5, "r24.7–r24.20", "step", "From the demand: wahr→falsch is falsch; otherwise wahr.", "all 16 functions f(a,b) with: a and f(a,b) only if b", "-", "-", H, "-", "the first half follows from the demand, the second is a further stipulation (8 functions meet the demand)"),
"L03": (5, "r23.11", "reading", "The demand has the direction 'nur dann'.", "functions f with: a and f(a,b) whenever b", "-", "-", H, "required", "first: keeps 'nur'; the opposite direction cannot be met by any truth function"),
"L04": (6, "r01", "table", "In all other cases A→B has the value wahr.", "values of A -> B at ww, wf, fw, ff", "-", "-", H, "-", "-"),
"L05": (6, "r07, r09", "table", "The implication 'horses have five feet → two have 11' has the value wahr.", "(4=5) -> (2*4=11)", "-", "-", H, "-", "number of feet of a horse taken as 4"),
"L06": (6, "r08–r09", "table", "The implication 'horses have five feet → two have 8' has the value wahr.", "(4=5) -> (2*4=8)", "-", "-", H, "-", "with L05: the cases f→f and f→w"),
"L07": (6, "r07.4, r08.4", "reading", "The number of feet is the digit 5, not a word.", "False -> q for q true and false", "-", "-", H, "allowed", "first: doubt 'digit'; same number, no claim is sensitive to it; not entered again"),
"L08": (6, "r10.4–r10.8", "equivalence", "A&(B&C) is the same truth function as (A&B)&C.", "A & (B & C) <-> (A & B) & C", "-", "-", H, "-", "-"),
"L09": (6, "r11.1–r11.3", "equivalence", "The corresponding laws hold for ∨.", "A | (B | C) <-> (A | B) | C; A | B <-> B | A", "-", "-", H, "-", "both the associative and the commutative law tested; the page does not write them out"),
"L10": (6, "r11.4–r11.8", "equivalence", "A&B is the same truth function as B&A.", "A & B <-> B & A", "-", "-", H, "-", "-"),
"L11": (6, "r12", "equivalence", "The formula on the left is the same truth function as (A∨C)&(B∨C).", "(A & B) | C) <-> (A | C) & (B | C)", r"r12.1: $(A\,\&\,B)\lor C)$ → $(A\,\&\,B)\lor C$", "shown 97", C, "-", "ill formed as read: a closing bracket too many; dropping it and adding an outer opening one give the same truth function, the ink has neither extra bracket"),
"L12": (6, "r12.1", "reading", "The left side has no bracket after C.", "standing and proposal each against (A | C) & (B | C)", "see L11", "shown 97", C, "required", "first: doubt, confirmed by calculation"),
"L13": (6, "r13", "step", "If C is wahr, both expressions have the value wahr.", "T for C in both sides, reduced only by the rules of r16–r17", "-", "-", H, "-", "left side taken as in L11"),
"L14": (6, "r14", "step", "Otherwise both expressions have the same value as A&B.", "F for C in both sides, reduced only by the rules of r16–r17", "-", "-", H, "-", "left side taken as in L11; the rules used stand only after the proof"),
"L15": (6, "r15", "equivalence", "(A∨B)&C is the same truth function as the formula on the right.", "(A | B) & C <-> ( & B) | (A & C)", r"r15.5: $(\,\&\,B) \lor (A \,\&\,C)$ → $(A\,\&\,C) \lor (B \,\&\,C)$", "shown 98", C, "-", "ill formed as read; the smallest repair by calculation (C in the gap) is not what the ink has; the ink has another filling that also passes"),
"L16": (6, "r15.5", "reading", "The right side is (A&C)∨(B&C).", "standing and proposal each against (A | B) & C", "see L15", "shown 98", C, "required", "first: doubt; a change is required, the calculation alone leaves 8 of 81 fillings, the ink chooses this one"),
"L17": (6, "r16.1–r16.7", "equivalence", "A&wahr has the same value as A.", "A & 1 = A", "-", "-", H, "-", "-"),
"L18": (6, "r16.8–r16.14", "equivalence", "A&falsch always has the value falsch.", "A & 0 = 0", "-", "-", H, "-", "-"),
"L19": (6, "r17.1–r17.7", "equivalence", "A∨falsch has the same value as A.", "A | 0 = A", "-", "-", H, "-", "-"),
"L20": (6, "r17.8–r17.14", "equivalence", "A∨wahr always has the value wahr.", "A | 1 = 1", "-", "-", H, "-", "-"),
"L21": (6, "r19", "count", "There are two (distributive) laws and so the analogy to +, · is of a double kind.", "both laws two-valued; both with + and * for numbers 0..3", "-", "-", H, "-", "laws taken with L11 and L15; in arithmetic only one of the two holds"),
"L22": (7, "r00", "equivalence", "A&A is the same truth function as A.", "A & A <-> A", "-", "-", H, "-", "-"),
"L23": (7, "r01", "equivalence", "Likewise A∨A.", "A | A <-> A", "-", "-", H, "-", "-"),
"L24": (7, "r02–r04", "equivalence", "The disjunction of r02 is transformed into the product of r03–r04.", "(A&B&C)|(B&C&D) <-> token r03.1 (& r04)", "-", "-", H, "-", "-"),
"L25": (7, "r02–r03", "step", "The product comes from r02 by the first distributive law.", "set of all X|Y, X in A,B,C, Y in B,C,D, against the members of r03.1", "-", "-", H, "-", "nothing missing, nothing foreign"),
"L26": (7, "r03.1, r04.1", "reading", "r03 ends with (D∨A); the last two members stand in r04 only.", "members of r03.1 with r04.1, as standing and as proposed", "-", "shown 97", H, "allowed", "first: the row itself has six members, seen so in the ink; the transcribed token holds r04 as well, so the two rows together repeat two members; a matter of row division, no claim fails, not entered"),
"L27": (7, "r05", "equivalence", "(A∨B)&B has the same value as B.", "(A | B) & B <-> B", "-", "-", H, "-", "-"),
"L28": (7, "r06", "equivalence", "(A&B)∨B has the same value as B.", "(A & B) | B <-> B", "-", "-", H, "-", "-"),
"L29": (7, "r03–r04", "step", "The underlined members can be left out by r05.", "underlined set = members containing B or C beside another letter; rest equivalent", "-", "-", H, "-", "the one two-letter member not underlined is the one that must stay"),
"L30": (7, "r07", "equivalence", "What is left is the formula of r07.", "(A&B&C)|(B&C&D) <-> token r07.4", r"r07.4: $B\,\&\,C\,\&\,A ﬂor D)$ → $B\,\&\,C\,\&\,(A \lor D)$", "shown 98", C, "-", "damaged token: opening bracket and the sign ∨ lost; the bracketing (B&C&A)∨D fails"),
"L31": (7, "r07.4", "reading", "The result is B&C&(A∨D).", "standing and proposal each against r02", "see L30", "shown 98", C, "required", "first: doubt, confirmed by calculation"),
"L32": (7, "r09.2", "provable", "A&Ā is always falsch.", "contradiction(A & ~A)", "-", "-", H, "-", "-"),
"L33": (7, "r09.5", "provable", "A∨Ā is always wahr.", "taut(A | ~A)", "-", "-", H, "-", "-"),
"L34": (7, "r08–r12", "other", "The three steps produce the conjunctive and the disjunctive normal form.", "the three steps programmed; 1500 random formulas in A,B,C", "-", "-", H, "-", "evidence, not a proof; step 1 needs A→B = Ā∨B, step 2 double negation, neither stated on the pages"),
"L35": (7, "r13–r14", "equivalence", "A~B becomes (A→B)&(B→A).", "(A <-> B) <-> (A -> B) & (B -> A)", "-", "-", H, "-", "~ taken as equality of truth value"),
"L36": (7, "r14–r15", "step", "Removing the arrows gives (Ā∨B)&(B̄∨A).", "replace X -> Y by ~X | Y, compare sign for sign", "-", "-", H, "-", "-"),
"L37": (7, "r15", "other", "This is a conjunctive normal form.", "shape test", "-", "-", H, "-", "-"),
"L38": (7, "r15–r16", "step", "Multiplying out gives the four members of r16.", "products of the members, compared in order; equivalence", "-", "-", H, "-", "all bars confirmed"),
"L39": (7, "r16–r17", "table", "The members under which 'falsch' stands are always falsch.", "contradiction() of each member of r16.1", "-", "-", H, "-", "position of the two words from the overview: under members 2 and 3"),
"L40": (7, "r16–r18", "step", "There remains (A&B)∨(Ā&B̄).", "members of r16 that are no contradictions = members of r18.1", "-", "-", H, "-", "also commuted once (B&A to A&B)"),
"L41": (7, "r18", "table", "The formula says: A, B both wahr or both falsch.", "values at the four pairs; <-> A~B", "-", "-", H, "-", "-"),
"L42": (8, "r01–r02", "count", "The square has a field for each pair of values.", "fields 1 ww, 2 fw, 3 wf, 4 ff (A over the columns, B at the rows)", "-", "-", H, "-", "arrangement of the numbers taken from the photograph, 1 2 over 3 4"),
"L43": (8, "r04.1–r04.5", "table", "A&B is wahr in the first field.", "true exactly in field 1", "-", "-", H, "-", "tested with 'only', which the proof needs"),
"L44": (8, "r05.1–r05.5", "table", "Ā&B is wahr in the second field.", "true exactly in field 2", "-", "-", H, "-", "-"),
"L45": (8, "r06", "table", "A&B̄ is wahr in the third field.", "true exactly in field 3", "-", "-", H, "-", "-"),
"L46": (8, "r07", "table", "Ā&B̄ is wahr in the fourth field.", "true exactly in field 4", "-", "-", H, "-", "-"),
"L47": (8, "r06.1", "reading", "The bar over A is cancelled.", "field of ~A & ~B against field of A & ~B", "-", "shown 96", H, "required", "first: keep; with the bar the row would repeat r07; the cancelling strokes are plain"),
"L48": (8, "r08–r10.3", "provable", "Every truth function of A, B is a disjunction of the four.", "functions of the 16 subsets of the four", "-", "-", H, "-", "complete enumeration, so a proof"),
"L49": (8, "r10.4–r14", "step", "One takes those in whose field the function is wahr.", "for each of 16 functions: that disjunction = the function", "-", "-", H, "-", "complete enumeration"),
"L50": (8, "r03–r04", "count", "Only the always false function is a disjunction without members.", "functions wahr in no field", "-", "-", H, "-", "-"),
"L51": (8, "r05.6–r05.8", "provable", "Another representation of it is A&Ā.", "contradiction(A & ~A)", "-", "-", H, "-", "-"),
"L52": (8, "r16–r18", "table", "The conjunctions for three variables.", "each true in exactly one of 8 fields, all fields met", "-", "-", H, "-", "all bars confirmed as a system; first A of r18 without bar (cancelled in the ink)"),
"L53": (8, "r19.1–r19.2", "count", "The conjunctions listed belong to the 'first field'.", "number of fields covered by the list = 1", "r19.1: erstes → 8; r19.2: feld → felder", "shown 96", C, "-", "read as a remark on the list just before it"),
"L54": (8, "r19.1–r19.2", "reading", "The remark is '8 Felder'.", "number of fields covered by the list = 8 = 2^3", "see L53", "shown 96", C, "required", "first: two doubts, confirmed by the count"),
"L55": (8, "r13, r19–r20", "provable", "Every truth function of A, B, C is a disjunction of these.", "functions of the 256 subsets; same selection rule", "-", "-", H, "-", "complete enumeration"),
"L56": (8, "r20.4–r20.5", "other", "This is the disjunctive normal form.", "shape test", "-", "-", H, "-", "-"),
"L57": (8, "r21–r23", "equivalence", "The three formulas are the same truth function.", "~(A&B&C), ~(A&B) | ~C, ~A | ~B | ~C", "-", "-", H, "-", "A&B&C grouped to the left; the law for two members is used, not stated"),
"L58": (8, "r24", "equivalence", "Likewise for the disjunction.", "~(A|B|C), ~(A|B) & ~C, ~A & ~B & ~C", "-", "-", H, "-", "as L57"),
"L59": (8, "r25", "step", "One of the two laws can be derived from the other.", "bar the letters, negate both sides, move the bars in: compare sign for sign", "-", "-", H, "-", "tested for the two distributive laws of page 6; the pair r23/r24 is related in the same way, so the calculation does not say which pair is meant"),
"L60": (8, "r26", "other", "There is a transition from the disjunctive to the conjunctive normal form.", "254 functions of A,B,C, two methods", "-", "-", H, "-", "only announced on the page; the methods are ours"),
"L61": (5, "r04.5–r04.8", "count", "Judgements are of two forms.", "-", "-", "-", N, "-", "informal; the first reader leaves the words open"),
"L62": (6, "r19.2–r19.3", "reading", "The two laws are called distributive.", "-", "-", "-", N, "allowed", "first: doubt on a word; no formula depends on it; L21 fits it, L15 and L11 are the two laws"),
"L63": (7, "r12.4–r12.5", "reading", "Step 3 applies the laws of calculation of page 6.", "-", "-", "-", N, "allowed", "first: doubt on a word; L34 shows that the distributive laws of page 6 do what step 3 needs"),
"L64": (8, "r25.4", "reading", "The laws of r25 are the distributive ones.", "-", "-", "-", N, "allowed", "first, already on record; the calculation (L59) does not choose between this pair and r23/r24; only the shape of the word does"),
"L65": (8, "r13.9", "other", "The function named in r13 is the one to be represented.", "-", "-", "-", N, "-", "a word; the selection rule (L49) needs the given function there, first reader's 'slip' is right in sense"),
}
res = {n: fn()[0] for n, fn in R.CHECKS}
with open(os.path.join(R.ROOT, "ledger.tsv"), "w", encoding="utf8") as o:
    for k, (pg, pl, kind, say, form, rep, ink, st, early, note) in D.items():
        r = ("PASS" if res[k] else "FAIL") if k in res else "not checkable"
        row = [k, str(pg), pl, kind, say, form, r, rep, ink, st, early, note]
        assert len(row) == 12 and not any("\t" in x or not x for x in row)
        o.write("\t".join(row) + "\n")
assert set(res) <= set(D)
v = list(res.values()); print(len(D), sum(v), len(v) - sum(v), len(D) - len(v))
