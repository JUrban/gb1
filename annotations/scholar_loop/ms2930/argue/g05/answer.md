# Page 88, r03-r06: the underivability "without the number series"

F is (x)¬A(x,x) & (x)(y)(z)(A(x,y) & A(y,z) → A(x,z)) → (Ex)(y)¬A(x,y). Page 85, where it must stand, is held back; the wording follows from pp. 86-87.

## 1. The claim

r03-r05: "One can also show, without intuitive use of the number series as domain of individuals, that the above formula, identical in the finite, cannot be derived in the predicate calculus." The claim is F's underivability *and* that it has a proof of a certain kind. Two senses of the kind:

* (a) a proof about derivations as finite figures, with no infinite domain at all;
* (b) a proof in which "<" may occur, but only through formal properties, not as the intuitively given series.

r02 (the first proof presupposes that the number series is not contradictory) and r05-r06 ("in a way this is a proof of the possibility of the infinite") favour (a): with another infinite domain put in, that proof would be circular. The proof below serves both senses.

## 2. The page's own argument

There is none. r01 draws the conclusion of pp. 86-87, r02 names its presupposition, r03-r05 announce a second proof, r05-r06 say what it would be worth; r07 begins a new subject. No method is hinted at. In the pages I have, the lecture does not return to it: p. 100 takes the numbers as domain, p. 102 equates consistency with satisfiability, and pp. 120-124 use the negation of F to define infinity. Pages 85 and 91 are held back; p. 85 precedes the announcement.

The remark r05-r06 is right. F is equivalent to the negation of the conjunction of three formulas: R irreflexive, R transitive, (x)(Ey)R(x,y). So "F not derivable" says that these three do not contradict one another, while no finite domain satisfies them (pp. 86-87).

## 3. A complete proof (supplied)

The earlier methods of the lecture cannot do it as they stand. Deleting the arguments (pp. 81-82) is the case of one thing, and F is k-fold identical for every k. But the *pattern* of p. 84 can be kept if the fixed list 1, …, k is replaced by something that grows with the letters in use.

**Definition.** An *arrangement* places finitely many letters in a row; several may share a place. For a formula built from R alone, its value at an arrangement of its free letters is:

* R(a,b) is true if a stands before b, otherwise false;
* ¬, &, ∨, → by the truth tables;
* (x)𝔄(x) is the conjunction, (Ex)𝔄(x) the disjunction, of the values of 𝔄(c) over all ways of placing one new letter c. With m occupied places there are 2m+1 ways: on a place, between two neighbours, before the first, after the last. With m = 0 there is one.

Every value is computed in finitely many steps. (Bound letters are kept apart from free ones by renaming.)

**S7.** Let σ come from τ by leaving letters out. The placings of c in τ give, after the leaving out, exactly the placings of c in σ. One direction is clear. Conversely, if c shares a place in σ, give it that place in τ; if c stands in a gap of σ, put it in τ directly after the left neighbour, or before everything if there is none.

**S8.** So the value of 𝔄 depends only on the arrangement of its free letters. Induction over formulas; the quantifier step is S7.

**S9.** Letters at the same place can be exchanged without change of value. Induction again: they stay together when a new letter is added.

Call a formula with formula variables *arrangement-identical* if after every replacement of these variables (and of predicate symbols) by formulas in R it is true at every arrangement.

**S10, initial formulas (p. 63).** Identities of the propositional calculus: clear. For (x)A(x) → A(a): if 𝔄(c) is true for every placing of c, it is true for c at a's place, so 𝔄(a) is true (S9, S8). A(a) → (Ex)A(x) likewise.

**S11, rules.** *Detachment*: let 𝔄 and 𝔄 → 𝔅 be true at every arrangement. Given an arrangement for 𝔅, place the further letters of 𝔄 anywhere; there 𝔅 is true, so by S8 it was true before. *Schema for (x)*: let 𝔄 → 𝔅(a) be true everywhere, a not in 𝔄 (nor, after renaming, in what is put in). If 𝔄 is true at σ, it stays true for every placing of a (S8), hence so does 𝔅(a); that is (x)𝔅(x). The schema for (Ex) is dual.

**S12, substitution.** Replacing after a substitution for formula variables is itself a replacement in the original formula. Substituting b for a is S9 with a at b's place.

**S13.** So every derivable formula is arrangement-identical, as p. 84 argues for k.

**S14.** Put R for A in F. No letter stands before itself; "before" is transitive; a new letter can always be placed after the last. So both premises are true and (Ex)(y)¬R(x,y) is false. F gets the value false and is not derivable. ∎

**S15.** By the same argument everything derivable from the three formulas is true at every arrangement, so they are not contradictory. That is the content of r05-r06.

## 4. What the proof needs that the page does not name

* Induction over formulas and over a derivation. The lecture uses the latter, tacitly, on p. 84 r01-r06; it is contentual, about finite figures. For one given derivation, only finitely many replacements occur (read it backwards from F), so "every replacement" is no infinite totality.
* The new idea: let the range of a quantifier depend on the letters already placed. The lecture does not have it.
* *Not* needed: an infinite domain, a truth value for quantified statements over one (which p. 87 needs for the soundness of the calculus among the numbers), choice, compactness, completeness.

The value is not truth among the numbers: "between any two there is a third" gets the value true (K09). Gaps must be allowed; otherwise S7 fails (K08). In effect this is the decision of the dense order without ends by elimination of quantifiers.

**What could be had in 1929/30 (all from memory).** Elimination of quantifiers for dense order: Langford, 1927. The Hilbert school had consistency proofs for quantifier-free axioms (Ackermann 1924, von Neumann 1927). Herbrand's theorem (thesis 1930) gives the ledger reader's way: replace (Ey)R(x,y) by R(x,fx) and make R(fⁱa, fʲa) true for i < j; it is correct (K10) but uses a theorem the lecture lacks. Hilbert and Bernays I (1934) treats these three formulas and proves consistency finitely. I cannot say which way Bernays had in mind.

## 5. Rounds between argument and ink

1. *Argument:* everything hangs on "ohne" (r03.4) and "nicht" (r04.9). *Ink:* r03.4 is a shallow bowl arc, the same as in "ohne Beschränkung der Allgemeinheit" (p. 86 r20, p. 87 r04) and in four cuttings; r04.9 is the slanting stroke of r02.8. *Result:* both stand.
2. *Argument:* "anschaulich" or "inhaltlich" would shift the sense. *Ink:* r03.5 has a long downstroke with a closed loop below the line; the cuttings of "inhaltliche" have none. *Result:* "anschauliche" stands, with no second specimen.
3. *Argument:* is a method named that was not transcribed? *Ink:* on r03-r06 only one word lacks a token, the struck outline at the start of r04, replaced by "zeigen". After r06 comes the underlined heading. *Result:* no hint of a proof was missed.
4. *Argument:* to what does "hiermit" (r05.6) refer, and is it possibility or existence? *Ink:* "hiermit" and "Möglichkeit" agree with the cuttings. *Result:* it is the possibility, i.e. freedom from contradiction, which fits S15.

No reading changes. The missing proof is the lecturer's: a result reported to the audience, not an error.

## 6. Verdict

`stated without proof`. The claim is true and now has a proof. R208 should read "stated, proof supplied by a reader" instead of "left open by the page": the page asserts, it does not ask.

## 7. Checks

`checks/run_all.py`, 11 checks, all pass. K01 computes S14 outright. K03 is exhaustive for up to four letters; K04-K07 test S8-S11 on random formulas; K02 and K11 go to domains of three things. They support the hand proof and do not replace it.

## 8. Open

Bernays's own proof; whether he meant (a) or (b), though (a) is much likelier.
