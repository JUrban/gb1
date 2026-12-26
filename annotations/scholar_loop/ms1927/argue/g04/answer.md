# Two claims: no general replacement of an inadmissible definition (R064); sharpening of transfinite proofs (R136)

**Verdict: stated without proof**. R064 is asserted without a reason; R136 is not asserted at all, but named as what *would have to be* shown. A proof of a strong form of R064 is supplied below.

## 1. The claims

**A (page 33 r01–r03, inserted at page 28 r17).** Where the existence of the upper bound is to be proved *in general*, "we have no general procedure at our disposal" for replacing the inadmissible definition by an admissible one. Two senses:

- **A1** (the wording): none is available. This is a remark on the state of the matter.
- **A2** (the title of R064): there is none. This is a theorem about definitions, once "admissible" is fixed.

**B (page 61 r12–r15, with page 110 r15–r18).** Every transfinitely provable assertion can be sharpened to a finite statement that is also finitely provable. It stands under "unless one shows", and is followed by "as long as one cannot do this". So it is a demand. What *is* asserted is the consequence **B′**: with it the transfinite method would be justified.

## 2. The page's own argument

*A.* The digit rule for the bound contains "there is a law of a certain kind" (page 27 r21–r23, 28 r01). If the totality of dyadic fractions is thought of through the laws, such a condition may not be part of a law (28 r02–r07). Objection: the same fraction may have another, admissible law (page 32 r22–r26). Reply: A. No reason is given for A. For the lecture A1 is enough: it only blocks an attempt to make the postulate evident.

*B.* Euler's proof is the example (page 60): "there are infinitely many primes" becomes "below 2^(2^(k+1)) some number is divisible by a prime beyond the first k". No argument for the general case. B′ is stated with "for".

## 3. What a proof needs

### A2, supplied

Let D be the admissible laws. Assume: (i) D can be enumerated, d₀, d₁, … (a law is a finite figure, 27 r09–r10); (ii) every periodic fraction has a law in D; (iii) if b has a law in D, so has n ↦ b(2n); (iv) the condition B that gives the set M may be any definite mathematical condition (27 r20), so it may mention the enumeration.

Put g(n) = 1 − dₙ(n). Let aₖ have 1 at every odd place, g(n) at place 2n for n ≤ k, and 0 at the later even places. Each aₖ is periodic from some place on, so it has an admissible law, and it has infinitely many 1s. Let M be the set of all aₖ. The digit rule gives a bound b with 1 at odd places and g(n) at place 2n:

- if g(n) = 1, then aₙ agrees with b before place 2n and has 1 there;
- if g(n) = 0, no member has 1 there.

If b had a law in D, then by (iii) g would be some dₘ, and g(m) = 1 − g(m). So **b has no admissible law**. A procedure for all cases is impossible, because in this case there is nothing to replace by.

*What it uses.* Cantor's diagonal; the lecture has Cantor's theorem only on page 39, but it was common knowledge. Enumerability of finite figures is hinted at on page 51 ("Abzählbarkeit"). Excluded middle for "dₙ has 1 at n".

*Can (iv) be weakened?* If D is the arithmetically definable fractions, B need not mention D. Let M be the truth sets of the sentences of complexity ≤ k. "a is such a set for some k" is an arithmetical condition on a, each member is arithmetical, and the bound is the set of all true sentences, which is not (Tarski, Gödel; from memory, not available in 1927). For computable laws see Specker 1949.

*Where replacement does work.* If M is given as a sequence a₀, a₁, … by *one* law in both arguments, "there is a law" becomes "there is a number m", and the rule is admissible as soon as quantifiers over numbers are. (Weyl 1918, from memory.)

### B′, supplied

Read "A* sharpens A" as: A* is finite, and from A* the finite content of A follows finitely; for a finite A, A itself follows. Suppose B, and suppose 0 ≠ 0 were transfinitely provable. Its sharpening would be finitely provable, hence 0 ≠ 0 too, against the reliability of finite reasoning. So B′ holds. Two things are tacit: this meaning of "sharpen", and that B is itself shown finitely.

Conversely, a finite consistency proof (the task of pages 71–73) gives B for statements 𝔄(n) without quantifiers. If 𝔄(𝔷) were false, ¬𝔄(𝔷) would be provable by computation, against consistency. For existential statements consistency alone gives no bound.

### B itself

*Literally, by naming the thing, it fails already in pure logic.* (Ex)(y)(P(x) → P(y)) is transfinitely provable. By page 64 the finite sense of "there is" requires a known instance or, by page 66, a procedure. A procedure that asks for finitely many values of P and then names x can be refuted: let P hold at all places asked and at x, and fail elsewhere. What can be proved is the disjunction (P(c) → P(y)) ∨ (P(y) → P(z)). So "sharpening" must allow more than an instance.

*Page 109's own example can be recast in that wider form.* Let r be increasing with 0 ≤ r < a. For every k and every g with g(n) ≥ n, one of the first a·k iterates n of g from 0 has r(g(n)) − r(n) < 1/k; otherwise r would rise by a. This is proved finitely; it names no place of convergence.

*Later (all from memory).* Yes for pure logic, in the form of Herbrand's disjunctions (1930). No in general (Gödel 1931): let the finite means be contained in a formal system F to which Gödel's theorem applies, let F prove the implication from A* to A, and let the transfinite system prove the consistency of F. That consistency is a finite universal statement; a sharpening provable in F would make F prove its own consistency. Example: F = primitive recursive arithmetic, against number theory with quantifiers. With means extended up to ε₀ the demand is met for number theory, in a recast form (Gentzen, Ackermann, Kreisel).

## 4. Rounds between argument and ink

1. *Asked:* 28 r02–r07 has no main verb; is there a prohibition? *Ink:* r04.3 is a small e-shaped sign standing clearly above the line; r04.10, "dass", stands on it. The gallery's "darf" is the raised sign. *Result:* "darf"; the premise is a prohibition, not a consequence.
2. *Asked:* is B asserted or demanded? *Ink:* 61 r13 has dash, "es sei denn" and comma; r14 has a colon with a bar below it, a blotted-out word, and the ringed "S. 60". *Result:* demanded. "kann" and "umgeformt" are clear (gallery).
3. *Asked:* does page 110 say "sharpen" or only "transform"? *Ink:* r18, underlined from "zu" on: ver-hook, long loop below the line, angular ending. No arch of "umform-"; the body resembles the gallery's "schärfere". *Result:* kept. So the insertion turns "transform the proof" into "strengthen the statement".
4. *Asked:* which question is the evasion? *Ink:* 61 r12.12, raised: short cross-stroke, small loop, down and up, like the gallery's "andere". *Result:* "andere".
5. *Asked:* does page 33 say "have none" or "there is none"? *Ink:* the photographs of the inserted rows on pages 32 and 33 are **not in my folder**. A1 therefore rests on the machine reading alone.

## 5. Whose hole is it?

The lecturer's, and deliberate. For A he needs only A1. For B he says that it has not been achieved.

## 6. Tables, checks, open points

R064 → *stated, proof supplied by a reader*, for A2 under (i)–(iv); the page itself says only A1. R136 stays *left open by the page*.

Checks, finite cases only: K01–K03 the diagonal set and the digit rule; K04, K05 the logical example; K06, K07 the recast convergence and the exactness of a·k; K08 Euler for k ≤ 3 (harmonic sum for k ≤ 2).

Open: the ink of pages 32 and 33; what exactly the lecturer counted as admissible (he gives no list, and (iii) and (iv) are my assumptions).
