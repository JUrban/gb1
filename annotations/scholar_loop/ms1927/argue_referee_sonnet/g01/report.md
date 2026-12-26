# Referee report, item g01

**Verdict: stands, with a gap** (certainty 78).

## The statement

- Page 116 r02-r05: removing epsilons "at once" gives the consistency of the unrestricted epsilon. The reader proves: if number theory T with quantifiers, induction and recursion is consistent, so is T with that epsilon. This is weaker than the page's sentence, and the reader says so. Page 116 carries the printed number 101 and sits between scan pages 96 and 97, so it does lean on the preceding consistency argument.
- Page 14: the page speaks of positing 1)-7) and reducing them to the axioms of magnitudes. The reader proves that normal sets satisfy 1)-6). The correspondence with magnitudes (pages 12-13) is cited, not argued.
- Page 52: asserted without argument, as the reader says.

## Steps

- **S3** is correct. I went through the cuts for 2), 3), 5), 6), 7). For 4) the proof of M.E = M is omitted but trivial.
- **S10** does not follow as stated. It says each contradiction of pages 39-41 becomes a theorem of non-existence, but Burali-Forti (page 40) is left out. It can be closed: the set of all ordinals inside a set would be an ordinal and a member of itself (J06 tests small cases only).
- **S16** needs the recursion equations to be free of epsilon. This is not said.
- **S17** is incomplete. (Ea)(Aa & Ba) handles only a parameter-free epsilon. In the reduction, kappa terms have bound parameters (J03). Page 96 puts the existential under the quantifier, but the reader did not check pages 93-96. S17 also places the formula on page 116, while it is on pages 94-95.
  - Closing argument: each kappa is defined by a formula K with provable existence and uniqueness. Replace every atom P(kappa(t)) by (Ea)(K(a,t) & P(a)), innermost kappa first. This commutes with connectives and quantifiers, so logical rules and induction carry over. The equality axiom and the defining formula become provable. With S16's condition, this gives the relative consistency without pages 93-96.
- **S20**: the failure of pages 91-92 is real. In the four-line example the end piece has only the term 0, and line 1 becomes false (J01). The repair by a longer list fails in general (J02). The tables already record this (X36, S31).
- **S9** and **S21** are the page's assertions, not proofs.
- The principles named (consistency of T, equal pairs as one, induction) are needed. For the restricted-epsilon removal no further choice principle is used.
- Omission: scan pages 99-100 start a second consistency argument for the unrestricted epsilon (one epsilon only). The account does not mention it. It does not close the gap.

## Programs

All K01-K13 pass. Five test less than their label says:

- K03 never tests "all sets united", and only searches models of up to 3 things.
- K07 cannot fail on "equal for equal extent".
- K10 hard-codes the term list and does not check the derivation.
- K11 is a tautology that cannot fail.
- The first half of K13 cannot fail.

Also, K08 covers only parameter-free epsilons.

## Own checks

`checks/run_all.py`, J01-J06, all pass. They are finite instances: the page 92 example, all short lists, unfolding with a bound parameter, the least-number axioms, the digit model, and ordinals.

## Table of results

The reader's word "gap" is right. The proposed statuses are acceptable:

- R225 "fails as written", consistent with R214.
- R040 "stated, proof supplied by a reader". This leans on the correspondence in R029, which I did not recheck.
- R106 "stated, tested only".

Not reached: a line-by-line check of pages 93-96, and photographs of pages outside 14, 52 and 116.
