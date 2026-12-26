# Referee's report on R249 (page 107, r15 to r19)

**Verdict: stands.** Certainty 92. No wrong or missing step, no counterexample. The statement is the page's only in part.

## The statement

* **Fractions: the page's definitions.** The photograph confirms them: pairs of numbers ≠ 0, (m,n) < (p,q) for q·m < p·n, and q·m = p·n for equivalence. The page states no law, so F1-F17 are consequences the reader chose. Sum and product (F13-F16) are marked as the reader's own.
* **Cuts: a reader's list.** The page has only "Menge von Brüchen mit vier Eigenschaften". C1-C6 hold for the list assumed in `answer.md`, openly. They are not shown for Bernays' own list.
* **One thing overlooked.** Row r21, just below, reads (with doubts) as a reference to Landau's forthcoming book. From memory: Landau has "not empty, not all", "every member is smaller than every non-member" and "no greatest member". The second differs from the reader's (3).
  * With (4) the two lists define the same cuts. Let x be in C, y not in C. If y < x, (3) puts y in C. If y ~ x, take z in C above x by (4); then y < z (F5), so y is in C. Hence x < y (F7). Conversely, if y < x and x is in C, y must be in C.
  * So C1-C5 hold for that list too; J09 finds it independent as well.

## The steps

* **Step 1.1, 1.2:** correct. That f on 0..n and on 0..Sn agree uses the uniqueness in `proofs.md` 2, step 5. I checked it.
* **Step 1.3:** correct. {0} is closed because 0 has no element. Z(b) ∪ {Sb} is closed because b is the only element of Sb.
* **"Nine equations":** the derivations also use induction. `answer.md` names it as a rule of the checker, but does not say where it comes from. Page 104 has it: the numbers with property A form a set that contains 0 and is closed under successor, so it contains all numbers. All inductions in `arith.py` are on formulas in =, +, ·, ≤, so separation gives the set. A missing reference, not a gap.
* **F1-F17:** the cancellation in F3 is right. In F4-F6 the factors s, n, q are ≠ 0 where needed. F13-F16 change only the first member; the second follows by commutativity (J05 tests both).
* **C1-C4:** the arguments are complete.
* **C5:** proved for an arbitrary set E as upper bound, which is more than needed.
* **C6:** the examples are right.
* **Ink:** r17 is plain. In r19 the outline before "Eigenschaften" does resemble "vor" in r13; "vier" by sense is reasonable.

## The programs

All 31 checks pass. I read the checker rule by rule: binding, the variable conditions, induction, the truth tables, congruence closure and the two normal forms. I found no unsound rule. The laws are therefore derived for all numbers, not sampled.

Remarks, none of which makes a check test less than `answer.md` claims:

* K04 compares constants and cannot fail.
* A comment in `run_all.py` says the statements are written out again and compared. This is done for 10 of 26. I compared ten more (F8-F16, C4): all agree with `answer.md` (J12). I read F7, F17 and C6a-d in the source.

## My own programs (12 checks, all pass)

* **J01, J02:** the page's recursion and Z(b) carried out on the sets 0, (0), ((0)), ….
* **J03-J06:** the laws of fractions: members 1 to 7 (all 117,649 triples for transitivity), 1 to 5 for sum and product. With 0 admitted, transitivity fails only through (0,0).
* **J07-J09:** all 512 sets built from nine classes of fractions cut at 1, √2, 2, 3, with (1,1) separated from its equivalents so that C1 is really tested. Exactly four are cuts. C1, C2, C5, C6 and the comparison of the two lists hold there.
* **J10, J11:** audit of the checker: 20,000 random equations and inequalities, 12,000 random truth-table steps; no unsound case.


**Table.** The proposed status is right, if the note on the list of cut properties stays. I would add the reference in r21.
