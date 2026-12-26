# Proofs on pages 113-117

d is his delta, s' the successor, eps his epsilon. "Up to n" means: no countermodel with 1 to n things, or no counterexample with numbers up to n. That is evidence. The substitutions, propositional steps and induction steps were checked exactly.

## Page 113 (ms 81): identity

**Characterisation.** a = a and a = b -> (Aa -> Ab), for every A, hold of identity and of no other relation. r03-r06; L01-L04 (all relations on up to 3 things). *Complete as read.*

**Symmetry and transitivity.** a = b -> b = a; a = b & b = c -> a = c.
1. a = b -> (a = c -> b = c): second axiom with A(x) := x = c. r08, L05
2. (struck) the consequence with A(x) := c = x, and its premises exchanged: correct, not used. r09-r10, L06, L07
3. c := a in 1: a = b -> (a = a -> b = a). r11, L08
4. With a = a: a = b -> b = a. r12, L09
5. a and b exchanged in 1: b = a -> (b = c -> a = c). r13, L10
6. From 4 and 5: transitivity. r14, L11

*Complete as read.*

**Remark.** The three laws give replaceability only in statements with no other basic relation. r15-r18, L12. The program shows both halves: E-equal things cannot be separated by E alone, and a further predicate separates them on two things. *Complete as read* (he gives no proof).

**Description.** Sol(A): (Ea)Aa & (b)(c)(Ab & Ac -> b = c), "exactly one". From it A(eps_a Aa). r18-r23, L13, L14, L15. *Complete with the change of L14* (the name over the brace). The premise is needed.

## Page 114 (ms 84): quantifiers from the epsilon

Given (page 081): Ab -> A(eps_a Aa).
1. (a)Aa stands for A(eps_a not-A a), (Ea)Aa for A(eps_a Aa). r03-r04, L16, L17
2. Ab -> (Ea)Aa is the given axiom. r06, L18
3. The axiom for not-A; by contraposition (a)Aa -> Ab. r07, L19, L20
4. From S -> Ba, a not in S: S -> B(eps_a not-B a), that is S -> (a)Ba. r08-r10, L21, L22
5. From Ba -> S: B(eps_a Ba) -> S, that is (Ea)Ba -> S. r11, L23
6. So only substitution and renaming are needed for the quantifiers. r01-r02, r12, L24. Propositional logic is still used, in step 3.

*Complete as read.* The bars stand where they must: of the eight ways to set them in r07 only his and the axiom itself hold.

**Successor.** With the operation n', existence and uniqueness need no axiom. r15-r17, L25. *Complete as read.*

**a = b -> a' = b'.**
1. a = b -> (c = a' -> c = b'): equality axiom with A(x) := c = x'. r21, L28
2. a' for c; a' = a' detached. r21, r18, L26

*Complete as read.* The strokes deleted after c in r21 had to go: with c' the substitution of a' does not give a' = a'.

**Not derivable from the three laws alone.** r19-r20, L27. He gives no model. Three things suffice; on the numbers, 1 ~ 2 and nothing else keeps a' != 0 and d(a') = a and refutes the formula. *Complete with this countermodel.* The first reader's example 0 ~ 1 also refutes it but violates a' != 0.

## Page 115 (ms 92): every starting formula is correct

1. a' != 0, d(a') = a, a = a give correct formulas; delta removed innermost first. r01-r05, L29, L30
2. a = b -> (Aa -> Ab), same numeral: Aa and Ab become the same formula, so U -> (W -> W). r06-r10, L31, L32
3. Different numerals: false antecedent. r11-r12, L33. Cases 2 and 3 together on random instances: L34
4. S, S -> T correct, so T correct. r13, L35
5. The tree has only starting formulas, repetitions and inferences; the end formula is correct. r14-r15, L37 (not checkable: any proof whatever)

*Complete with the change of L32*, given pages 087-088 for step 5 and page 088 for the logical axioms.

**Variant with Z.** r17-r23, L38-L42. With "a = b is correct if both are the same numeral" and "Za is correct if a is a numeral", all six axioms are correct, also for figures that are no numerals. *Complete with the change of L40.* The premise Za is needed for a = a and d(a') = a, not for a' != 0. The struck premise Za & Zb is superfluous, not wrong. `lecture/lecture.md` reports that page 115 is the version its proof requires: the proof requires the premise at a = a, but it would also go through with Za & Zb left standing.

## Page 116 (ms 101): order from d(a,b)

Definitions: d(a,0) = a, d(a,b') = d(d(a,b)); a < b for d(b,a) != 0. r06-r07, L44, L45. The laws of + are assumed. He names only the induction variable or the cases; the calculations are the program's.

1. d(0,c) = 0. Induction on c. r09, L47
2. d(a,b) != 0 -> a = b + d(a,b). Induction on b. r10, L48
3. d(a',b') = d(a,b). Induction on b. r12, L49
4. d(a+c,b+c) = d(a,b). Induction on c, with 3. r13, L50
5. d(a+b,b) = a, d(a,a) = 0, a < b -> a != b. From 4. r14, L51-L53
6. b < a -> b < a'. From 2, 4. r16, L54, L55
7. d(a',b) != 0 -> d(a',b) = (d(a,b))'. From 2, 4. r17, L56
8. d(d(a,b),c) = d(a,b+c). Three cases, with 1, 2, 4. r18-r19, L57, L58
9. not (a < b & b < a). From 1, 2, 4. r20, L59, L60
10. d(a,b) = 0 & d(b,a) = 0 -> a = b. Induction on b. r23, L61
11. a < b v b < a v a = b; a != b -> a < b v b < a; d(a,b) = 0 <-> a <= b. From 5, 9, 10. r24-r27, L62-L64

*Complete as read* (L46 changes only the number of the noun in r08). Step 10 goes through for a fixed a: if d(a,b) = e', then a = b + e' by 2, and d(a,b') = 0 makes a = b'; if d(b,a) != 0, 6 contradicts d(b',a) = 0; if both are 0, a = b by hypothesis and d(b',b) = 0' contradicts it. The first reader's route needs the hypothesis for all a; this one does not.

**Elimination of all epsilons, consistency of the unrestricted one.** r02-r05, L65. *Gap on these pages*: the procedure is that of pages 093-096, not checkable here.

## Page 117 (ms 105): several epsilons; choice

**Remark on one and several epsilons.** r01-r09, L67-L69. Examples confirm that a value cannot depend on an epsilon that does not occur, that it can on one that does, and that the inner term of r07 is a function of a. The consistency proof itself is only referred to (L80).

**Choice.** (a)(Eb)A(a,b) -> (Ef)(a)A(a,f(a)).
1. (Eb)A(a,b) -> A(a, eps_b A(a,b)). r17, L72
2. (a) on both sides. r20, L73 (nothing unread after it, L74)
3. (a)A(a,g(a)) -> (Ef)(a)A(a,f(a)). r22, L75
4. eps_b A(a,b) for g(a). r23-r24, L76; as written r24 lacks the comma between the two arguments, a slip of the pen, L77
5. 2 and 4 chained give the theorem of r16. L71 (chaining not written on the page)

*Complete as read, with the comma of L77 understood and the change of L74.*
