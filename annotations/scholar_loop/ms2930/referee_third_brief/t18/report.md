# Referee's report on R249 (page 107, r15 to r19)

**Verdict: stands.** No step on which the result rests fails. Two reasons are given too briefly (C2, C3); the derivations supply what is missing.

## The statement

The definitions are those of the page: pairs of numbers ≠ 0, (m,n) < (p,q) for q·m < p·n, equivalence for q·m = p·n, order by "a occurs among the numbers from 0 to b". The page states no law; the item asks for the laws from the definitions, for all numbers.

* Fractions: this is what is proved. Sum and product (F13 to F16) use the reader's own definitions, and he says so.
* Cuts: the page says only "mit vier Eigenschaften". The proof is for an assumed list. This is declared, but the statement is the page's only **in part**. The cut of page 124 (two classes B, C) has no clause against a greatest member, so the lecture does not confirm property (4).

## The steps

**Step 1.** Correct. That Z(b) is closed is used silently; it is an intersection of closed sets. The recursion theorem in `proofs.md` 2 is complete, and for the product its hypothesis is met, since y + b is exactly one number. Induction is not among the "nine equations"; it is named in Step 2 as a rule and is on page 104.

**F1 to F12, F17.** Correct. F3 by hand: q·s·m = s·p·n = n·r·q, cancel q.

**C1, C5, C6.** Correct as said; property (2) of the union in C5 comes from the common upper cut.

**C2.** "No y in D has x < y or x ~ y" needs (3) and C1 for D. Neither is named, but D is a cut by hypothesis and C1 is the line before. C1 is really needed: with (3) alone the assertion fails (J10).

**C3.** The bracket "(F4, F8, F10)" covers properties (3), (4), (1). It does not give (2), that not every fraction lies below u: a relation that always holds satisfies F4, F8 and F10, and everything is then below u (J16). What is needed is that u is not below itself, from F7 with F1, or at once from r13. Both stand earlier in the proof. The program derives the clause, with u itself as the fraction outside. The step is offered as a derivation by program, and that is complete; so I count an incomplete reference, not a gap. The bracket should read "(F1, F4, F7, F8, F10)".

**C4.** One direction by F4 and F6. For the other: if neither x < y nor x ~ y, then y < x by F7, so y would lie below itself. The last sentence follows with F2.

**The ink.** The photographs of the rows of page 107 are not in my folder, so I judged by the sense only.

## The programs

`run_all.py` prints 31 PASS.

* The kernel is sound as far as I can see: variable conditions of the quantifier rules and of induction are checked, only nine axioms are entered, and the normal form is switched on only after its laws are derived.
* The derivations carry general, closed statements, not samples.
* K01 and K03 are samples and are called so.
* K05: 27 laws are derived, but only 23 in `arith.py`; the other four are in `fractions_cuts.py`.
* Ten of the statements F and C are written out twice and compared; the others I compared with the code: they are what `answer.md` says.

No check tests less than `answer.md` claims.

## My own program

`checks/run_all.py`, 17 checks, all PASS, no code of the first reader used:

* the nine equations on the sets 0, (0), ((0)), … themselves;
* F1 to F17 for small members, and 20000 random triples of large fractions;
* C2 on all downward closed sets of fractions with members up to 3;
* C1 to C6 on examples of cuts, on finite grids;
* the counter-relation to the bracket of C3.

No counterexample. These are finite samples.

## What remains open

The four properties Bernays meant, and what "usw." in r18 covers. The first reader says both.
