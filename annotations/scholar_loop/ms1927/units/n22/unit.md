# Commentary on five leaves: p. 81, 84, 92, 101, 105 of the notebook of 1927

The five leaves are not consecutive. Each is supplemented below by the neighbouring pages (scan numbers in outline.md). "Text" means the page says it; "reconstruction" means I supply it.

## 1. Identity and the descriptive epsilon (p. 81, scan 113)

Axioms (text): (I1) a = a. (I2) a = b -> (Aa -> Ab), A an arbitrary formula variable.

1. a = b -> (a = c -> b = c). I2 with A(x) := x = c. (r08)
2. a = b -> (a = a -> b = a). 1 with c := a. (r11)
3. a = b -> b = a. From 2 and I1. (r12)
4. b = a -> (b = c -> a = c). 1 with a, b exchanged. (r13)
5. a = b & b = c -> a = c. From 3, 4. (r14)

The text gives the formulas and the names of the laws; the substitutions are reconstruction. A detour through c = a -> c = b was deleted (r09–r10).

Remark (r15–r18): the three laws hold for every equivalence relation and give replaceability only for statements in which no other basic relation occurs.

Definition (r18–r23): Sol(A) for (Ea)Aa & (b)(c)(Ab & Ac -> b = c). After a proof of Sol(A) the term eps_a Aa may be formed, and A(eps_a Aa) holds. At this stage epsilon is Russell's description, i.e. the later iota rule of Hilbert–Bernays, but already written with the epsilon. P. 82 builds on it: transfer of Sol along equivalence, a characteristic term beta(S) with values 0, 1. The name Sol was unread on this page.

## 2. Quantifiers from epsilon (p. 84, scan 114)

P. 83 drops the condition: Ab -> A eps_a Aa (E). Definitions (text): (Ea)Aa := A eps_a Aa; (a)Aa := A eps_a(not-A a).

1. Ab -> (Ea)Aa: this is (E). (r06)
2. not-Ab -> not-A eps_a(not-A a): (E) for not-A. Contraposition: (a)Aa -> Ab. (r07)
3. S -> B a gives S -> B(eps_a not-B a), i.e. S -> (a)B a. (r08–r10)
4. B a -> S gives B(eps_a B a) -> S, i.e. (Ea)B a -> S. (r11)

So of all rules only substitution and renaming remain (r12). This is Hilbert's reduction of the quantifiers to the choice function (with the epsilon in the positive form).

Axioms of number theory: n' as an operation; existence and uniqueness of the successor need no axiom (r15–r17). a = b -> a' = b' follows from I2 by A(x) := c = x', then c := a' (r18, r21). From the three laws alone it does not follow (r19–r20); the text gives no countermodel, mine is in argument.md. P. 85 goes on with 0, a' != 0, delta(a') = a, and induction.

## 3. Consistency of quantifier-free arithmetic without induction (p. 92, scan 115)

Setting (p. 89–91): a proof of 0 != 0 is dissolved into a tree; variables are replaced by numerals; delta is computed. The formulas become numerical. Claim: each is correct in the sense of the truth tables.

1. Number axioms and a = a: evident. (r01–r05)
2. a = b -> (Aa -> Ab), a and b become the same numeral: result U -> (W -> W), correct. (r07–r10)
3. Different numerals: k = l -> A, antecedent false, correct. (r11–r12)
4. Modus ponens preserves correctness. (r13)
5. The end formula is numerical, is not changed by the process, and is correct. (r14–r15) So it is not 0 != 0 (reconstruction of the last sentence, stated on scan 87 as the aim).

Variant with Z (r17–r23): axioms Z0; Za -> Za'; Za -> a = a; a = b -> (Aa -> Ab); Za -> a' != 0; Za -> delta a' = a. Any figure built from the signs is a functional. k = l is correct only for the same numeral, Zk only for a numeral. The premise Za & Zb of the equality axiom was written and then deleted. My explanation: with this definition an equation with a non-numeral is false, so the axiom is correct without a premise. The text does not say so. P. 93 (scan 89) uses this variant and leaves some delta unreduced.

## 4. End of the elimination of epsilon; delta(a,b) (p. 101, scan 116)

Conclusion of p. 97–100: a proof can be changed so that the last epsilon disappears; repetition removes all. This proof is for the restricted epsilon (with proved Sol). It yields the consistency of the unrestricted one for numbers, because the least number function can be introduced by the restricted epsilon and has the properties of a choice function (p. 102). The page prepares this.

Definitions: delta(a,0) = a, delta(a,b') = delta delta(a,b); a < b := delta(b,a) != 0.

1. delta(0,c) = 0. Induction on c. (r09)
2. delta(a,b) != 0 -> a = b + delta(a,b). Induction on b. (r10)
3. delta(a',b') = delta(a,b). Induction on b. (r12)
4. delta(a+c,b+c) = delta(a,b). Induction on c. (r13)
5. delta(a+b,b) = a, delta(a,a) = 0, a < b -> a != b. From 4. (r14)
6. b < a -> b < a'. (r16)
7. delta(a',b) != 0 -> delta(a',b) = (delta(a,b))'. (r17)
8. delta(delta(a,b),c) = delta(a,b+c). Three cases. (r18–r19)
9. not (a < b & b < a). (r20)
10. delta(a,b) = 0 & delta(b,a) = 0 -> a = b. Induction on b. (r23)
11. a < b v b < a v a = b; a != b -> a < b v b < a; delta(a,b) = 0 <-> a <= b. (r24–r27)

The text names the induction variable or the cases; the calculations (argument.md, S5–S16) are reconstruction and all go through. In 10 the hypothesis must be taken for all a. The formal elementary theory is later found in Hilbert–Bernays I; that parallel is from memory.

## 5. Several epsilons; function variables and choice (p. 105, scan 117)

P. 104: a single eps_a A a is first replaced by 0; if some A z comes out correct, by the least such z_0. P. 105 names the assumption: the value of A z must not depend on the replacement, true because the epsilon does not occur in A (r01–r03). It fails when eps_a B a is a part of A b (r04–r05), and still more when an inner term eps_b B(a,b) contains the variable bound outside and so stands for a function (r06–r08). For this Ackermann is referred to (r09). The two situations are the later distinction of embedded and superordinate epsilon terms in the substitution method.

Analysis: functions with values 0, 1; function variables with arguments; only a functional containing the argument variable may be substituted (r11–r15).

1. (Eb)A(a,b) -> A(a, eps_b A(a,b)). (r17)
2. (a)(Eb)A(a,b) -> (a)A(a, eps_b A(a,b)). (r20)
3. (a)A(a,g(a)) -> (Ef)(a)A(a,f(a)). (r22)
4. (a)A(a, eps_b A(a,b)) -> (Ef)(a)A(a,f(a)). 3 with eps_b A(a,b) for g(a). (r23–r24)
5. (a)(Eb)A(a,b) -> (Ef)(a)A(a,f(a)). From 2 and 4 (chaining not written; the result is r16).

This is countable choice from sets of numbers. For sets of real numbers variables for functions of functions are needed (r26–r27); p. 106 goes on with eps_f.

## Slips and peculiarities of the writer

- p. 105 r24: comma missing in A a eps_b(...).
- p. 101 r03: construction with darf is incomplete, if the word before it is read rightly.
- p. 101 r06: step written before start, corrected by a line. r20: first version of the bracket deleted.
- p. 105 r21 runs to the edge of the leaf.

## What stays open

- p. 81 r01.9: the last word; a second occurrence in the notebook would settle it.
- p. 92 r10.9: letters W or V and U; only the identity of the two inner letters matters.
- p. 92 r09.11: compound of kommen.
- p. 101 r03.3: ending of the verb. p. 105 r12.5: ist or in. p. 105 r06.7: superposition or deliberation; an occurrence of the former elsewhere would settle it.
- p. 84 r18.5: name of the axiom with -heits- or -ungs-.
