"""Joins the texts of the claims with the results of run_all.py and writes ledger.tsv."""
import subprocess, sys
out = subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
R = {l.split("\t")[0]: l.split("\t")[1:] for l in out.splitlines()}
H, C, N = "holds as read", "holds with a change the ink shows", "not checkable"
D = r"""
L01|5|r22.3|reading|The heading announces the introduction of the unread signs as truth functions.|-|¤ → $\&, \lor, \seq, ^-$|shown 97|C|A family: any list of the connectives used on pages 5-9 fits a heading; the calculation says nothing here. The ink alone decides: four signs with commas between them (ampersand, v, arrow, a lone bar high on the line).
L02|5|r23.1-r24.6|other|The arrow is to be such a truth function that A and A->B are both true only if B is also true.|A, A->B true => B true; all 16 two-place functions tried|-|-|H|The condition alone leaves 8 functions; rows 24 and page 6 row 1 fix the one meant.
L03|5|r24.7-page 6 r01.5|table|true->false has the value false; otherwise A->B has the value true.|table of A -> B: false at (true, false), else true|-|-|H|-
L04|6|r07, r09|other|(Every horse has five feet) -> (two horses together have 11 feet) has the value true.|(4=5) -> (2*4=11)|-|-|H|The feet of a real horse (4) are put in by me. Not derivable from the antecedent (2*5=10): the point of the example.
L05|6|r08, r09|other|(Every horse has five feet) -> (two horses together have 8 feet) has the value true.|(4=5) -> (2*4=8)|-|-|H|False antecedent, true consequent; with L04 both lines of the table with a false antecedent are exemplified.
L06|6|r10.4-r10.8|equivalence|A&(B&C) is the same truth function as (A&B)&C.|A & (B & C) <-> (A & B) & C|-|-|H|-
L07|6|r11.1-r11.3|equivalence|Correspondingly for v (associativity).|A v (B v C) <-> (A v B) v C|-|-|H|The formula is not written out on the page.
L08|6|r11.4-r11.8|equivalence|A&B is the same truth function as B&A.|A & B <-> B & A|-|-|H|-
L09|6|r12.1-r12.7|equivalence|(A&B)vC) represents the same truth function as (AvC)&(BvC).|(A & B) | C)  against  (A | C) & (B | C)|r12.1: $(A\,\&\,B)\lor C)$ → $(A\,\&\,B)\lor C$|shown 98|C|As typed it is no formula (stray closing bracket). All one-bracket repairs that pass are the same formula. The ink has no bracket after C.
L10|6|r13-r14|step|If C is true both expressions are true; otherwise both have the value of A&B.|the two cases, for (A & B) | C and (A | C) & (B | C)|-|-|H|Proof of row 12 by cases; complete.
L11|6|r15.1-r15.5|equivalence|(AvB)&C is the same truth function as ( &B)v(A&C).|( & B) | (A & C)  against  (A | B) & C|r15.5: $(\,\&\,B) \lor (A \,\&\,C)$ → $(A\,\&\,C) \lor (B\,\&\,C)$|shown 98|C|As typed a letter is missing. Supplying only that letter gives C&B, which would pass; the ink shows instead both members complete, in the order A&C, B&C. The calculation alone would have led to the wrong wording.
L12|6|r16.1-r16.7|table|A & true has the same value as A.|A and T = A for both values of A|-|-|H|-
L13|6|r16.8-r16.14|table|A & false always has the value false.|A and F = F|-|-|H|-
L14|6|r17.1-r17.7|table|A v false has the same value as A.|A or F = A|-|-|H|-
L15|6|r17.8-r17.14|table|A v true always has the value true.|A or T = T|-|-|H|-
L16|6|r19.5-r19.11|other|There is a double kind of analogy with + and x.|both distributive laws for & v; the two for + x over -3..3|-|-|H|Taken as: either of & v may play the part of +, since both distributive laws hold, while + and x have only one. The informal word analogy is formalised by me.
L17|7|r00|equivalence|A&A is the same truth function as A.|A & A <-> A|-|-|H|-
L18|7|r01|equivalence|Likewise AvA.|A v A <-> A|-|-|H|-
L19|7|r02-r04|step|The disjunction of row 2, multiplied out by the distributive law, gives the conjunction of rows 3-4.|{A,B,C} x {B,C,D} as set of members; and (A&B&C) v (B&C&D) <-> the conjunction|-|-|H|r03 as transcribed already contains the two members that stand on row 4 of the paper; the machine text of r04 repeats them. On the paper each stands once.
L20|7|r03-r06|step|The underlined members can be left out.|members that contain another member = underlined members|-|-|H|All five underlinings are confirmed, and that B, C and D v A are not underlined.
L21|7|r05|equivalence|(AvB)&B has the same truth value as B.|(A | B) & B <-> B|-|-|H|-
L22|7|r06|equivalence|(A&B)vB has the same truth value as B.|(A & B) | B <-> B|-|-|H|-
L23|7|r07.4|reading|So we get (unread): the conjunction that is left after the underlined members are dropped.|all absorption-free conjunctions of letters and two-letter disjunctions equal to row 2|¤ → $B\,\&\,C\,\&\,(A \lor D)$|shown 98|C|Exactly one candidate, up to the order of the letters. The ink shows it, with A v D for the D v A of row 3.
L24|7|r09.2-r09.4|table|A & not-A is always false.|A & ~A contradictory|-|-|H|-
L25|7|r09.5-r09.7|table|A v not-A is always true.|A | ~A tautology|-|-|H|-
L26|7|r08-r12|other|Removing -> and ~, driving the negation to the variables and applying the laws for & and v yields conjunctive and disjunctive normal forms.|the three steps as a program on 684 formulas, both forms compared with the formula|-|-|H|A test on samples, not a proof for all formulas.
L27|7|r13-r14|step|A~B is transformed into (A->B)&(B->A).|(A <-> B) <-> ((A -> B) & (B -> A))|-|-|H|-
L28|7|r14-r15|step|(A->B)&(B->A) is transformed into (not-A v B)&(not-B v A), a conjunctive normal form.|equivalence of the two rows|-|-|H|-
L29|7|r15-r16|step|Multiplied out this is the four-membered disjunction of row 16.|{~A,B} x {~B,A} as set of members, and equivalence|-|-|H|-
L30|7|r16.2-r17.1|table|The second and the third member of row 16 are false.|which members of row 16 are contradictory|-|-|H|The word stands twice on the paper, under B & not-B and under not-A & A.
L31|7|r18.1|reading|What is left (unread) says: A, B both true or both false.|all disjunctions of one to three two-letter members without false members, against the sentence|¤ → $(A\,\&\,B) \lor (\overline{A}\,\&\,\overline{B})$|shown 98|C|One candidate, up to order, if it is what remains of row 16; from the sentence alone also A~B and rows 14, 15 (a few). The ink shows the first, with A & B in front.
L32|8|r01-r07|table|The four conjunctions are true in the first, second, third and fourth field of the table.|field 1 (A true, B true), 2 (false, true), 3 (true, false), 4 (false, false); where each conjunction is true|-|-|H|Columns A, rows B, as drawn. On row 6 a bar over A is struck out on the paper; the calculation confirms the deletion.
L33|8|r03-r04, r08-r10|count|Every truth function of A, B is a disjunction of the four; only the always false one appears as a disjunction without members.|all 16 subsets of the four conjunctions and the functions they give|-|-|H|-
L34|8|r05.7-r05.8|equivalence|Another representation of the always false function is A & not-A.|A & ~A contradictory|-|-|H|-
L35|8|r10-r14|step|Those of the functions are taken as members in whose field the function to be represented is true.|for each of the 16 functions: members taken = fields with the value true|-|-|H|-
L36|8|r16-r18|reading|With three variables the conjunctions to be formed are those of rows 16-18; row 17 is unread.|all 8 sign choices for A, B, C less the five of rows 16 and 18|¤ → $\overline{A}\,\&\,B\,\&\,C, \ A\,\&\,\overline{B}\,\&\,C, \ A\,\&\,B\,\&\,\overline{C}$|shown 98|C|Exactly one candidate up to order: the three conjunctions with one negation. The ink shows them in the order of the negated letter. On row 18 a bar over the first A is struck out; confirmed.
L37|8|r19.1-r19.2|count|The conjunctions of rows 16-18 belong to one field, the first, as transcribed.|number of the eight conjunctions true in the first field; number of fields met by all eight|r19.1-2: Erstes Feld → 8 Felder|shown 90|C|Fails as read: only A&B&C is true in the first field. The first sign is a closed figure 8, without the long rising stroke of the four gallery cuttings of ersten and of row 4; the second outline has another ending than Feld on rows 4-7.
L38|8|r19-r20|count|Every truth function of A, B, C can be represented as a disjunction of these special functions.|all subsets of the eight and the functions they give|-|-|H|The empty disjunction is needed for one of the 256, as in L33.
L39|8|r21-r23|equivalence|not-(A&B&C), not-(A&B) v not-C and not-A v not-B v not-C are the same truth function.|the two equivalences|-|-|H|-
L40|8|r24|equivalence|Likewise not-(AvBvC), not-(AvB) & not-C and not-A & not-B & not-C.|the two equivalences|-|-|H|-
L41|8|r25|step|One of the two laws of page 6 (rows 12, 15) is derived from the other.|negate the letters, negate both sides, drive the bars inward: compare with the other law sign by sign|-|-|H|The page only names the derivation; the route by negation is mine, suggested by rows 21-24. It works for the distributive laws, which supports the doubt already on record for r25.4; not repeated in changes.tsv.
L42|8|r26|step|There is a passage from the disjunctive to the conjunctive normal form.|multiplying out all 255 non-empty disjunctive forms in A, B, C|-|-|H|The page only names it; page 7 rows 2-7 is a worked case.
L43|6|r19.1-r19.4|other|The row announces two representations for laws, as transcribed.|-|r19.2-3: Darstellungen für → distributive|shown 93|N|No computable content as transcribed, so no refutation and no line in changes.tsv. But L16 shows that exactly two distributive laws are on the page (rows 12, 15), and the ink agrees sign for sign with both gallery cuttings of distributiven and with page 8 r25.4. No separate outline for the word of token 3.
L44|7|r12.4-r12.5|other|Step 3 applies the right laws for & and v, as transcribed.|-|r12.4-5: rechten Gesetze → Rechengesetze|shown 90|N|No computable content, no line in changes.tsv. The outline is the same as that of page 6 r10.1, transcribed Rechengesetze, followed there too by the signs for & and v.
"""
with open("ledger.tsv", "w") as o:
    for l in D.strip().split("\n"):
        # split at bars; "|" inside the formal claim is restored from the ends
        p = l.split("|"); head, tail = p[:5], p[-4:]; claim = "|".join(p[5:-4])
        i, page, place, kind, says = head; rep, ink, st, note = tail
        res = R[i][0] if i in R else "not checkable"
        if i in R: note = (note + " " if note != "-" else "") + "Computed: " + R[i][1]
        if i in ("L01",): st = "C"
        row = [i, page, place, kind, says, claim, res, rep, ink, {"H": H, "C": C, "N": N}[st], "-", note]
        assert len(row) == 12 and not any("\t" in x for x in row) and all(row), row
        o.write("\t".join(row) + "\n")
