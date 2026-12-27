# Referee report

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
