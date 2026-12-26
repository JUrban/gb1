# Referee report on R249 (page 107, fractions and cuts)

**Verdict: stands.** No step fails, and no gap needs closing.

## The statement

The photograph of page 107 has (m,n) < (p,q) for q·m < p·n, and q·m = p·n for equivalence, on pairs of numbers ≠ 0. The answer uses exactly these definitions, and those of ≤, <, sum and product. The page states no law. It says only that a cut is a set of fractions "mit vier Eigenschaften" and does not list them. So:

* Fractions: the laws are proved from the page's definitions.
* Cuts: the laws are proved for an assumed list of four properties.
* Sum and product of fractions: the definitions are the reader's.

The answer says all this itself. Hence "in part" in `referee.tsv`: this limits the scope and is no fault of the proof.

## The steps

All 30 lines of `steps.tsv` came out true and following. The places I doubted:

* **Step 1, 2.** The theorem on page 106 gives a function only on the numbers up to n. The equation a+Sn = S(a+n) compares two such functions, so uniqueness is needed. The cited `proofs.md`, 2 (steps 5 and 6) supplies it.
* **Step 2.** The program uses induction as a rule. The answer names the rule but not its source, which is page 104 (r19-r23). The premise is available there, so this is an omitted reference and not a gap.
* **F13-F16.** "Respect ~ and <" is derived for a change in the first argument only. The second follows because sum and product are commutative as pairs, from laws derived in `arith.py`.
* **F17.** For (0,n), n·p < 0 is impossible for every (p,q), other pairs with a 0 included; so F10 fails. The case (m,0) is likewise sound with F9.
* **C2.** I took only the cited premises: (3) for C and D, C1 for D, F7. They suffice. C1 for D is needed: without it there are incomparable sets (J15).
* **C3 (2).** F1 and F7 exclude x < x. In (4) both halves of F8 are used, and the mediant is shown to be a fraction.
* **C4.** The answer gives no argument by hand, only the program. One is short. If x < y or x ~ y, use F4 or F6. If neither holds, then y < x by F7, so y is in the cut below x but not in the cut below y.
* **C5.** The argument by hand covers any family. Non-emptiness is used in (1) and the common bound D in (2), each where it is needed.
* **C6.** The four example sets are right; "between 1 and 2" must exclude 1 and 2, as the program does.

## The programs

`proof/checks/run_all.py` prints 36 lines, all PASS. I read the kernel's rules (variable conditions, induction, truth tables, normal forms, cancelling) and found no unsound rule. The ring and cancelling normal forms are switched on only after their laws have been derived. The statements entered for F1-F17 and C1-C6 say what their labels say. No check tests less than claimed. Three small remarks:

* The answer says `arith.py` derives 27 laws. It derives 23; the other four are in `fractions_cuts.py`. The total is right.
* The 51 statements of K03 include the nine starting equations, so 42 of them are derived ones. For statements with more than five quantifiers the range is only 0 to 2.
* The recursion part of K01 uses the machine's integers, not sets. J01 supplies the version on sets.

K27 covers only families numbered by numbers, as the answer states. The general case rests on the argument by hand, which is complete.

## My own checks

`checks/run_all.py` uses none of the first reader's code. It prints 17 checks, all PASS:

* J01, J02: sum and product built as sets of pairs over 0, (0), ((0)), …; the equations for Z.
* J03-J10: F1 to F17 by complete search over small members, against the rational order; F13-F16 in both arguments; each link of the chain in F3.
* J11-J14: C2 to C6 in a model of nine cells of the line, with all 512 sets searched.
* J15, J16: C2 and C1 from exactly their cited premises, on all sets of six fractions.
* J17: on those same sets, the form "each member lies below each fraction that is not a member" amounts to (3) together with C1. So that other common wording of the middle property makes no difference there.

I found no counterexample.

## What remains open

Which four properties Bernays meant, and what "usw." in r18 covers. The page decides neither.
