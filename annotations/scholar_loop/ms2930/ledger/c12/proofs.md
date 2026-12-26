# The proofs of pages 47–50, step by step

Conventions: a formula standing alone is a general judgement (X → Y: every X is Y; X ∨ Y: everything is X or Y); +(X) something is X; −(X) nothing is X; ¬ is his bar. Long lines over a conclusion are lines of inference (L22). Every verdict "valid" is a decision, not a search up to n: only the set of occurring types of things matters, and all sets are tried (control: L62).

## 1. The count: 256 cases, 15 valid, 19 with Aristotle (p. 47 r01–r05)

1. 4 figures, 4³ choices of a, e, i, o: 256 (r03; L01).
2. 15 are valid (r04; L02, L62). The proof is what follows up to p. 50 r17 (L54).
3. 19 with the Aristotelian interpretation (r05; L03): with non-empty terms 24 are valid; the 5 that only weaken a valid general conclusion are not counted.

Verdict: *complete as read*; that the weakened moods are not counted is tacit.

## 2. Reduction of the pairs of premisses to six (p. 47 r06 – p. 48 r04)

Statement: let the first premiss be one of ±A ∨ ±M, +(±A & ±M), the second the same with B. Up to negation of A and of B, exactly six pairs have a consequence ±A ∨ ±B or +(±A & ±B).

1. Eight forms for each premiss (r11–r13; L05, L07); the disjunctions can be written with the arrow (r08; L06).
2. A on a par with ¬A, B with ¬B: 16 pairs remain (r15–r18; L08).
3. A∨M, B∨M hold when everything is M (r19–r20; L09).
4. The same is said of A∨M, +(B&M) and +(A&M), +(B&M) (r20; L10). **Fails literally**: A and B must also be non-empty.
5. So none of the three pairs gives a relation between A and B (L11); the same with ¬M for M (r20; L12).
6. +(A&M), +(B&¬M) give that A and B exist and that there are two things, but nothing of the wanted form (r22–r23; L14).
7. Six remain (p. 48 r01–r04; L15): with exchanges of A and B, 8 pairs fall in step 5 and 2 in step 6; 16 − 8 − 2 = 6.

Verdict: *complete with the changes of L07 and L12*; *small gap at step 4* (non-emptiness of A and B is not said; the consequence is right). The exchange of A with B among the pairs that fall away is used and not said.
The account in `lecture/lecture.md` ("three pairs yield nothing") names only the three written out; ten pairs fall away.

## 3. The two principal inferences (p. 48 r05–r18)

1. The second and third pair differ by M/¬M (r05; L16); two combinations remain: M→B, ¬A→M and M→A, +(B&M) (r06–r09; L17).
2. P for B, S for ¬A: **M→P, S→M ⊢ S→P** (r10–r13; L20, L21).
3. P for A, S for B: **M→P, +(S&M) ⊢ +(S&P)** (r11–r16; L23, L24).
4. Formal proof of 3: M→P gives S&M → S&P (r14–r15; L25); with +(S&M) (r16) the conclusion under the line is written S&P (r18; L26). **Fails as written**; with +(S&P) it is the rule "X→Y, +(X) ⊢ +(Y)", and the step holds.

Verdict: 1–3 *complete as read*; 4 *fails by a slip of the pen on the paper* (the plus is missing; r16 has it).

## 4. The operations (p. 48 r17 – p. 49 r03)

Question (L27, doubt "für" for "nicht"): which further figures come from the two? Allowed: ¬M for M, ¬P for P, ¬S for S (L28), exchange of P and S, exchange of the members of a premiss (r21–r23; L29). Admissible are only results in which all three sentences are a, e, i or o; ¬M→P is not (p. 49 r03; L30).
Verdict: *complete with the changes of L27, L28*. Computed: the replacement of S is never needed for the 15; those of P and of M are.

## 5. Figure I (p. 49 r04–r08)

aaa, eae from the first inference (L31), aii, eio from the second (L32); only P can be negated. Verdict: *complete as read*.

## 6. Figure II (p. 49 r09–r21)

1. P→M gives ¬M→¬P (r10–r11; L33).
2. ¬M→¬P, S→¬M ⊢ S→¬P (L34); ¬M→¬P, +(S&¬M) ⊢ +(S&¬P) (r11–r13; L35).
3. So P→M, S→¬M ⊢ S→¬P: aee (r14–r16; L36); P→M, +(S&¬M) ⊢ +(S&¬P): aoo (r14–r18; L37).
4. Only M can be exchanged with ¬M: eae, eio (r17, r19; L38).
5. The exchange of S and P is not permitted, as no admissible sentence would result, (¬P→S) (r20–r21; L39, L40). **Fails literally** for the first mood: exchanging the letters gives P→¬S, that is S→¬P, and the figure eae, already found under 4. It holds for aoo; it holds for both if S changes places with ¬P, and that gives just the formula of his bracket.

Verdict: 1–4 *complete with the change of L38*; 5 *the reason given fails, its result stands* (nothing new arises).

## 7. Figure III (p. 49 r22 – p. 50 r04)

1. M→P, ¬M→¬S ⊢ S→P is valid (L41) but not admissible, nor is it with M and ¬M exchanged (r24; L42).
2. M→P, +(M&S) ⊢ +(S&P): aii (L43); with ¬P: eio (L44).
3. S and P exchanged: +(M&P), M→S ⊢ +(S&P): iai (L45); +(M&¬P), M→S ⊢ +(S&¬P): oao (L46; here S changes places with ¬P).
4. Four possibilities (p. 50 r00–r04; L47).

Verdict: *complete as read*.

## 8. Figure IV (p. 50 r05–r17)

1. ¬P→¬M, ¬M→¬S ⊢ S→P (L48); with P, M negated: P→M, M→¬S ⊢ S→¬P, aee (L49). Nothing more can be exchanged (r08; L50; exchanging S and P leads to eae of figure II).
2. P→¬M, +(M&S) ⊢ +(S&¬P): eio (L51). With S and P exchanged, starting from the schema without negation: +(P&M), M→S ⊢ +(S&P): iai (L52).
3. No letter can be negated, as each stands in front once (r15; L53).
4. Two more possibilities (r16–r17; L54): 4+4+4+3 = 15, exactly the valid moods.

Verdict: *complete as read*.

## 9. Aristotle's further figures (p. 50 r19–r24)

A→B ⊢ +(A&B), valid only if there is an A (L55). P→M, M→S ⊢ P→S (L56, first premiss missing in the transcription); hence +(P&S), +(S&P) (L57); so P→M, M→S ⊢ +(S&P), aai of figure IV (L58).
Verdict: *complete with the change of L56*, under the presupposition that P is not empty. He carries out one example; the other three of the 19 are computed in L03.

## 10. The method of Brentano (p. 50 r25–r28)

A→B is −(A&¬B) (L59). −(M&¬P) gives −(M&S&¬P), −(S&¬M) gives −(¬M&S&¬P) (L60), together −(S&¬P) (L61).
Verdict: *complete as read*.
