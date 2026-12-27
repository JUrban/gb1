rows = [
("S1","yes","rows of p050 r17-r21; boundedness presupposed from p017 (not openable)","yes","yes"),
("S2","yes","S4 and the listed means (p055 r28-r31, p047 r08-r11)","yes","in part: p050 r22 says V is not among the formed relations; the reason 'as an expression' is the reader's"),
("S3","yes","S4 and a condition carried over from p028 r01-r07","yes","in part: p050 r23-p051 r01 say independent of the boundary; the condition is not on these pages"),
("S4","yes","p051 r01-r03","yes","yes"),
("S5","yes","S3 and S4","yes","in part: p051 r04 says the formalism is extended; 'proves the form claim' is the reader's"),
("S6","yes","p051 r05-r10","yes","yes"),
("S7","yes","S13 (with S9-S12) and S8","yes","in part: p051 r11-r12 give the expectation and the one word; the justification is supplied"),
("S8","yes","Loewenheim-Skolem; V = the one real; K = all relations","yes","-"),
("S9","yes","arithmetisation (Goedel, from memory)","yes","-"),
("S10","yes","induction on number of signs, excluded middle","yes","-"),
("S11","yes","induction on n; Sat_0 finite case distinction over finitely many B's; S9","yes","-"),
("S12","yes","(b), i.e. S10 and S11","yes","-"),
("S13","yes","Cantor diagonal on S12","yes","-"),
("S14","yes","finite sums expressible; S11; c at most 1/2","yes","-"),
("S15","yes","ternary gaps: different beginnings give disjoint intervals","yes","-"),
("S16","yes","S10, S11, S14, S15, gapless pairing","yes","-"),
("S17","yes","(h): increasing c_n, S16, S15, S13","yes","-"),
("S18","yes","only: quantifying over K becomes quantifying over the index e","no: D(e,x) indexes one-place predicates; two-place R needs pairing of the arguments (or satisfaction on pairs), available from + and times","-"),
("S19","yes","S6, p044 r05-r11, S13, S8","yes","in part: p051 r13-r15 state it; the reading of the domain and both consequences are the reader's"),
]
open("steps.tsv","w").write("".join("\t".join(r)+"\n" for r in rows))
line = ["stands, with a gap","82","S18","in part","3","6",
 "The main theorem and its lemmas hold and the limits against the page are declared; only the side step S18 omits the pairing that reduces two-place relations to the one-place enumeration, which is closed in one line.",
 "yes","yes"]
open("referee.tsv","w").write("\t".join(line)+"\n")
report = """# Referee report

**Verdict: stands, with a gap (S18, small, off the main line). Certainty 82.**

## The statement
In part the page's. p050 r22-p051 r04 give the claim that V lies outside the formed relations, independent of the boundary, with the reason that V quantifies over relations. The reader proves this for V as an expression (under a condition taken from p028, not on these pages) and, for equivalence, only for finitely many basic relations including + and times and a constructed P. p051 r11-r15 are covered for such stocks and, for the second horn, under the reader's reading of 'domain of basic relations'. The reader says all this. Calculus and axiom (r07-r10) are as on the page.

## Steps
Photographs of pages 50 and 51 and cited rows of pages 28, 44, 47 were looked at (other pages only as machine reading; p017 gave the boundedness rows). The p055 insertion was seen only as reproduced in p050 text.md.
- S9-S17: followed by hand. Uniqueness, definability of each Sat_n (needs finitely many basics), enumeration D, diagonal, recovery of the set from the cut, P true of exactly the R_n, V outside K: correct. S13 makes the axiom false for these stocks.
- S8: correct (countable elementary submodel containing all numbers).
- S18: the claim is true, but D(e,x) enumerates one-place predicates while R in V is two-place. Close it: for two-place R in K the predicate R(left z, right z) is in K, so (ER)F(R) becomes (Ee)F(D(e, pair(.,.))). Then the theorem applies to the stock with D.
- S2, S3, S5, S7, S19: 'on the page' only in part (see steps.tsv); the reader's text marks the additions.
- Principles: the needed ones are named (induction and excluded middle only in steps.tsv, not in section 4). None is used silently beyond that.
- Readings (r22.6, r12.7): plausible, not settled by me; neither changes the argument.

## Verdict and table
'sound with a supplement' is the right word. Keeping R101 and R103 'stated, tested only' with a note is right for the lines as worded (general boundary and general stock are not proved, and fail for some). The notes should record that a hand proof now exists for the + and times case, including expressibility of the enumeration.

## The reader's programs (all 13 pass)
Finite instances only, as stated. Three test less than claimed:
- K07: the 'no greatest pair' assertion cannot fail (the midpoint is between by construction); the union test on a finite chain is trivial.
- K09: only a one-place relation variable and one-place A; cited for 'with = alone it holds', which also concerns r08.
- K12: 'P true of one member' and 'K = all' cannot fail.
K04 is a random sample without 'or' and '->'; K13 tests the reading only.

## My checks (checks/run_all.py, J01-J06, all pass)
Recovery of the set from the cut including infinite tails; the pairing is gapless; a real search for a larger pair in the cut; a toy Tr where P holds of exactly the three cuts and the largest is the cut of the union; uniqueness of the clauses with 'or', '->', a quantifier (2^20 candidates); the two-place axiom with = alone (the case K09 omits). No counterexample found.
"""
open("report.md","w").write(report)
open("done.txt","w").write("stands, with a gap\n")
print(len(report.split()), len(rows))
