# Commentary on pages 17-19: the theorem of the upper limit; all reals; complex numbers

These pages close § 1 of the lecture, the axiomatic foundation of arithmetic and analysis. They finish the comparison of three representations of the reals, prove the theorem of the least upper bound in three ways, and extend the system from positive reals to all reals and to complex numbers.
"Text" marks what Bernays says, "R" what I reconstruct.

## 1. Third representation (p. 17 r01-r04)
Text: a dual (decimal) fraction is a function with values 0, 1 (0, ..., 9), with the period 0 excluded. Formally this is the simplest representation, but sum and product are harder to define, and the base 2 or 10 is arbitrary.

## 2. The theorem (p. 17 r07-r19)
Text, set form: to every bounded set M of positive reals belongs a real G, the least of all reals not exceeded by any member of M. M is bounded if some real S is greater than all its members.
Text, predicate form: if P holds of certain reals, but only of reals not greater than some S, then among the numbers which like S have the property that P holds of no greater number there is a least one, G ("least bound").
The unread letter in the three places is S, presumably for Schranke; the letter is in the ink, its explanation is mine. That M is not empty is only hinted at ("certain reals"). The predicate form prepares § 2 and pp. 50-51, where sets of reals become predicates P(R).

## 3. First proof, from axiom 7) (p. 17 r20-p. 18 r03)
1. Text: N = {(m,n) : some A in M has A > (m/n)} is a normal set (p. 17 r20-r21).
2. R: N has the four properties of p. 12. Non-empty: some fraction lies below a member of M. Not all pairs: S < (k) for some k (axiom 6). No greatest pair: between (m/n) and A lies another fraction. Closed downwards: transitivity.
3. Text: by axiom 7) there is G with (m/n) < G iff (m,n) is in N (p. 18 r00-r02).
4. Text: one easily sees that G is the upper limit (r02-r03).
5. R: if A in M were > G, a fraction with G <= (m/n) < A would be in N and so < G, contradiction. If G' < G, a fraction with G' <= (m/n) < G is in N, so some A in M is > (m/n) >= G'.

## 4. Second proof, reals as normal sets (p. 18 r04-r10)
Text: with the real defined as a normal set, N itself is G. The members of M are normal sets, and G is their union: (m,n) is in G iff it is in one of them.
R: order is proper inclusion (p. 13), and the union is the least set including all members. This is the fact used on pp. 27 and 50, there as V(x,y): (ER)(P(R) & S(R) & R(x,y)).
The word in r04 is "Normalfolge", although the term defined and used elsewhere is "Normalmenge". The ink is plain; I take it as a slip or loose usage.

## 5. Third proof, dual fractions (p. 18 r11-r23)
1. Text: write each member of M as A = a0, a1 a2 a3 ..., with a0 a whole number (possibly 0) and a_n = 0 or 1.
2. Text: b0 is the greatest a0 occurring in M.
3. Text: b_{n'} = 0 if a_{n'} = 0 for all members of M with a0 = b0, ..., a_n = b_n; otherwise b_{n'} = 1.
4. R: by induction b0, ..., b_n is the greatest beginning of that length found in M, and it does occur in M. Hence no member exceeds b. If c < b, let k be the first place where they differ; a member of M beginning with b0, ..., b_k exceeds c.
5. R: b does not have the period 0, because no member has it. The text is silent.
6. Text: the exact form as a recursion is postponed. On pp. 27-28 Bernays returns to this rule: "there is a dual fraction in M with ..." quantifies over the totality of dual fractions (laws), the circle pointed out by Weyl. The postponed point is therefore the hinge between § 1 and § 2.

## 6. Role of the theorem (p. 19 r01-r04)
Text: it is the basis of the existence theorems of analysis. One can always avoid citing it, but mostly only by repeating its proof in the special case. ("always" and "special" are new readings.)

## 7. All reals as pairs of positive reals (p. 19 r05-r23)
Text: (A,B)+(C,D) = (A+C, B+D); (A,B)·(C,D) = (AC+BD, AD+BC); equal iff A+D = B+C; less iff A+D < B+C.
Text (boxes): (A,A) is zero; (A+B,A) is the positive B; (A,A+B) is (-B); (A,B)+(B,A) = 0; (A,B) = (C+A,C)+(C,C+B) = (A)+(-B) = (A)-(B).
R: the pair means A - B, and all formulas are correct under this meaning. Left unsaid: that equality is an equivalence relation and that sum, product and order respect it.

## 8. Complex numbers (p. 19 r21-r27)
Text: pairs (A,B) of general reals with (A,B)+(C,D) = (A+C, B+D), (A,B)·(C,D) = (AC-BD, AD+BC); equal iff the components are equal; (A,B) = (A,0)+(0,1)·(B,0) = A + Bi.
The ink distinguishes two alphabets: cursive capitals for positive reals (to r23), upright ones for general reals (from r21). The plain transcription loses this; an edition should keep it.

## Dependence and later use
Used: normal set (p. 12), axioms 6) and 7) (p. 14), dual fractions with strict a0 (p. 16). Used later: pp. 25-28 (critique), 50-52 (union, reducibility), 68 (pairs as the model of a consistency proof by reduction).

## Relation to known texts
The union proof is the least upper bound theorem for Dedekind cuts, with the lower class given by pairs; the pairs of positive reals and Hamilton's pairs for complex numbers are standard. Its own feature is the threefold treatment, by axiom, by definition and by digits. I did not identify a printed source.

## Open
- p. 17 r08.6: whether "können" stands or was blotted out. The original page under magnification would show it.
- p. 19 r11.1: a hook in the margin, probably no word. Comparison with other margin marks of the notebook would settle it.
- p. 18 r04.14: "Normalfolge" is safe in the ink; whether it is a slip depends on its use elsewhere (I found none in the text as read).
