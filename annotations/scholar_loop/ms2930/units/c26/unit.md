# Pages 106 to 109: recursion in set theory, and the system with three sorts of things

**In one paragraph.** Pages 106-107 show that the arithmetic of numbers, fractions and real numbers can be carried out inside the set theory of pages 103-105. The key is a theorem on definition by recursion, stated in full on page 106 and proved only by reference to Dedekind. Page 108 adds the axiom of replacement. It then starts afresh: separation and replacement were schemes with a formula variable, and the new system of pages 108-112 avoids the variable by admitting pairs and sets as things of their own sorts, with their own axioms. Pages 108-109 contain groups I (things with ε), II (pairs with Φ) and the start of III (sets with η).

Marks: **text** = the page says it; **rec.** = my reconstruction. S-numbers refer to `pageNNN/argument.md`.

## 1. Values of functions (106 r04-r06, text)

A function b is a set of pairs, at most one for each first member (page 105). b(x) = y is defined by (Ez)(z ε b & Φ(x,y,z)), "or also" by (u)(z)(z ε b & Φ(x,u,z) → u = y). Rec.: the two agree if b is a function and x is in its domain; outside the domain the second holds for every y.

## 2. Theorem on recursion (106 r07-r24)

**Definition** (r15-r17, text). The numbers up to x are the elements of the intersection Z(x) of all sets that contain x and, with y, every element of y. A marginal arrow places it before the theorem. The defined letter in r15 is blotted; I read n.

**Theorem** (r07-r12, text). If for any fixed numbers x, y the statement 𝔄(x,y,z) holds of exactly one number z, and a and n are numbers, there is a function f on the numbers up to n with f(0) = a and 𝔄(y, f(y), f((y))) whenever (y) is in the domain.

**Proof.** The text gives "Beweise bei Dedekind" (r21). Rec.:
1. Z(0) = {0} and Z((n)) = Z(n) ∪ {(n)}; if (y) ε Z(n), then y ε Z(n).
2. (n) is not in Z(n). For 0: (0) ≠ 0. If ((n)) were in Z((n)), then ((n)) = (n), against page 105 (every number differs from its successor), or ((n)) ε Z(n), and so (n) ε Z(n).
3. Existence by induction: f_0 = {(0,a)}; f_(n) is f_n with the pair ((n), c) added, c the number with 𝔄(n, f_n(n), c). By 2 this is a function, by 1 the condition for (y) = (n) concerns y = n only.
4. Uniqueness by induction, from the uniqueness of z. Hence f_(n) extends f_n.

**Passage to all numbers** (r22-r24, text). Form the pairs (n, f(n)), f(n) being the value belonging to n. They form a subset of the set of all pairs of numbers, by separation, and this set is a function. Rec.: with F(n) = f_n(n), step 4 gives F(0) = a and 𝔄(n, F(n), F((n))) for all n. The page does not say that uniqueness is used, but "the value belonging to n" presupposes it.

Remark: the induction concerns the property "there is a function on the numbers up to n such that …". It contains a quantifier over sets, and is admissible because induction and separation hold for any formula put for A.

## 3. Arithmetic (107)

| rows | text | what follows (rec.) |
|---|---|---|
| r03-r05 | 𝔄 : z = (y); a + n is the second member of the pair with n | a+0 = a, a+(n) = (a+n) |
| r07-r08 | 𝔄 : z = y + b, start value 0: b·n | b·0 = 0, b·(n) = b·n + b |
| r11-r13 | a ≤ b: a is among the numbers from 0 to b; a < b ~ (a ≤ b & a ≠ b) | a ≤ b is a ε Z(b); a total order |
| r15-r18 | fractions: ordered pairs of numbers ≠ 0; (m,n) < (p,q) for q·m < p·n; equivalent for q·m = p·n | m/n, positive only |
| r19 | Dedekind cut: a set of fractions with four properties | the list is not given |

The formula of r03 is missing in the transcription; the ink is clear. The properties of the order (r14) and of the cut are only counted or named.

## 4. Replacement (108 r01-r04, text)

(x)[x ε a → (Ey)(z)(A(x,z) ~ z = y)] → (Eu)(v)[v ε u ~ (Ew)(w ε a & A(w,v))].

I have put the bracket after (z) where the sense demands it; he writes (z) A(x,z) ~ z = y, a slip. Then a reminder on "that which" and a symbol for it (description).

## 5. The system with three sorts (108 r07 to 109 r30)

**Purpose** (108 r07-r08). "Reduktion auf d.. erste(n) Stufe": in the transcription "auf der ersten Stufe"; the ink favours "erste", the sense favours "auf die erste Stufe". Rec.: the formula variable in separation and replacement is to go. Instead of "every property of elements" the axioms speak of Γ-things, and closure axioms for Γ-things (pages 109-110) produce those needed. The number of axioms becomes finite.

**Sorts** (text). A: proper things. B: pairs. Γ: sets. Pairs have A- or B-things as members, Γ-sets have A- or B-things as elements. The sets that are themselves things ("Mengen-Dinge") are A-things.

**Group I**, relations = and ε (not transcribed: "Identität, ε-Beziehung", 108 r19):
* a = a; a = b & a = c → b = c; a ε b → A(a) & A(b)
* for A-things: a = b ~ (x)(a ε x ~ b ε x), and a = b ~ (x)(x ε a ~ x ε b)
* existence: 1) 0; 2) a + (b); 3) Pt(a); 4) Vg(a); 5) (Ex)[A(x) & 0 ε x & (y)(A(y) & y ε x → (y) ε x)]
* corollary: (a) = 0 + (a).

**Group II**, relation Φ(x,y,z) (not transcribed, 109 r08): sorts of the arguments; the pair determines its members; every two A- or B-things have a pair, and only one; equals may replace equals in each place.

**Group III**, relation η, "eigentliche Element-Beziehung" (not transcribed, 109 r25): a η b → (A(a)∨B(a)) & Γ(b); 1) every A-thing has a unit set among the Γ-things. Pages 110-111 continue.

Dependences (rec.): in the first equivalence of group I the direction from right to left follows from the existence of (a). In 1) and 5) the premises A(y) are redundant by a ε b → A(a) & A(b), and in 5) also A(x). The cancelled axiom with B(z) & Φ(x,y,z) was weakened without loss, since the sort axiom gives B(z). 1) and 5) and the unit set (a) are A-things; the unit set of group III is a Γ-thing.

## 6. What it rests on, what uses it

From before: 𝔇, successor, induction (104), intersection from separation (103-104), pairs and functions (105). Used later: group IV (111) gives separation and replacement as single axioms on Γ-things and A-things; page 111 replaces the pairs by sets ((x),(0,(y))) and defines identity by extensionality ("Verbesserung", announced on 108); page 117 takes up Dedekind's numbers at the second level.

## 7. Known text and departures (from general knowledge, to be checked)

Recursion after Dedekind 1888, § 9, transferred from systems and maps to sets of pairs, with Zermelo's numbers. Fractions and cuts in the manner of Landau's Grundlagen der Analysis (1930). The finite system goes back to von Neumann's idea of 1925, but takes sets and not functions as basic, and separates ε from η. This is the division of sets and classes of Bernays's papers of 1937 and later; there pairs are no longer a sort, as already proposed on page 111.

## 8. Slips

108 r03 bracket of (z); 109 r18 brackets of the disjunctions; 106 r11-r12 "die" twice; 106 r12 the verb looks singular ("steht"); 107 r12 "unter den Zahl(en)".

## 9. Open

* 107 r21: the author of the book. Another place where he writes Landau would settle it.
* 108 r15: the sign before "unterscheiden" is not his usual "zu"; "streng zu" and "stets zu" are possible.
* 108 r08: "die" or "der"; a sharper photograph of the overwritten sign.
* 106 r12: "in der Beziehung stehen" or "die Beziehung besteht". The sense is the same.
* 106: f or φ for the function letter; a page where both occur.
* 107 r14, r19: the lists of properties are nowhere in the manuscript as far as it is in the folder.
