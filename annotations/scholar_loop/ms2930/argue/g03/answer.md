# Löwenheim's theorem, pages 98-100

**Verdict: sound with a supplement.** The supplement is a principle of choice for infinitely many triples. The page makes the choice openly ("bestimmte Auswahl", underlined, 98 r18) but names no principle that allows it. One word is a slip of the pen (99 r21). The step from the example to every formula rests on pp. 95-97.

## 1. The claim

The pages here never state the theorem. Page 97 r04 says "Folgerung: Satz von Löwenheim. S. 98"; 98 r08 gives the title, 98 r09 "Betrachtung eines Beispiels". (Page 91 is held back; I cannot say whether it is stated there.)

What is argued, 98 r09-100 r08: *let (x)(y)(z)(Eu)(Ev)𝔄(x,y,z,u,v) be satisfiable, but in no finite domain; then it is satisfiable in the domain of the numbers 1, 2, 3, …* 𝔄 has no quantifiers (not repeated here; the convention of page 92).

The general theorem, for which the example stands: every satisfiable formula of the predicate calculus is satisfiable in a finite or countable domain. It has two senses:

* (a) there is *some* countable model;
* (b) a countable *part of the given domain*, with the given functions, is a model.

The page announces neither; its construction proves (b), hence (a). Section 4 needs the difference.

The restriction "aber nicht in einem endlichen Bereich" (98 r12-r13) is Löwenheim's own form of 1915, a formula valid in every finite domain but not in all, turned to satisfiability (from memory).

## 2. The page's argument

1. Definite functions satisfy the formula in an infinite domain (98 r10-r13). One individual is called "1" (r15-r16).
2. To every triple x,y,z of things an ordered pair u,v is correlated so that 𝔄(x,y,z,u,v) is true: "bestimmte Auswahl" (r17-r18, r14, r16).
3. Number triples are ordered by greatest number, then by the first disagreeing number (r19-r21).
4. The triple 1 1 1 has the pair u₁₁₁, v₁₁₁. Were both 1, the formula would be satisfiable in a one-membered domain. A new thing gets the smallest unused number; say 2 and 3 (99 r03-r11).
5. The triples 1 1 2 to 3 3 3 are treated likewise. At least 4 is needed, else the formula would be satisfiable for three things (r12-r17).
6. If 4 to k have been used, 1 1 4 to k k k follow; again a new number is needed, "weil sonst die Formel k-zählig identisch wäre" (r17-r21).
7. So every number comes to name a thing (r22).
8. Φ₁, Ψ₁, X₁ take on numbers the values of Φ, Ψ, X on the things named; they satisfy the formula (100 r01-r08).

## 3. The complete proof

**From any formula to the example's form.** The dual of p. 96 (97 r01-r02): (x)(Ey)(z)B is replaced by (x)(Ey)A(x,y) & (x)(y)(z)(A(x,y)→B), with A new. In the *same* domain one is satisfiable exactly when the other is: from left to right let A(x,y) have the value of (z)B; the converse is an inference. No choice occurs here. Repeating this gives (x₁)…(x_m)(Ey₁)…(Ey_n)𝔄. That the domain stays the same is not said on the page, and is needed (K06). The normal form is essential, since with a quantifier left in 𝔄 steps 5-6 fail (K03).

**Closing lemma** (behind steps 4-6). If the pairs of all triples from a part E of the domain lie in E, the formula holds on E with the functions restricted: 𝔄 has no quantifiers, so its value depends only on the five things put in.

**Induction.** Let 1..k be the numbers used when the triples up to some greatest number j ≤ k have been treated. Now treat all with greatest number ≤ k; there are finitely many. If no new number were used, {1..k} would be closed and the formula satisfiable for k things, against the assumption. So the numbers used grow at each stage. They always form a stretch 1..k, and different things have different numbers. Hence every number names exactly one thing.

**Last step.** Given k,l,m, their triple comes up at some stage. The things named have a correlated pair, whose members are numbered p,q by then. 𝔄 is true of the five things, so by the definition of Φ₁, Ψ₁, X₁ it is true of k,l,m,p,q. Since k,l,m were arbitrary, the formula holds in the numbers.

**The case left out.** If the formula is satisfiable in a finite domain, there is nothing to prove for "finite or countable". Without identity it is even satisfiable in the numbers: let every further number behave like 1 (the "corresponding theorem" on p. 94; K07).

**Other prefixes.** m and n in place of 3 and 2 change nothing (K01 for the order); if either is 0, a finite domain suffices.

## 4. What the page does not name

* **Choice.** The formula says only that each triple *has* a pair. To correlate one with every triple of an infinite domain at once, as step 2 does, is the axiom of choice. The lecture has no such principle before p. 98; I found the word again only on p. 109, in the set axioms (machine reading, marked doubtful). It was to be had (Zermelo 1904; Skolem 1920 uses it here; from memory).
  * *Less suffices.* One may choose only when a triple comes up, each choice depending on the names given so far: dependent choice.
  * *For sense (b) that much is needed.* Take (x)(Ey)R(x,y). From a countable part that is a model, numbered, one gets by always taking the successor with the smallest number a sequence with R between neighbours. That is dependent choice itself.
  * *For sense (a) no choice is needed.* Give each triple two fresh numbers. For the first N triples there are finitely many distributions of truth values that make 𝔄 true, and at least one exists (read it off the given model; finitely many choices). Each restricts to one for N−1. In the tree of these always take the first branch with extensions of every length; the limit makes 𝔄 true for all triples. This needs neither the excluded finite case nor distinct names. This is Skolem's way of 1922 (from memory), not the page's.
* **Induction** along the stages ("nach und nach", r22) and definition of the naming by recursion: used, not named; harmless.
* **Definite truth values** for quantified formulas in an infinite domain: the lecture has this on p. 88.
* **Equality of things** is used in naming ("neu auftretend"), not in the formula.

## 5. Rounds between argument and ink

1. *Argument:* is the choice on the page, or read into it? *Ink, 98 r18.5-6:* first word: the body of *bestimmt* with a cross-stroke on the long up-stroke. Second: a small s-shaped hook, as in the cuttings of *aus*, *Auswertung*, *Aussage*, joined to a wide open bow that ends in a thick filled loop. The nearest rival, *usw*, has in three cuttings a closed upper ring and no filled loop. No cutting of *Auswahl* exists. *Changed:* nothing in the reading; the choice is the lecturer's own, stressed step, so it is no gap.
2. *Argument:* step 6 needs *erfüllbar*. *Ink, 99 r21.11:* a low wavy start, a small loop, then a tall crossed double stroke: the outline of all cuttings of *identisch*. *Erfüllbar* in 99 r17 has a long descender with a tick at the foot and a hook at the end. *Changed:* nothing; it is a slip of the pen. K04 refutes the sentence as written; the parallel r16-r17 shows what is meant.
3. *Argument:* is the finite case really set aside? *Ink, 98 r10-r13:* a brace opens after "erfüllbar," and brings in "aber nicht in einem endlichen Bereich erfüllbar"; over "Individuenbereich" stands a word beginning with the hook of *unendlich*, not the start of *endlich*. *Changed:* both agree; the restriction is a deliberate insertion.
4. *Argument:* is the reason for the last step somewhere on p. 100? *Ink, rows 01-08 and the struck last line of 99:* no unread words. *Changed:* the reason is left to the audience.

## 6. Checks and what stays open

`checks/run_all.py`: 8 checks, all pass. They cover finite pieces and single steps; the theorem itself rests on the proof above.

R228 keeps its status, "proved on the page with a repair" (the word in 99 r21); its note should say that dependent choice suffices, and that the bare statement needs no choice.

Open: whether page 91 worded the theorem.
