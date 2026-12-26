# Pages 98-101: Löwenheim's theorem, the one-place calculus in the finite, Ackermann's case (Ex)(y)

Signs: [T] the text says it, [R] my reconstruction, [C] checked by computation.

## 1. Darii decided (98.01-98.07)

1. Darii: ((x)(M->P) & (Ex)(S & M)) -> (Ex)(S & P). [T, r02]
2. = (Ex)(M & ¬P) v (x)(¬S v ¬M) v (Ex)(S & P). [T, r03]
3. = (x)(Ey){¬S(x) v ¬M(x) v (M(y) & ¬P(y)) v (S(y) & P(y))}. [T, r04; (Ex) distributes over v, p. 74]
4. A formula (x)(Ey)A(x,y) is allgemeingültig if and only if A(1,1) is identical (p. 94) [R as the link], so ¬S v ¬M v (M & ¬P) v (S & P) is to be examined. [T, r05]
5. = ¬S v ¬M v ((M v S) & (¬P v S) & (M v P)); the factor ¬P v P is left out. [T, r06]
6. Every factor contains S or M: identical. [T the result, r07; R the reason]

## 2. The theorem of Löwenheim (98.08-100.08)

*Statement* [R in this form]: a formula of the first order that is satisfiable is satisfiable in a finite domain or in the domain of the numbers 1, 2, 3, .... The text proves it "on an example", which stands for the general case: by pp. 95-97 a formula may, as far as satisfiability goes, be replaced by one with all (x) before all (Ex).

1. Let (x)(y)(z)(Eu)(Ev)A(x,y,z,u,v) be satisfied in an infinite domain by definite functions, and be satisfiable in no finite domain. [T, 98.09-13]
2. One individual is called 1. To every triple x,y,z an ordered pair u,v is assigned with A(x,y,z,u,v) true, by a *definite choice* (underlined). [T, 98.14-18] This is the axiom of choice; it is not named.
3. Number triples are ordered by their greatest number, then lexicographically (1,1,4 after 1,3,1; 1,2,3 before 1,3,1). [T, 98.19-21]
4. The triple 1 1 1 has a pair u111, v111. Both equal to 1 would give a one-membered model, excluded. New things get the smallest free number. Say u111 = 2, v111 = 3. [T, 99.03-11]
5. The triples 1 1 2 to 3 3 3 are gone through, new things get the next numbers. At least 4 is used, otherwise {1,2,3} would be closed under the assignment and be a three-membered model. [T, 99.12-17]
6. If the numbers up to k are used, the triples 1 1 4 to k k k are gone through; again a new number is needed. [T, 99.17-21] The text gives as reason "weil sonst die Formel k-zählig *identisch* wäre"; it must be *erfüllbar*, as in step 5.
7. So every number names a thing, different numbers different things. [T, 99.22]
8. Phi1, Psi1, X1 are defined on numbers by the values of Phi, Psi, X at the things named. [T, 100.01-07]
9. They satisfy the formula: for k,l,m the assigned pair of the three things was numbered when the triple came up, by p,q say, and A has for k,l,m,p,q the value it has for the things. [T the result, 100.07-08; R the reason]

This is the proof by a countable part of the given domain (Skolem 1920), so it gives more than the statement: the new model is a part of the old one. It is not the proof that builds up assignments of truth values stage by stage without choice (Skolem 1922, 1929). Example in place of the general proof is the only economy; nothing is missing. Why the case of finite satisfiability is put aside: there the numbering might stop.

## 3. One-place calculus: satisfiable implies satisfiable in the finite (100.09-100.21)

1. Theorem, and its equivalent by negation: a formula of the one-place calculus identical in every finite domain is allgemeingültig. [T] He recalls that such a formula is even derivable (p. 97), and wants a simpler proof. [T]
2. P, Q, ..., T: k predicate variables, satisfied by Phi, ..., Omega. There are 2^k possible distributions of values; things with the same distribution form a class. [T, catchwords]
3. The classes, at most 2^k, form a domain on which the functions are carried over; by induction on the formula truth is unchanged. [R] So the formula is satisfiable for an at most 2^k-membered domain. [T]

Consequence [R]: with p. 94 (fewer members are no harder for identity) one test, for 2^k members, decides the formula. By contrast p. 86-88 has shown that with two-place letters the theorem is false.

## 4. Ackermann's case (Ex)(y), for Allgemeingültigkeit (101.01-101.12)

*Remark* [T, no proof]: if (Ex)(y)A(x,y) is valid for a domain of at least 4 individuals, so is the formula A* obtained by deleting from the distinguished conjunctive normal form of A(x,y) all A(x,y), A(y,x), B(x,y), B(y,x), ..., and keeping A(x,x), A(y,y), B(x,x), B(y,y), .... Hence reduction to the one-place calculus, since A* implies A trivially.

*Proof* [R]:
1. Let A* be false in a domain D with n >= 4 members. The *type* of a thing is the distribution of the values of A(x,x), B(x,x), .... For every type t in D there is a type g(t) in D and a member C of the normal form whose kept part is false for x of type t, y of type g(t).
2. The types are finite in number, so g has a cycle t1 -> t2 -> ... -> tm -> t1 of different types, m <= n.
3. Give n things types from the cycle, and to each thing e a partner f(e) of the type g(type of e), in such a way that never f(e) = e or f(f(e)) = e. For m >= 3: one thing for each type, in the cycle. For m = 2: four things of types t1, t2, t1, t2 in a cycle. For m = 1: three things in a cycle. Every other thing gets type t1 and as partner a thing of the cycle of type t2 (t1 if m = 1).
4. The deleted members of C concern only the pairs (e, f(e)) and (f(e), e). In the distinguished form each occurs exactly once, with one sign; by 3 no pair is claimed twice. So their values can be chosen to make C false at (e, f(e)).
5. Hence for every x there is a y with A(x,y) false: (Ex)(y)A(x,y) is not valid for n members. q.e.d.

Four things are needed exactly for m = 2, three for m = 1. **This is what his two examples show:**
* (Ex)(y)(F(x,y) v ¬F(y,x)) (r09, in the ink, not in the transcription): m = 1; valid for 1 and 2, not for 3. [C]
* (Ex)(y)([A(x,x) v ¬A(y,y) v A(x,y) v ¬A(y,x)] & [B(x,x) v ¬B(y,y) v A(x,y) v ¬A(y,x)]) (r10-r11): m = 2; valid for 1, 2, 3, not for 4, while A* fails already for 2. [C] So "mindestens 4" cannot be improved. He had first written B(x,y), B(y,x) in the second line and wrote A over it; with B the example would fail for 2 members. [C]

For one two-place letter I ran through all 65536 normal forms: with 4 members no exception to the remark, with 3 members 50, with 2 members 698. [C]

Relation to Ackermann (from memory, to be checked): his paper of 1928 treats satisfiability with one universal sign between existential ones, a much harder case; the special case here has only two signs and is of the kind settled in Bernays and Schönfinkel 1928. The page is headed "Bericht", what follows is a "Bemerkung" and an example.

## 5. Identity added (101.13-101.17)

* (Ex)(Ey)((x≠y) & (z)(A(x) & A(y) -> A(z))): valid exactly for at least 2 members. [C, R]
* [(Ex)(Ey)(A(x) & A(y) & x≠y) -> (z)A(z)]: valid exactly for at most 2 members. [C, R]
* The sentence "für den mindestens zweizähligen und auch höchstens zweizähligen Individuenbereich identisch" fits the two together: formulas with identity can fix the number of members. So a formula with identity valid for k+1 members need not be valid for k: the first formula breaks the rule of pp. 84 and 94. [R]
* (x)(Ey)(A(x) & A(y) -> x = y): valid everywhere (y = x). Purpose not said.

Used later: p. 102 begins with the elimination of identity by a congruence I, for satisfiability. Pages 120-125 take up finiteness and infinity in the second order.

## Slips of the writer

* 99.21 "identisch" for "erfüllbar" (certain as mathematics, the ink is clear).
* 101.10-11: conjunction members without brackets; harmless.

## Open

* 101.03 "den" or "einen" Bereich (ink: a level stroke like eine). No effect on the mathematics.
* 99.05.7: form of übereinstimmen (I read übereinstimmten). A second place with the past tense of the word would settle it.
* 101.15: division of the sentence between the two formulas; 101.17: purpose. Notes of a hearer would settle both.
* The struck line at the foot of p. 99 has no row ("wir definieren nun die erfüllenden logischen Funktionen als Funktionen").
