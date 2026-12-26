"""Writes ledger.tsv from the table below and the results of run_all.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all as R
H, C, F, N = "holds as read", "holds with a change the ink shows", "fails on the paper", "not checkable"
D = "-"
T = [
("L01",17,"r07.4-r07.5","count","The system of Frege is on page 16.","search of whole.md",D,D,H,D),
("L02",17,"r01-r06","provable","From identical formulas, by substitution and detachment, only identical formulas are obtained.","taut kept under subst; A, A -> B follows B",D,D,H,"by table for detachment, by sample for substitution; the general statement is an easy induction"),
("L47",17,"r08-r13","other","Remarks: only with implication do the formulas get their plain meaning; the rule of inference singles out implication; compression as a direction.","-",D,D,N,"informal"),
("L03",17,"r14.4-r14.6","equivalence","A|B|C has the meaning A -> B&C.","~(A & ~(B & C)) <-> (A -> (B & C))",D,D,H,"main stroke taken first; on the paper the first stroke is the taller one; with the other grouping the claim fails"),
("L04",17,"r14.3-r16.2","step","From A and A|B|C a conclusion is drawn, by which A and B (as read: A, B and C) are eliminated at once.","conclusion c among the letters not eliminated, follows([A, ~(A & ~(B & C))], c)","r15.6: C in the sentence -> C below the line of r14.4, conclusion of the schema","shown 96",C,"T row, entered as doubt; the letter itself is right, its place in the text is not"),
("L05",17,"r17.6-r17.10","step","U must not occur in the two formulas (condition for the substitutions of page 18).","U := fA in F, once with U absent, once with fA = U -> A",D,D,H,"needed for the step p18 r03-r04; says nothing on the word already on record at r17.6"),
("L06",18,"r01.4","axiom","A -> (B -> A) is an identical formula.","taut(A -> (B -> A))",D,D,H,D),
("L07",18,"r03-r04","step","fA for U in F gives r04.","S((fA -> (fB -> U)) -> U, U := fA) = (fA -> (fB -> fA)) -> fA",D,D,H,D),
("L08",18,"r05-r06","step","r05 comes by substitution from A -> (B -> A).","S(A -> (B -> A), A := fA, B := fB) = fA -> (fB -> fA)",D,D,H,D),
("L09",18,"r07","step","The rule of inference gives fA.","mp(r05, r04, fA)",D,D,H,D),
("L10",18,"r10-r11","step","A -> (B -> A) for A and C for B gives r11.","S(A -> (B -> A), A := A -> (B -> A), B := C) = r11",D,D,H,"simultaneous substitution"),
("L11",18,"r08-r09, r12","step","One application of the rule then gives C -> (A -> (B -> A)).","mp(A -> (B -> A), r11, r09)",D,D,H,D),
("L12",18,"r13-r15","step","fA for C and B, fB for A in r13 gives r15.","S(C -> (A -> (B -> A)), C := fA, B := fA, A := fB) = fA -> (fB | (fA -> fB))",r"r15.1: $\mathfrak{A} \to (\mathfrak{B} \lor (\mathfrak{A} \to \mathfrak{B}))$ -> $\mathfrak{A} \to (\mathfrak{B} \to (\mathfrak{A} \to \mathfrak{B}))$","shown 99",C,"misreading of an arrow; the substitution is simultaneous (fA may contain A)"),
("L13",18,"r16-r17","step","fA -> fB for U in an unread formula gives r17.","S(X, U := fA -> fB) = r17 for X among F, G, A -> (B -> A), r09, r15",r"r16.10: ¤ -> $\mathfrak{F}$","shown 97",C,"PASS is for X = F, the only candidate that passes"),
("L14",18,"r18.1-r18.4","step","The rule of inference (r15, r17) gives fA -> fB.","mp(r15, r17, fA -> fB)",r"r15.1: as in L12","shown 99",C,"same repair as L12"),
("L15",18,"r18.5-r18.12","step","As fA is already derived, fB as well.","mp(fA, fA -> fB, fB)",D,D,H,D),
("L16",18,"r01-r02","provable","From F and A -> (B -> A) both fA and fB can be derived.","derivation of the page run with three pairs of concrete formulas",D,D,H,"run with the rows as corrected in L12, L13"),
("L17",19,"r05.3-r05.6","count","The auxiliary variables are C, D, U, V.","names(G) minus F = {C, D, U, V}",r"r05.3-r05.6: [$C, D, \mathfrak{U}, \mathfrak{V}$?] -> the same, certain","shown 97",H,"confirms a reading marked as uncertain; a struck A stands before the C"),
("L18",19,"r05","step","C, D, U, V do not occur in F, F being the formula of page 17 to which the task is reduced (r02-r04).","U not in names((fA -> (fB -> U)) -> U)",D,"not shown 95",F,"same letter U on both pages: a clash of names, not an error of thought; read literally the step p20 r01-r03 also changes the U in F; with U renamed in one of the two the derivation goes through (L32)"),
("L19",19,"r08-r09","step","F for D and C for V in G gives r09.","S(G, D := FF, V := C) = r09",r"r08.4: [$D$?] -> $D$; r08.5: [$C$?] -> $C$","shown 96",H,"confirms two uncertain readings; the C stands above a struck formula"),
("L20",19,"r10.1-r11","step","fC for C in r09 gives r11.","S(r09, C := L) = r11, L unanalysed",D,D,H,D),
("L21",19,"r10.7-r10.11, r16.13-r17.1","step","fC is the abbreviation of r10.11, and r17.1 is what it stands for.","C -> (D -> ~C) = C -> (D -> C)",r"r10.11: $C \to (D \to \overline{C})$ -> $C \to (D \to C)$","shown 98",C,"no bar in the ink; as read it is not even identical"),
("L22",19,"r12-r14","step","fC for V and F for U in an unread formula gives r14.","S(X, V := C -> (D -> ~C), U := FF) = r14 with fC written out, for X among F, G, A -> (B -> A), r09, r11",r"r12.3: ¤ -> $\mathfrak{G}$ (and r10.11 as in L21)","shown 95",C,"r12 is the insertion that belongs into r13 before 'die Einsetzung'; r13.3 has the same sign G a second time, it stands on the paper once"),
("L23",19,"r15","step","The rule of inference gives U -> fC.","mp(r14, r11, U -> L)",D,D,H,D),
("L24",19,"r16","step","With G for U one gets fC.","mp(G, S(U -> L, U := G), L)",D,D,H,"one more detachment, not mentioned by him"),
("L25",19,"r17","step","From C -> (D -> C) comes A -> (B -> A).","S(C -> (D -> C), C := A, D := B)",D,D,H,D),
("L26",19,"r18","step","Also available: U -> (A -> (B -> A)), from r15.","S(U -> (C -> (D -> C)), C := A, D := B) = U -> (A -> (B -> ~A))",r"r18.3: $\mathfrak{U} \to (A \to (B \to \overline{A}))$ -> $\mathfrak{U} \to (A \to (B \to A))$","shown 98",C,"no bar over the last A"),
("L27",19,"r19","step","From r18 by substitution comes r19.","S(r18, U := C -> (D -> C), A := FF, B := V) = r19","r18.3: as in L26","shown 98",C,"same repair as L26"),
("L28",19,"r20, p20 r00","step","V -> F for V in G gives p20 r00.","S(G, V := V -> FF) = p20 r00",D,D,H,D),
("L29",20,"r01","step","The rule of inference gives U -> (V -> F).","mp(p19 r19, p20 r00, r01)",D,D,H,D),
("L30",20,"r02-r03.5","step","From it by substitution fC -> (fC -> F).","S(U -> (V -> FF), U := L, V := L) = L -> (L -> FF)",r"r03.1-r03.5: [$\mathfrak{C} \to (\mathfrak{C} \to \mathfrak{F})$?] -> the same, certain","shown 97",H,"confirms a reading marked as uncertain; needs U and V absent from F, see L18"),
("L31",20,"r03.8-r04","count","Two applications of the rule give F.","mp twice with L",D,D,H,D),
("L32",20,"r05-r06, p19 r01-r04","provable","From G alone F and A -> (B -> A), hence fA and fB, can be derived.","both derivations run one after the other for three pairs of concrete formulas",D,D,H,"with the variables of G different from those of F (L18) and with the changes of L12, L13, L21, L22, L26"),
("L33",20,"r07","provable","The construction extends to finitely many formulas.","one formula built for 3 and for 4 formulas by iteration, all recovered",D,D,H,"evidence for 3 and 4; the induction is immediate; he does not write how he extends it"),
("L34",20,"r08","other","Consideration that finitely many formulas suffice.",D,D,D,N,"argument not on the page; it is a theorem about all identical formulas"),
("L35",20,"r09","axiom","(A ~ B) -> (A -> B) is identical.","taut((A <-> B) -> (A -> B))",D,D,H,D),
("L36",20,"r10","axiom","(A ~ B) -> (B -> A) is identical.","taut((A <-> B) -> (B -> A))",D,D,H,D),
("L37",20,"r11-r12","other","Laws of calculation for &, v and negation; replaceability of equivalents.",D,D,D,N,"the laws are named, not written; what replaceability needs is in L39, L41, L43, L45"),
("L38",20,"r13.1","equivalence","(A -> B) ~ (not-A v B) is identical.","taut((A -> B) <-> (~A | B))",D,D,H,D),
("L39",20,"r14.1","provable","(A ~ B) -> (not-A ~ not-B) is identical.","taut((A <-> B) -> (~A <-> ~B))",D,D,H,D),
("L40",20,"r14.2-r14.8","equivalence","Struck out: A -> B replaced by not-A v B.","equiv(A -> B, ~A | B)",D,D,H,"struck; ink agrees with the uncertain reading; the struck beginning in r13 is a fragment"),
("L41",20,"r15.1","provable","(A ~ B) -> ((A & C) ~ (B & C)) is identical.","taut((A <-> B) -> ((A & C) <-> (B & C)))",D,D,H,D),
("L42",20,"r15.2","provable","(A v not-A) v B is identical.","taut((A | ~A) | B)",D,D,H,"in the right column, no connection stated"),
("L43",20,"r16.1","provable","(A ~ B) -> ((C & A) ~ (C & B)) is identical.","taut((A <-> B) -> ((C & A) <-> (C & B)))",D,D,H,"the antecedent of r15 is to be supplied"),
("L44",20,"r16.2","provable","A -> (B -> A & B) is identical.","taut(A -> (B -> (A & B)))",D,D,H,D),
("L45",20,"r17","provable","The same holds for v and for ->.","taut of the four formulas of r15 and r16 with | and with -> for &",D,D,H,D),
("L46",20,"r18","provable","((A -> B) & (B -> A)) -> (A ~ B) is identical.","taut(((A -> B) & (B -> A)) -> (A <-> B))",D,D,H,D),
]
assert sorted(t[0] for t in T) == R.ALL
with open(os.path.join(R.ROOT, "ledger.tsv"), "w", encoding="utf-8") as f:
    for i, pg, pl, kind, says, claim, rep, ink, st, note in T:
        res, what = getattr(R, i)()
        row = [i, str(pg), pl, kind, says, claim, res, rep, ink, st, "-", (what + ". " if res == "FAIL" else "") + note]
        assert len(row) == 12 and not any("\t" in c or not c for c in row)
        f.write("\t".join(row) + "\n")
from collections import Counter
print(Counter(getattr(R, i)()[0] for i in R.ALL), Counter(t[8] for t in T))
