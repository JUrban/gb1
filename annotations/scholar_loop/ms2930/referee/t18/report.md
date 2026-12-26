# Referee: R249, fractions and cuts (page 107, r15-r19)

**Verdict: stands, with a gap.** The gap is in C5; I close it below.

## Statement
The page only defines; it states no law. Fractions are pairs of numbers ≠ 0; (m,n) < (p,q) is q·m < p·n; equivalence is q·m = p·n, "usw."; a cut is a set of fractions "mit vier Eigenschaften". I compared r12-r19 with the photographs: the formulas are plain and `answer.md` uses exactly these. So F1-F12 and F17 are laws of the page's own definitions, which is what the item asks for. F13-F16 concern a sum and product the page does not define. C1-C6 rest on a supplied list of four properties. The answer says so. The statement is the page's in part.

On the list: r21 of the page refers (reading doubtful) to a book by Landau. From memory, a cut there is a set that is not empty and not everything, whose members all lie below all non-members, and which has no greatest member. On pairs, the middle clause equals property (3) plus closure under ~ (J06). By C1, with (4), the two lists define the same sets. This supports the list without proving it.

## Steps
* **Step 1.** Correct. Z(0) and Z(Sb) are proved in both directions. Two things are used and not said:
  * Sums and products are numbers. This is an induction, and is already contained in the condition "exactly one number z" of page 106.
  * a+n does not depend on which domain 0..n the function is taken on. This is the uniqueness proved in `units/c26/proofs.md`, 2, step 5.
* **"Nine equations".** The checker also uses induction (13 times). Its source, not named, is page 104 (r18-r20): no gap.
* **F1-F17.** All follow. The checked formulas say what the text says, with ≠ 0 where needed.
* **C1-C4, C6.** Follow. C1 really needs (4): the fractions below 1 together with (1,1) alone satisfy (1)-(3) but omit (2,2) (J09).
* **C5: the gap.** The text claims it for every non-empty family of cuts inside one cut. In the checker all variables range over numbers (its induction rule concludes "for all x"), so the index i does too. K27 thus proves C5 only for families indexed by numbers. A family need not be countable. **Closed** in two ways:
  1. By hand. Let U be the union of any non-empty family inside a cut D. U contains only fractions. (1) Some member of the family exists and is not empty. (2) A fraction outside D is outside U. (3) and (4): if x is in U, it is in some K of the family; every smaller fraction and some greater member lie in K, so in U. U includes every K, and any set including every K includes U.
  2. In the derivation itself, i is never used as a number: in every step it stands only in the index place, and no induction occurs after the laws of numbers (J10). So it holds for any index domain.

## The programs
All 31 checks pass. I read the kernel: the rules for quantifiers, witnesses and induction carry the right variable conditions. Truth tables and congruence closure are sound. The normal forms are switched on only after the laws they need are proved, and dropping common summands is justified by the two cancellation laws.

* K27 tests less than claimed (above).
* K01 is a small sample for the sets, and for the recursions a computation with ordinary integers.
* `run_all.py` writes out again only 10 of the 26 statements on fractions and cuts. For the other 16 the label is not compared with the formula. I read those 16 in `fractions_cuts.py`; they match their labels.

## My own checks
12, all pass; no counterexample. J01-J09 use none of the first reader's code: numbers built as sets; F1-F17 on all triples with members 1 to 5 and on 20000 large or close triples; C2 on a grid of nine fractions; five concrete cuts; the four sets of C6. J10-J12 examine his checker, with 4000 random formulas against its normal form.

The proposed table entry, "stated, proof supplied by a reader", is right.
