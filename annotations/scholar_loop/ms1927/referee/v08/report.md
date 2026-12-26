# Referee's report: page 098, r19, induction with recursions free of ε

**Verdict: stands.** Certainty 96.

## The statement

Page 098 has the three ε-axioms (r03–r05), then claims in r19 that the induction schema can be dispensed with if a ≠ 0 → a = (δa)′ is added; r20 sets out from A0 and Aa → Aa′ (compared with the photograph). The item asks for this in the calculus with the recursion schema of page 082 and with clauses free of ε. That is what is proved.

* *Hypotheses.* Fewer than allowed: axiom (III) is not used, and the step Aa → Aa′ is used at one term only.
* *Other axioms.* a = a, the equality axiom, a′ ≠ 0 and δ(a′) = a are his (pages 081–083).
* *The recursions.* All five have the form y(0) = a, y(n′) = b(y(n), n), with parameters where needed. Each uses only earlier functions.
* *The order.* `answer.md` reads a ≤ b as δ(a,b) = 0 and does not argue for it. The reading is right for page 098: r27 is drawn from δ(a,δa) ≠ 0 alone, the struck form of r04 (b < ε → not Ab) with page 116 (a < b for δ(b,a) ≠ 0) gives exactly it. If ≤ is instead "< or =", (II) is a different axiom until the equivalence is proved. The result survives: let t test δ(n′,n″) = 0 as well, and use the shorter lemma below. All steps were proved again in that form (J05).
* *ε with parameters and nested ε.* (I) and (II) are applied to formulas with a free variable and, in Lemma 2, with an inner ε. This is ordinary substitution for A, and `answer.md` says so.

## The steps

* **T1, T3, T6**: stated with only a hint of proof; they follow by cases 0 / successor.
* **Lemma 1, 1–7**: correct. Step 6 needs δ(u,c) ≠ 0 for δ(u,c) = (δδ(u,c))′; it is proved just before.
* **f**: t(f(n)) ≠ 0 really needs no induction, since f(k′) is either 0 or a value just tested.
* **Lemma 2**: correct. It does not matter which c belongs to the least y: c is the inner ε-term for m itself, and only m = f(c), t(c) = 0 are used.
* **r27 and the end**: correct; e₀ ≠ 0 comes from A0.
* **Remarks on the model with w**: correct.

*A shorter Lemma 1 (not needed).* Take for P(b): t(b) ≠ 0 and δ(a′,b′) ≠ δ(a,b). It fails at 0 and passes from c′ to c, so no b has it. Hence δ(x″,x′) = δ(x′,x) ≠ 0 for good x (J04).

## The programs

`proof/checks/run_all.py`: 10 of 10 PASS, 18 seconds. The central check (K01) is a real replay of a derivation; K02 and K03 compare its lines with the statements claimed.

One check tests less than it says. K01 accepts a "substitution" without testing that the term put in has no loose bound variable. I give six lines which that kernel accepts and whose last line is false of the least number (J03). **The hole is not used**: no substitution of the 167 lines has such a term (J02).

K06 is a random sample; it says so.

## My own checks (9 of 9 PASS, 10 seconds)

* J01, J02: replay of the 167 lines with my own matching, substitution, ε-instances and propositional test.
* J04, J05: the steps of the proof derived anew from the recursion equations by my own prover (case splits with congruence closure), for both readings of ≤. J06: controls that must fail.
* J07: search for a countermodel. The structures are the numbers with cycles added (lengths 1–4, or two of length 1), with every solution of the recursions, the values δ(n,w) being free for the first few n and constant after. None gives least elements to the sets of the proof and to the complement of the numbers. J08: without f, such models exist. Two-way infinite chains were not searched.

## For the table

"If functionals with ε are admitted" can be dropped from X33. The page's own r25 keeps its gap.
