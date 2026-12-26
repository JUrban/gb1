# Referee's report, item g06 (pages 38 and 40)

**Verdict: stands** (93).

## The statement

*Page 38 (R097).* The page says that the attempt fails to get an independent inabundant axiom system *by striking out* (r11-r16). The reader proves more: *no* inabundant axiom system is independent. The item asks for this, and answer.md says openly that the page does not. verdict.tsv is looser ("R097: stated, proof supplied"); by the reader's own section 1 it should be "suggested, not stated".

*Page 40 (R100).* A question without an answer. The reader sets it out in both senses and answers both. So the statement is the page's only in part. "Posed as a question" is the right word.

*Readings.* I looked at the photographs. P. 38 r14 has k+1. P. 40 r12 begins with the stem of "abundanter" (p. 38 r16) and lacks the detached *in* and dot of p. 38 r11. "Verzicht" fits.

## The steps

I found no wrong step. The doubtful places:

* **S6, S7.** The refuting sets violate only the named sentences *among inabundant ones*; abundant sentences are violated too (J03, J04). So S5 is needed. The proof has it directly before, but steps.tsv does not name it.
* **S7.** "Were m0 the largest" passes over the case that A has no a_0->a_m. Then {0} respects A and violates a_0->a_1.
* **S12.** Needs the one-premise lemma for the dyadic system. "Behaves likewise" covers it: the union argument uses only that the generators have one premise.
* **S13.** Left "not checked" by the reader, though section 4 counts this example as settled. No proof uses it. Completeness: from a_l->a_r and a_l a_r->a_m comes a_l->a_m, level by level. Independence: {m} violates only a_m->a_r. {l} with all points >= r violates only a_l a_r->a_m: the right neighbour of l at the level where l enters, and at every level before m enters, is >= r; every midpoint of a neighbouring pair in the set, other than (l, r), is again in the set. {0} serves for a_0->a_1.
* **S15.** P. 37 r17 states the existence of an independent inabundant system but *not* the condition "finitely many elements". The reader's "stated there" says too much.
* **S17-S20.** The core. I tried three ways of breaking it. (a) Axioms with several x's, or with z in front and an x behind: {x_n, ...} contains no z, so those with z are never used in S18. (b) Circularity: the x-axioms do not conclude y, and Q has least index > p, so Q->y is not P->y. (c) A crossing axiom with mixed indices: its least index counts, and S19 gives one with *all* indices >= N. One Q is chosen for one P, so no choice principle is used.
* **S21.** "Yields A" means together with the x-sentences.

Section 2-3 says the literal question was "answered two pages earlier". On the page that holds only for striking out; the full answer is the reader's S8.

"Abundant" is taken relative to the closed system. The reader says so and gives the reason (a_0 a_1->a_2 is called abundant though a_0->a_2 is not among the axioms). Relative to the axiom system alone, the claim of p. 38 would be false.

The principles named are those needed. Gentzen (1932) is cited from memory; no step rests on it.

## The reader's programs

All eleven pass; they test finite parts, as stated. One line says more than it tests: K11 ends "without a last one none can stay"; the program only samples 400 strikings of a system that has a last one. Answer.md itself says so.

## My programs

Fourteen checks, own code, all PASS: the inabundant sentences of the p. 38 system on 7 elements; the refuting sets of S6, with controls for S6 and S7; S8; equivalence and independence of the p. 38 system; S11-S12; completeness and independence of the p. 40 system down to 32nds with the sets given above; the description of T; S18-S20 on 300 random generating sets of T cut at four x's, abundant sentences included; and a control showing that in the cut system the last crossing sentence cannot be spared, so the infinite tail is what makes the counterexample.
