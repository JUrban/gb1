# Referee's report: R249, fractions and cuts (page 107, r15-r19)

**Verdict: stands, with a gap.** The gap is in C2, as written. I close it below. I found no false claim.

## The statement

The rows (photographs seen) read as the answer says: pairs of numbers ≠ 0; (m,n) < (p,q) for q·m < p·n; equivalence q·m = p·n, "usw."; a cut is a set of fractions "mit vier Eigenschaften". The page states definitions and no law. For fractions the laws proved are laws of exactly these definitions. For cuts they are laws of the reader's own list of four properties, and sum and product of fractions are also the reader's. The answer says both. The statement is the page's in part.

One thing the answer does not mention: page 124 (r01-r08, in `whole.md`) defines a cut (B, C) of an order: B and C not empty, C the complement of B, every B below every C, C closed upwards. No clause there says "no greatest member". This does not refute the list, but it is evidence on the point left open.

## The steps

**C2 (the gap).** "If x is in C and not in D, then no y in D has x < y or x ~ y, so y < x (F7) and y is in C." Only F7 is cited. Also used are (3) for D, C1 for D, and (3) for C.

C1 is not a formality. Let C be the fractions below (1,1) together with (2,2), and D the same fractions together with (1,1). Both have (1), (2), (3), and F7 holds. With x = (2,2) and y = (1,1) we have x ~ y, y is not in C, and neither set contains the other (J08, J09). (4) fails for both, so C2 itself is untouched, but the step needs (4) by way of C1.

*Closed:* let y be in D. If x < y, then x is in D by (3). If x ~ y, then x is in D by C1. So y < x by F7, and y is in C by (3). C1 stands just above, and K24 does use it.

**Step 2, premises.** The answer and `verdict.tsv` say "from nine equations". The laws of numbers also need complete induction, which is a rule of the program. It is available (page 104, r19-r23), but it is missing from Step 1 and from the list of what the proof rests on.

**F17.** True. It shows that "≠ 0" cannot simply be dropped. For transitivity alone, excluding (0,0) is enough (J07, members 0 to 4).

**The others follow.** Step 1.1-1.4, the chain in F3, C1 from (4), F5, (3), C3 (1)-(4) from F10, F7, F4, F8, and C5 for an arbitrary family. C4 and the laws F4-F16 have no argument in the text, only the program; I read their derivations and found the statements derived to be those claimed. In C6 each set lacks exactly the property named.

## The programs

`run_all.py` prints 37 passes and no failure (`verdict.tsv` still says 31). I read the rules of `kernel.py` and found no unsound one; polynomial comparison is switched on only after the laws it needs are derived. K05-K31 are derivations, not samples.

* K04 is the constant comparison 1·1 < 2·2: it cannot fail. I count it as testing less than claimed.
* Only F1-F6, C1-C3 and C5 are compared with a statement written out a second time, though the program's comment reads as if all were. I compared the rest by eye.
* K01 tests the sum and product on ordinary integers, not on the sets of the page.

## My own program

`checks/run_all.py`: 13 checks, 13 pass, without the first reader's code. They cover Z, sum, product and order on the sets 0, (0), ((0)), …; F1-F16 for all small fractions, and most of them on 20000 random triples up to 10^9; F17; C2 with and without C1; C3 and C4 on a box; the cuts below the roots of 2, 3 and 5; C5 on sampled relations on 4 points (16722 bounded families, no failure); C6. Apart from J09, a complete truth table, these are finite tests, not proofs.
