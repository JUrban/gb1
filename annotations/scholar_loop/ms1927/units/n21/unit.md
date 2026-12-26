# Commentary on pages 108–112 (ms pp. 52, 57, 60, 73, 76)

The five leaves are not consecutive; each fills a gap elsewhere in the notebook (see outline.md). "Text" marks what the page says, "reconstruction" what I add.

## 1. Page 108: the set-theoretic systematisation is no foundation
**Text.** r03–r04 (still to ms p. 46): a relation R gives a real number only under the condition S(R); equivalent relations give the same number. r06–r11: Zermelo's axioms systematise all arithmetic uniformly, but the original question returns, because the existence of a system satisfying them is no easier to see than the satisfiability of the number axioms.

r12–r22, categoricity:
1. Two systems satisfying Peano's axioms are isomorphic with respect to Seq (r14–r16).
2. Hence they are determined essentially uniquely; likewise magnitudes and reals (r17–r18).
3. Zermelo's axioms are not: there are models without any one-one correspondence between them (r18–r21).
4. Skolem: there is a countable model (r20, r22).

**Reconstruction.** (1) The map sending the first element to the first and successors to successors is defined by recursion; induction in one system gives totality and injectivity, induction in the other surjectivity. This uses induction for arbitrary sets, as stated on page 5. (3) follows from (4) and from the remark on ms p. 53 (page 56) that admitting all possible subsets gives an uncountable model. The countable model is Skolem's result of 1922, conditional on satisfiability.
**Slip.** Only a, a' are introduced as corresponding things; the formula needs b, b' as well. In r19 a word is written twice.

## 2. Page 109: finite standpoint and analysis
**Text.** The alternative "bounded or tending to infinity" for increasing rational sequences presupposes the completed totality; so do general convergence theorems and the division into rational and irrational. Many arguments can be transposed after reshaping. Example, Euler:
1. Suppose p_1,…,p_k are all primes (r15–r16).
2. ∏ 1/(1−1/p_ν) = ∏(1+1/p_ν+1/p_ν²+…) (r18), geometric series.
3. = Σ 1/n (r21), by unique factorisation.
4. The series would converge, but it diverges (r22–r23).
5. Finite turn: fractions are reduced to integers (r25–r26); consider ∏(1+1/p_ν+…+1/p_ν^{n_ν}) (r27–r29).

**How it is used** (page 60, ms p. 58): each factor is < 2, the product < 2^k; with all n_ν = 2^{k+1}, if every number up to 2^(2^{k+1}) were composed of the p_ν, the product would be at least Σ 1/n up to that bound, which exceeds ½·2^{k+1} = 2^k: contradiction. So the infinite series is replaced by a bound: a prime other than p_1,…,p_k divides some number up to 2^(2^{k+1}).

## 3. Page 110: where the completed whole enters
**Text.** The completed totality comes into play where it serves as domain of individuals, that is, wherever all numbers or the existence of numbers are spoken of. Finite reasoning too has universal and existential judgements, but understands them differently; transfinitely each expresses a property of the domain. The answer for the finite reading follows on ms pp. 61–64 (hypothetical judgement; incomplete communication).
The struck paragraph gives a first version of that answer: from the finding that 2^16+1 = 65537 is prime one passes to "there is a prime of the form 2^n+1 above 60000". The framed lines are an insertion for ms p. 59: every transfinitely provable claim could be sharpened to a finitely provable finite one. This is a precise statement of what would justify the transfinite method by reducing it to the finite; Bernays states it as a hypothetical aim.

## 4. Page 111: from inference to formula
**Text.** Elementary and transfinite forms of inference are separated. The inference A→B, B→C / A→C is turned into the formula (A→B)&(B→C)→(A→C), correct whatever the propositions are. With arguments kept fixed as parameters the same holds of predicates and relations; ms p. 74 continues with this and with the two tasks: 1. know all universally correct formulas, 2. get from the formula back to the inference.

## 5. Page 112: detachment, axioms, positive logic
**Text, task 2.** One schema suffices: 𝔖, 𝔖→𝔗 / 𝔗.
1. A principle is A&B&…&K→S (r05–r06).
2. A&B→S ⇔ (¬A∨¬B)∨S ⇔ ¬A∨(¬B∨S) ⇔ A→(B→S) (r08–r09).
3. Hence A→(B→(…(K→S)…)) (r07), and the premises are detached one by one (r10).

**Text, axioms.** All universally correct formulas are derivable from finitely many (r11–r13, no proof). Russell's five, of which one is dispensable: idempotence, addition, commutativity and the monotony formula remain; the rule replacing A→B by ¬A∨B is needed besides (r14–r19). The dispensable one, not named, is associativity (reconstruction; Bernays 1926).

**Text, positive part.** Since → there abbreviates ¬A∨B, negation is mixed into everything; the positive formulas are to be separated, and for inference & and ∨ can be dispensed with. Four arrow axioms (weakening, contraction, exchange, syllogism); two for negation, A→(¬A→B) and (¬A→A)→A, or alternatively reductio and double negation. Marginal note: no rule of replaceability is required.

**Reconstruction.** The two negation pairs are equivalent over the arrow axioms (derivations in page112/argument.md, S9). This fits the sign for "bzw." and the connecting line in the ink, which the earlier reading had missed. The four arrow axioms are those of Hilbert's papers and give exactly the positive (intuitionistic) implicational formulas; Peirce's formula needs the negation axioms. The text itself does not claim this. The & and ∨ formulas follow on ms p. 77 (page 76).

## Used later
Schema and arrow formulas: pages 76–79. "Finite" as a condition on the proof: pages 62–73 and the consistency proof, pages 87–92.

## Open
* p108 r22.16, an adverb; no effect on the mathematics. A second occurrence would settle it.
* p109 r14.1–2, the opening of a concessive sentence.
* p112 r24.5, a cross-shaped sign between two safe words; r14.1, pronoun without written ending.
* p112 r24.6+ and p110 r05.18 are readings of abbreviated outlines, good but not beyond doubt.
