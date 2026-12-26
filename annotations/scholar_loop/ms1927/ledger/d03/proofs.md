# Proofs of pages 7–10, with their ledger lines

"Added" marks a step the page does not write out. x′ is the successor; numbers begin with 1. From page 6: a+1=a′, a+n′=(a+n)′, a·1=a, a·n′=a·n+a.

## Page 7

**P1. The laws of arithmetic** (r04–r15). For all a, b, c, each by induction on the letter in brackets:
1. a+(b+c)=(a+b)+c (c): L01. 2. 1+a=a+1 (a): L02. 3. a+b=b+a (a): L03, with 1 and 2. 4. a(b+c)=ab+ac (c): L04, with 1. 5. a(bc)=(ab)c (c): L05, with 4. 6. 1·a=a·1 (a): L06. 7. a′b=ab+b (b): L07, with 1. 8. ab=ba (a): L08, with 6 and 7. 9. (b+c)a=ba+ca, without induction: L09, from 4 and 8.
The page gives statements, order and letters; the program found base and step of every one (added). The order works: L10.
Verdict: *complete as read* (the readings: L22–L30).

**P2. a<b and b<c give a<c** (r17), where a<b means a+c=b for some c (r15–r18). b=a+x, c=b+y, so c=a+(x+y): L11 (added; the page says "one proves"). *Complete as read.*

**P3. Never a<a** (r18–r24). L15.
1. Base (r19–r20): 1+c=c+1=c′ (L12, L31, L32); c′ is not 1 (axiom 2, page 5); so not 1<1 (L13).
2. Step (r22–r24): from a′+c=a′ follow c+a′=a′, (c+a)′=a′, then c+a=a by axiom 3 of page 5, so a<a (L14, readings L33–L36).

Verdict: *complete as read*. This is the one proof the page carries out in full.

**P4. Every non-empty set of numbers has a least number** (r25–r30). L16.
1. Enough to show by induction on n: every set that contains n has a least number (r29–r30).
2. Base: 1 is the least of all. Step: M contains n′; k is the least of M with n added; if k is in M it is the least, otherwise n′ is (added; L17).

Verdict: *gap at the induction*, which the page only announces; the gap closes as in L17.

**P5. Of two different numbers one is the smaller** (r30). P4 for the set {a,b}: L18. *Complete as read.*

**P6. Divisibility** (r32–r37): a|b means a·c=b for some c (parallel to <: L21). a|a with c=1: L19. Transitive by law 5: L20. *Complete as read.*

## Page 8

**P7. Axioms with < as basic relation** (r01–r10). The numbers satisfy 1)–5): L37–L40; "non-empty" is needed: L41; each of 3), 4), 5) fails in some order, so none is empty: L42. *Holds as read.* The reading "grösste" in 5) and the older "letzte" say the same of an order: L60.

**P8. Where the axioms hold in general** (r11–r12). 1), 2) for every ordered set: L43. 4) for every well-ordered set: L46. 3) for every *infinite* ordered set: L44, **fails on the paper**: the numbers followed by one more element are infinite and have a greatest element. The ink has the word plainly. Perhaps meant: the converse (L45), or ordered sets without a last element. The lecture account says the same; nothing later rests on it.

**P9. < by implicit definition** (r15–r17): never a<a; a<a′; transitivity. These determine < uniquely, and none can be left out: L47, L53. In general (added): a<a+c by induction on c; any further pair a<b with b≤a would give a<a. *Complete with the added argument.*

**P10. < by recursion** (r18–r28). The struck function gives a−b for a>b and otherwise 1, so it confuses a=b+1 with a≤b: L48. With 0 the criterion works: L49, L54. Exercise 3 is solvable: δ(a,0)=a, δ(a,b′)=δ(δ(a,b)), δ(0)=0, δ(a′)=a: L50, readings L56–L59. The page sets the exercise and gives no solution.

## Page 9

Axioms 1)–4) (r11–r14) hold in the positive rationals; no finite system of up to 3 elements satisfies 1)–3): L61, readings L73–L76. α>β means α=β+ξ: L62, L77.

**P11. Consequences** (r19–r23).
1. 3) says: never α<α. L63, L78.
2. From 1) and 2): transitivity. L64, L80; 1) is needed: L79.
3. From 4): of two *different* magnitudes exactly one is the smaller. L65. If "entweder … oder" is exclusive this is 4) itself. If it is not, uniqueness also needs 3) and step 2: with addition of residues mod 3, 1), 2) and the inclusive 4) hold and both cases occur.
4. From 1): there is always a greater one, α+α. L66.
5. That there is always a smaller one is 5). L67, L81; 1)–4) do not give it (positive integers).

Verdict: *complete as read*, with "different" understood in step 3.

**P12. The cut axiom** (r24–r28). It is a real demand: the positive rationals satisfy 1)–5) and violate it: L68. Both classes must be non-empty, which the page does not say; otherwise 6) contradicts 5). The two cases exclude each other because of 5): L69. The short form ("produced by a magnitude") says the same: L70.

## Page 10

**P13. 6) excludes infinitely small magnitudes** (r01–r02; the page only asserts it). Suppose n·α≤β for all n. I: all x<n·α for some n; II: the rest.
1. I lies below II; I has no greatest element, as x<n·α<(n+1)·α. 2. Let s be the least of II; s=α+t; t<s is in I; t<n·α; so s<(n+1)·α, against s in II.

L82; the readings L92, L94. *Gap on the page*, closed by the first reader's argument. 6a) does not follow from 1)–5): L85.

**P14. Division of 6) into 6a) and 6b)** (r04–r17). 6a) has to stand among the requirements in 6b): L87, L96. That 6a) and 6b) together give back 6), and that 6b) divides into 6\*) and the axiom of page 12, was not computed: L86, L88. *Not checkable here.* Neither is the claim about numerically determinable ratios (L83).

**P15. The m-th part** (r18–r23). 6\*) is a real demand: L89, L98. β is unique: of two different β one is β+ξ, and m·(β+ξ)=m·β+m·ξ by induction on m, so by 3) the multiples differ: L90 (added; the page says "one proves"). The two definitions name one relation: L91, L101, L102. *Complete with the added proof.*
