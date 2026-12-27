# Item (c)6: result line R062 (unit n03, page 27)

**The item.** Carry out the proof of R062, "a dyadic fraction is a function of the place with values 0 and 1", show that it fails, or say that there is nothing to prove.

## Outcome

**There is nothing to prove in the line itself: it is a convention about what a dyadic fraction is.** Page 27 r07.1–r09.5 only calls on it. The convention stands earlier, with the digit rule of page 16 and the comparison of representations on page 17 ("eine funktion mit werten 0, 1", with the exclusion of period 0). Two assertions around it can be proved, and are proved below (by hand, finite cases computed). Nothing fails as a statement about functions.

The scope is as on pages 18 and 25: "values 0 and 1" concerns the places 1, 2, 3, …; the place 0 is 0 only for numbers up to 1 (page 18 allows any whole number there).

No reading is at stake. I looked at the row sheets for r04–r11; the running text there carries the argument.

## Proofs

**A. A subset of the number series may be replaced by such a function (r06, ledger L15).** Let N = {1, 2, 3, …}. For a subset T let f_T(n) = 1 if n is in T, else 0. For f from N to {0,1} let T_f = {n : f(n) = 1}. Then T_{f_T} = T and f_{T_f} = f, straight from the definitions. So the two maps are inverse to each other, for all subsets, finite ones included (K01: n ≤ 10).

**B. As numbers (ledger L16, page 16).** The reals in (0,1] correspond one to one to the f with infinitely many values 1.

1. Given x, put M_1 = x; a_n = 0 if 2M_n ≤ 1, else 1; M_{n+1} = 2M_n − a_n.
2. By induction M_n lies in (0,1] and x = a_1/2 + … + a_n/2^n + M_{n+1}/2^n. Hence x is the sum of the series a_k/2^k.
3. If a_k = 0 for all k > n, then M_{n+1+j} = 2^j M_{n+1} ≤ 1 for all j. This contradicts M_{n+1} > 0 (Archimedes). So there are infinitely many 1s.
4. Conversely let f have infinitely many 1s and r_n = sum over k > n of f(k)/2^(k−n). Then r_n lies in (0,1] (completeness gives the sum), and 2r_{n−1} = f(n) + r_n. So 2r_{n−1} > 1 exactly when f(n) = 1. With x = r_0, induction gives M_n = r_{n−1} and a_n = f(n).

Steps 2–4 are my argument. K02 checks 1–3 exactly on 2080 fractions; K03 checks 4 on 806 periodic rows.

**C. The restriction is needed.** 1000… and 0111… are different functions with the value 1/2 (K04). So the replacement in A is one of subsets by *functions*; it is by *numbers* only for infinite subsets (R060).

## A remark on the neighbouring ledger lines (not on R062)

r07–r10 go on: each such fraction has a law, and each law is a finite object. The page puts this forward as an attempted motivation (r04: "nun kann man versuchen") and turns to a difficulty at r11. These are ledger lines L14 and L17.

Suppose "law" meant a finite string over a countable stock of signs, and the fractions were all 0/1 functions. Then the claim would be false: list the functions that have laws as f_1, f_2, …; the function d(n) = 1 − f_n(n) differs from each of them (K05 on finite squares). The page does not fix "law" in this way, so this is no refutation of anything in the table and no fault on the paper.

## Status in the table

lines.tsv: R062 "nothing to prove". The listed statuses have none for a convention, so I propose no change. "Stated, tested only" can stand if read as referring to ledger lines L15 and L16; A and B would now supply their proofs.

## What remains open

Nothing for R062. The postulate (r02–r03) is a postulate; what counts as a law is left to pages 28 and following.
