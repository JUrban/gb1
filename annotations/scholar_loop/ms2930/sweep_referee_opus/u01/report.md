# Referee's report: R251, R252, R253

**Verdict: stands, with a gap.** The gap is one side remark (uniqueness of 0) that omits a premise. It is closed below in two lines. The theorem itself, the existence of (a) = 0+(a), is proved without a gap, and the classification of the other rows is right.

## The statement

Page 109 r03 says: "(Folgerung aus 2): Existenz von (a) = 0+(a).)". The answer proves: for every A-thing a there is an A-thing whose only element is a. That is the page's claim. The page gives no formula for 2) "Hinzunahme eines Dinges a+(b)". The answer says that x ε a+(b) ↔ x ε a or x = b is its own reading. The first version supports it: page 103 has "Hinzunahme eines Elements zu einer Menge" beside (a), and page 104 r11 describes the set with one element by (u)(u ε z ~ u = y).

I read the rows of groups I to III against the photographs of pages 108 to 110. Apart from 109 r03 every unstruck row is an axiom, a convention or an explanation of a sign. No second "Folgerung" is overlooked.

## The steps

**Existence.** Each step follows from what it cites. The doubtful one is "x ε 0 is false": 1) excludes only A-things as elements of 0, so the typing in 108 r22 is needed. The answer cites it. Without it the step fails (J03).

**Uniqueness of (a).** This follows from 108 r23 alone (J04).

**The gap: "The same axiom gives the uniqueness of 0."** The claim is true, but it does not follow from 108 r23 and 1) alone. Take A-things p, q and a thing u that is no A-thing; let u be the only element of q, and p be without elements. Then neither p nor q has an A-thing as element, so both satisfy 1). They have different elements, so r23 holds, and p ≠ q (J05 finds such a case). Only the typing is violated.

To close it: let o, o' satisfy 1). If x ε o, then A(x) by the typing, against 1). So o has no elements at all, and likewise o'. They have the same elements, hence o = o' by r23. The typing is among the premises listed under "Used", so nothing new is needed. The existence proof takes any 0 that satisfies 1) and does not use its uniqueness.

**1) is needed.** The model p = {p}, q = {p,q} does what is said of it; I recomputed it (J07).

**The remark on 108 r22.** It follows: a ε (a) by the first law of r21, then b ε (a), b = a, and a = b by the second law with b = b. That it uses 1) is no accident. Take four things a, b, c, d with the elements {a,b}, {a,b,c}, {a,b,d}, {a,b,c,d}. The typing, r21, r23 and 2) hold, 1) fails, and a, b lie in the same sets though a ≠ b (J09).

**R252, R253.** "Nothing to prove" is right. Page 110 r03 to r19 only demand existence; the brackets in r09 and r10 explain words.

## The first reader's programs

All five checks pass. K01, K02 and K03 are real derivations. I read the checker: its propositional steps are complete truth tables, and its quantifier rules carry the conditions on new names. K03 takes the corollary as a premise, which is legitimate, since K01 derives it from the other axioms. K04 rejects three corrupted derivations. K05 evaluates the formulas in the model. None tests less than claimed.

## My own programs

`checks/run_all.py` has ten checks, all passing, with no code of the first reader. J01 tests the corollary in all structures up to three things. It assumes only the instance 0+(a) of 2), because the typing, 1) and the full 2) have no common model of that size (J10), and a test with the full 2) would be empty. There were 142 cases and no counterexample. J02 tests 2) and 0+(a) on coded finite sets.

These finite searches do not prove the corollary; the derivation does.
