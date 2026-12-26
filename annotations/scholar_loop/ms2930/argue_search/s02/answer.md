# Group III, and the consistency of I–IV

## The claim

Page 109 r24–r30 and page 110 r03–r19 demand that certain Γ-things ("Mengen", 110 r01; today classes) exist: 1) {a} for an A-thing a; 2) m∪n, m∩n, and m−n for n⊆m; 3) {(x,x)}, x any A- or B-thing; 4) {(x,y) : x ε y}; 5) domain and converse; 6) m×n; 7) from R, a class of ((x,y),z), the classes of the (x,z) and of the (y,z); 8) the parts of R with (x,z), or with (y,z), in m; 9) a class of pairs with every A-thing ≠ 0 exactly once as first member, and y ε x ("Auswahl!").

Three senses must be kept apart:

* (a) *postulate*: "es gibt" as an axiom. This is what the page does.
* (b) *satisfiability*, together with I, II, IV. The pages do not claim it or ask for it.
* (c) *sufficiency*: these few classes give the class of every condition on A- and B-things. Not said either; the heading "Reduktion" (108 r07–r08) would need it.

## The page's argument

None, for any of the three. Page 112 r06–r10 only says that some demands can be spared. The lecture uses III in IV 1) and 2) (111 r03–r16), where classes replace the formula variable of 103 r20 and 108 r03–r04.

## What can be proved (supplied)

**IV 2) makes pairs of sets into sets (S8).** Let A(x), A(y), Φ(x,y,z). By 1) and 6), {x}×{y} = {z} is a class, and so is R = {0}×{z}. Its domain consists of the elements of the A-thing (0) (109 r03), and 0 occurs in one pair only. IV 2) gives an A-thing b with z ε b. By 108 r22, A(z).

So with the sentence "nothing is both an A- and a B-thing", I–IV are **contradictory** (S9), without using infinity. But this sentence is no formula of the pages. "Dreierlei Arten" (108 r11) suggests it; the formulas never say it. As formulas, I–IV only prove that these B-things are A-things, which is what supplement 1) (111 r18–r20) then arranges.

**Class theorem (S11–S13).** Let V be the domain of 3).

* By 6), 8) and 3), F = {((x,y),x)} and S = {((x,y),y)} are classes.
* By 6), 8), 7), with R also Q the composition R∘Q = {(x,z) : ∃y (xRy & yQz)}: take the triples R×V, keep those with (y,z) in Q, pass to (x,z).
* Code x₁,…,xₙ as ((x₁,x₂),…,xₙ). Composing F and S gives classes Pᵢ relating a tuple to its i-th member.
* The tuples with xᵢ R xⱼ are the domain of (Pᵢ∘R)∩Pⱼ. This settles x ε y and x = y; Φ(x,y,z) says zFx and zSy; x η M gives the domain of Pᵢ∩(Vⁿ×M).
* "Not" is Vⁿ−…, "and" is ∩, and (Exₙ₊₁) is the domain, since a class of (n+1)-tuples is a class of pairs.

By induction on the formula, every condition whose bound variables range over A- and B-things has its class. The predicate A is the domain of 4). The predicate B is reached only if every B-thing is a pair (meant in 109 r10, not laid down) or B is the complement of A.

Consequences: with IV this yields separation (103 r20) and the corrected replacement (108 r03–r04) for all such conditions. In 5) the converse, and in 7) the second half, are superfluous.

**A model without infinity (S14).** Domain: the natural numbers. Let 2m be a set, with elements the 2n for which the n-th binary digit of m is 1; let 2J(u,v)+1 be the pair of u and v, J numbering all pairs. Γ: all classes of numbers (the arithmetical ones suffice). I 1)–4) and II hold; III 1)–8) hold because Γ is closed under the operations; 9) holds with the least element. IV 1) holds because parts of finite sets are finite. IV 2) holds *with the clause "second members are A-things"*; literally it fails for {(0,(0,0))}. With pairs as sets (111 r20), it holds as worded.

**A model with infinity (S15).** Take a model of set theory with a definable well-ordering of all sets (Gödel's constructible sets), pairs as sets, and for Γ the classes definable with parameters. I and IV are the axioms of set theory, separation and replacement included; II and III 1)–8) are clear; 9) takes the least element. So I–IV as formulas are consistent **if ZF is**. With separate sorts and the clause in IV 2) this also holds: build the pairs over sets inside the model.

**No less is needed (S16).** By the class theorem, I–IV contain the schemata of separation and replacement, so ZF without foundation. Von Neumann (1929, from memory) reduces foundation to the rest. The system therefore has the strength of ZF, and by Gödel 1931 its consistency, if it holds, cannot be proved by means it contains.

## What this needs that the page does not name

* The meaning of consistency: "Widerspruchsfreiheit = Erfüllbarkeit" (102 r16); underivability of a contradiction at 81 r20. A model gives both.
* The consistency of set theory: nowhere in the lecture. Relative proofs (from memory): choice, Gödel 1938; classes adding nothing, about 1950. Without 9), definable classes over a given model were within reach in 1929/30; with it, not.
* Induction over formulas for the class theorem: not named here. In print: Bernays 1937, after von Neumann 1925 (from memory).
* Uniqueness of classes. "Die Menge" presupposes it, but no identity for Γ-things is given (109 r21 names A and B only). No proof above uses it.

## Rounds between argument and ink

1. *Does IV 2) carry a clause that the second members are A-things?* 111 r11: after "von denjenigen" the bare outline "Dingen". r13: a blot before "gehört", nothing legible. r14: a Latin A stands before the first "Ding", followed by b; none before the "Dinge" of the Nachbereich nor before the last "Dinge". No clause: the omission is the lecturer's.
2. *Is axiom 1) also for B-things?* 109 r29: "A-", hyphen, "Ding"; no B. {z} for a pair z comes from {x}×{y}, so S8 needs no more.
3. *Choice.* 110 r19: y ε x, letters clear; r18: 0, then "verschiedenen A-Dinge". As read.
4. *Do the pages separate A and B by a formula?* Overviews of 108–111, struck rows included: no formula. The boxed one at 108 r22 only types ε.

The ink confirmed the readings and changed none.

## What the search changed

* *Consistency*: found at 102 r16 (reading not checkable by me; its "=" is marked doubtful) and 81 r20. It fixed the sense of (b).
* *A consistency proof or remark for set theory*: words searched, none found.
* *The schema that classes replace*: 103 r20 and 104 r01–r08. This gave S13 its purpose.
* *Sets as counterparts of logical functions, with Boolean operations, pairs, triples "und so weiter"*: 89 r02–r12, 92 r09–r10. The operations of III continue this list; sufficiency is not stated there.
* *Choice*: no other row found.

The view of `first.md` stands; its conjectures (S9 needs disjointness, the number model, the class theorem) are now proved.

**Prediction about the ink:** at 111 r11.11 and at the "Dinge" of the Nachbereich in 111 r14 an independent reader will find no letter A, while the "Ding" before b has one.

**Strongest objection:** the heading of 108 r11 lays down three *kinds*, so disjointness is part of the system although no formula states it. Then I–IV as written are not merely unproved but contradictory, and the verdict for the consistency should be "claim fails". I answer that the page does not claim consistency, and that S9 is stated for that reading.

## Verdict

`stated without proof`: the classes are postulated; the consistency is not even mentioned. R253 can move to `stated, tested only`, like R251, R252 and R254: its axioms are satisfied in the models above. R255 stays `fails as written`, more exactly: contradictory only if sets and pairs are disjoint.

## What remains open

Whether Bernays knew the class theorem in this winter: no row says so. The programs test finite pieces; S13–S16 rest on the hand proofs, S15–S16 also on literature from memory.
