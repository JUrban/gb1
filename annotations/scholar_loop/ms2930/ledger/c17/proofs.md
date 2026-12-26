# Proofs on pages 68-71

A, B, C stand also for his Fraktur letters. "Rule (x)" and "rule (Ex)" are the two schemata of p. 63. Ledger lines in brackets.

## 1. (x)A(x) -> (Ex)A(x), and the domain (p. 68 r01-r12)
The derivation is not on the page: chain of (x)A(x) -> A(a) and A(a) -> (Ex)A(x) [L01]. The formula is false in the empty domain and holds in a domain of one thing (r02) [L02].
Contrast with Aristotle (r03-r11): his inference needs "there is an A" [L03]; (x)(A(x) -> B(x)) -> (Ex)B(x) has a countermodel (A, B empty) [L05]; so his universal judgement is not (x)(A(x) -> B(x)) [L07].
Verdict: *complete as read* for the point made. The formula of r08 does not depict the inference of r06-r07: its last letter would have to be A, or A & B [L04]. The ink has B. The struck draft in r05 had A; it is refuted too [L06].

## 2. (A -> (Ex)B(x)) -> (Ex)(A -> B(x)) (p. 68 r13-r23) [L08]
1. B(a) -> (A -> B(a)), identical, r15 [L09]
2. (A -> B(a)) -> (Ex)(A -> B(x)), starting formula, r16 [L10]
3. B(a) -> (Ex)(A -> B(x)), chain 1, 2, r18 [L11]
4. (Ex)B(x) -> (Ex)(A -> B(x)), rule (Ex) on 3, r19 [L12]
5. not-A -> (A -> B(a)), identical, r20 [L13]
6. not-A -> (Ex)(A -> B(x)), chain 5, 2, r21 [L14]
7. not-A v (Ex)B(x) -> (Ex)(A -> B(x)), disjunction of 6, 4, r22 [L15]
8. transformation of the front member gives r14, r23 [L16]

Verdict: *complete as read* in its formulas. Step 8 rests on the word "Umformung" that the first reader found in r23. The theorem fails in the empty domain [L08], so it uses the presupposition of section 1.

## 3. Prefixing all-signs (p. 69 r03-r09)
A(a,b) v not-A(a,b) by substitution, then (y), then (x) [L18-L20]. The formulas of r08 and r09 come in the same way from A -> (B -> A) [L21, L22]. Verdict: *complete as read* (steps for r08, r09 supplied).

## 4. Exchange of all-signs (p. 69 r10-r17)
Statement: (x)(y)(z)A(x,y,z) -> (y)(z)(x)A(x,y,z).
1. three starting formulas, r10, r11, r12 [L23-L25]
2. (x)(y)(z)A(x,y,z) -> A(a,b,c), chain twice, r14 [L26]
3. -> (x)A(x,b,c), rule (x) for a, r15 [L27]
4. -> (z)(x)A(x,b,z), for c, r16 [L28]
5. -> (y)(z)(x)A(x,y,z), for b, r17 [L29]

Verdict: *complete as read*. For the existence signs (r18) the page has only the claim; turning the seven formulas by the duality remark gives a correct derivation of (Ey)(Ez)(Ex)A -> (Ex)(Ey)(Ez)A [L30].
Duality (r18-r21): it turns the left figure of section 5 into the right one [L31] and the starting formulas and rules into each other [L32]. For formulas with & or v these two signs must be exchanged as well; the page does not say so.

## 5. Binding on both sides of an implication (p. 69 r20-r26)
Premise A(a) -> B(a), r20 left, missing in the text [L34, L35].
Left: (x)A(x) -> A(a) (r22) [L33]; (x)A(x) -> B(a), chain, r24 [L36]; (x)A(x) -> (x)B(x), rule (x), r25 [L38].
Right: B(a) -> (Ex)B(x) (r23) [L33]; A(a) -> (Ex)B(x), chain, r24 [L37]; (Ex)A(x) -> (Ex)B(x), rule (Ex), r25 [L39].
Cross-check in small domains [L40]. Both parts of the condition in r26 are needed [L41].
Verdict: *complete with the change of L34*; without it there is a gap at r24.

## 6. The same prefix before both sides (p. 70 r01-r16)
From A(a,b,c) -> B(a,b,c): (z), then (Ey), then (x) [L42-L44]. Any of the eight prefixes is possible [L45]; for this one the order z, y, x is forced, hence the struck row r04 [L46]. For the equivalence: the rule on both halves [L47]; the consequence r14 [L48]; cross-check [L49]. Identical transformations behind quantifiers (r16): instances [L50].
Verdict: *complete as read*; the case of ~ is claimed, its steps supplied.

## 7. Transformability (p. 70 r17 - p. 71 r14)
Agreement of truth functions = identity of A ~ B [L51]; = provability of A ~ B needs p. 24 [L52].
Reflexive, symmetric, transitive [L53].
Replacement (r05-r08): *gap in the statement*. As written it is false, S = A and T = B being an instance [L54]; the condition "A transformable into B" is not on the paper and must be understood. With it: cases &, v, not (r09-r11) [L55-L57], which suffice for all connectives [L58]; the induction on S is supplied. Checked for all S up to two layers [L54].
Quantifier (r12-r14): rule of section 6 [L59]. It is a rule for provable equivalences: the implication (A(a) ~ B(a)) -> ((x)A(x) ~ (x)B(x)) with a free is refuted by two things.

## 8. Transformable is more than derivable from each other (p. 71 r15-r26)
Transformable gives derivable both ways [L60]. The converse fails (r16-r17) [L61]:
a) A(a) and (x)A(x): there and back, r18-r19 [L62]; (x)A(x) ~ A(a) not derivable, r20-r21 [L63], since it would give A(a) -> (x)A(x) [L64], which has a countermodel with two things [L65].
b) A and not-A: from A not-A by substitution, r25 [L66]; A from not-A: *fails on the paper*, r26 has the bar on the first letter and so repeats r25 (or, with "aus" for "und", has one "aus" too many) [L67]; the step meant is correct [L68]; A ~ not-A is not identical [L69].
Verdict: *complete*, apart from the slip in r26 and with p. 84 (derivable formulas hold in every finite domain) for the two underivabilities.

## The lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Its entry for page 071 r26 agrees with L67. It says transformability is preserved under all connectives and quantifiers: true, but the page omits the condition of the replacement statement and the case (Ex).
