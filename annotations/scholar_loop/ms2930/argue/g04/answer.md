# Group III (pp. 109–110) and the consistency of groups I–IV

A(x): set ("A-thing"); B(x): pair; Γ(m): class ("Menge"). V: all A- and B-things.

## 1. The claim

**(a) Group III** (p109 r24–r30, p110 r03–r19) is headed "Axiome über die Γ-Dinge". It *demands* classes:
1) the unit class of each A-thing; 2) union, intersection, and the remainder of a subclass; 3) {(x,x)}; 4) {(x,y): x ε y}; 5) domain and converse of a class of pairs; 6) m×n; 7) from a class of ((x,y),z) the classes of the (x,z) and of the (y,z); 8) from such a class, and a class m of pairs, those ((x,y),z) with (x,z) in m, and those with (y,z) in m; 9) a class of pairs in which every A-thing x ≠ 0 is first member exactly once, with y ε x ("Auswahl!").

"There is" has two senses. As axioms the sentences need no proof. That a given domain of sets and pairs has a system of classes fulfilling them needs an argument. The heading decides for the first; the second is our question.

**(b) Consistency of I–IV.** Neither page raises it. The lecture has the notion: p. 81 "Frage der Widerspruchsfreiheit: 𝔄 and not-𝔄 not both derivable"; p. 102, several axioms joined to one formula, consistency set beside satisfiability.

## 2. The page's own argument

There is none. There are only corrections: the class of all A-things was demanded and struck (p110 r02), as was the range (r08–r10). Page 112 r06–r10 says, without proof, which demands can be spared. The struck r02 can be spared: x ε {x}, so the A-things are the domain of 4) (K03).

## 3. What can be proved

**3.1 What group III achieves (supplied).** *For every formula φ(x₁,…,xₙ) built from ε, =, Φ, η with "not", "and", "there is a thing" (no bound class variable), whose parameters are classes or A-things, axioms 1)–8) give the class of the n-tuples ((…(x₁,x₂),…),xₙ) with φ.* Induction on φ:

* V is the domain of 3); Vⁿ by 6).
* An idle last place: multiply by V (6). An idle place before the last: 8), first half. Two neighbouring last places: 8), second half. The wrong order: converse, 5). Equal places x ε x: domain of the intersection of 4) with 3).
* z=(x,y): cut 3) with (V×V)×V. This is the class of all ((x,y),z) with z=(x,y), and 7) gives from it "x is the first member of z" and "y is the second member of z". By group II, Φ(x,y,z) is their conjunction.
* x ε a, for a set a: domain of 4) cut with V×{a}; {a} by 1).
* "Not": remainder in Vⁿ; "and": intersection; "there is": domain, the bound variable standing last.

Checked on 160 atomic and 400 random formulas over six things (K01, K02). So the finitely many axioms replace the formula variable of the first version, in separation and in replacement. I take this to be the purpose of the group; the page does not say so. From memory: von Neumann's idea (1925), Bernays's later "class theorem" (1937).

Limit: 1) speaks of A-things only (ink confirmed). A pair of A-things has a unit class, {u}×{v}. No axiom of II says that every B-thing is a pair; an unpaired one need not have a unit class: the classes unchanged by a swap of two such things satisfy all of III (K07). Supplement 1 (p. 111) removes this.

**3.2 Group III is harmless by itself.** I and II do not mention classes. Given any domain for I and II, let every totality of A- and B-things be a class: 1)–8) hold at once, 9) by the axiom of choice for the metatheory. So I–III are satisfiable if I and II are.

The risk lies in IV. By 3.1 there is Russell's class {x : not x ε x} (K03). If every class had the members of a set, a contradiction would follow. IV 1) asks this only of classes included in a set; so Russell's class is included in no set.

**3.3 Group IV as worded.** From 0, 1) and 6) one gets the class with the one pair (0,(0,0)). Its domain has the members of (0), its first member occurs once; IV 2) (p111 r11–r15) then gives a set b with (0,0) ε b, so A((0,0)) by p108 r22 (K04). If the "dreierlei Arten von Gegenständen" (p108 r11) exclude each other, I–IV as worded are *contradictory*. But no row states this exclusion as an axiom. The listed sentences alone only force pairs of A-things to be A-things, and they have a model relative to 3.4: take the pairs of p111 r20 as B-things. So S45 needs the premise "sorts are disjoint". Repair: second members must be A-things, or supplement 1.

**3.4 Consistency of the repaired I–IV.**

* *Without infinity (I 5).* A-things: the hereditarily finite sets; every totality a class; choice by a fixed enumeration. I 1)–4), II, III hold; so does IV, subsets and single-valued images of finite sets being finite (K05, K06). I 5) fails. Page 104 says as much: without that axiom one does not get beyond the finite.
* *Without IV 2.* The sets of rank below ω+ω, all totalities as classes. IV 2 fails there for n ↦ ω+n.
* *Without the power set (I 3).* The hereditarily countable sets, all totalities as classes.
* *Everything.* (i) If there is a strongly inaccessible κ: sets of rank below κ, all totalities as classes, choice in the metatheory. (ii) From the consistency of ZF alone: take a model of ZF with V=L (Gödel 1938) and its classes definable with parameters. 1)–8) hold because definable classes are closed under these operations; 9) by the least element in the definable well-ordering of L; IV 1) and 2) are the separation and replacement schemata.
* *Conversely*, 3.1 with IV yields separation and replacement for every formula about sets, hence ZF without foundation, which is as strong as ZF (von Neumann 1929, from memory). **So the repaired I–IV are consistent exactly if ZF is.** By Gödel's second theorem (1931) they cannot prove it themselves, if consistent.

So it is infinity, power set and replacement *together* that ask for the strong assumption, not group III.

## 4. What this needs that the page does not name

* Induction over formulas (3.1): in the lecture for the predicate calculus, not here.
* Free formation of totalities in an infinite domain (3.2): not in the lecture; p. 116 calls the "totality of logical functions" unsatisfactory in content; usual set theory of the time.
* Choice in the metatheory, for 9): the lecture has it only as this axiom.
* An inaccessible number: not in the lecture; to be had (Zermelo's models, 1930).
* Definable classes over L: neither (1938).
* Disjointness of the sorts: only in the words of p108 r11.

Dates: from memory.

## 5. Log: argument and ink

1. *Asked:* are the restrictions in III as read? *Ink:* p110 r04 has the Teil- outline joined to "Menge"; p109 r29 a plain Latin A with hyphen; p110 r18 a zero with its hook. *Changed:* no reading; it led to K07.
2. *Asked:* does 8) use one class m throughout? *Ink:* in p110 r14 and r15 an m stands above a struck smaller letter; r16 has an m written into a blot. *Changed:* nothing.
3. *Asked:* has IV 2) a clause that the second members are sets? *Ink:* p111 r14: a plain A before "Ding b", but before "Dinge des Nachbereichs" only the small article, and "diejenigen Dinge" with a clear gap and no letter; none in r11 or r13. *Changed:* nothing: the lecturer's oversight; supplement 1 removes it, and p108 r09 refers to that improvement.
4. *Asked:* is exclusion of the sorts stated as a formula? *Ink:* pages 108 and 109, whole pages, struck rows included: only typing formulas (p108 r22, p109 r17, r27). *Changed:* 3.3 was made conditional.

## 6. Verdict and what remains open

**Stated without proof**: III is a list of axioms; the consistency is not even stated here. R253 should read `stated, tested only`, like R251, R252 and R254: true in the models above, finite instances computed, no theorems. S45 (R255) should carry the premise of disjoint sorts; its status may stay.

Open: the absolute consistency; whether the audience was told the purpose of III (3.1). The infinite models are argued by hand only.
