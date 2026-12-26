# Referee's report: replacement of parts, contexts of any depth (R150, R168)

**Verdict: stands, with a gap.** The theorem is right. Cases 7 and 8 use more than "the rules of p. 63", which the statement names. Pp. 62 and 66 close the gap.

## The statement

It is the page's, with declared additions.

* P. 71 r06-r08 (overview seen) says: if 𝔄 occurs in 𝔖 "als Bestandteil im Sinne des Aussagenkalküls" and 𝔗 comes by putting 𝔅 for it, 𝔖 is transformable into 𝔗. R09-r11 give &, ∨, ¬; r13-r14 give (x) for 𝔄(a), 𝔅(a).
* The theorem contains both parts and iterates them. It adds →, ~, (Ex), mixed contexts, and replacement at only some places.
* "𝔄 ~ 𝔅 derivable" is not written in r05-r09. Without it the sentence is false; r02 and r13 supply it. The answer declares this.

## The steps

* **0-6: correct.** Case 1 needs simultaneous insertion of free letters; p. 63 r13 gives it one letter at a time by way of new letters.
* **7, the calculus: gap.** "The schema gives (x)F₁(x)→(x)G₁(x)" is used for every bound letter. P. 63 r07-r09 has only x. P. 66 r09-r10 sets out to remove this special role of a and x.
  * Read to the letter, p. 63 does not suffice. Treat every (y)F as an unanalysed atom, true unless F begins with a double negation. The initial formulas, the schemata, detachment and insertion for free letters keep their validity, and Q(a) ~ ¬¬Q(a) holds. But (y)Q(y) ~ (y)¬¬Q(y) fails (J06). Ledger line L55 (c16) had noted the missing renaming; the answer uses renaming only for condition 2.
  * *Closed:* p. 62 (end), with p. 66 r15-r25, proves that both schemata hold for any free and any bound letter. P. 66 r13-r14 gives (y)A(y)→A(b) by renaming, a rule of p. 59. Their conditions (the free letter only at the argument places, the bound letter not in the formula) are those shown in case 7. The statement should read "by the rules of p. 63 with renaming (pp. 59, 62, 66)".
* **7, a reason that does not carry.** "x is not in G₁(a), because a was put for x throughout K₁(x)" does not follow. For K = (x)H(x), 𝔅(a) = (Ex)R(x,a), a is put throughout, and x still stands in G₁(a) (J09). What gives it is the hypothesis that K[𝔅] is a formula, by p. 63 r21. The answer has this condition (its number 2) but does not cite it here.
* **8:** as 7, with the same two remarks.
* **Propositional remark** and **conditions 1-3:** correct.

## The first reader's programs

All 16 checks pass. The derivation checker is sound as far as I read it, and it refused seven wrong uses I gave it (J11). It accepts the schemata for every bound letter without saying so.

Two checks test less than they seem to:

* **K02** cannot fail: it compares a table entry with itself once the inputs are equal.
* **K03** cannot fail: the "four functions" are all pairs of truth values.

What they illustrate is trivially true. K04-K11 test what is claimed.

## My own checks

My program (`checks/run_all.py`) prints 11 lines, all PASS. It builds two implications at every node, unlike the first reader's.

* **Statement, by valuations and models:** all 31,476 propositional contexts with at most 3 signs; all 707 quantified contexts with at most 2 signs, in all structures of 1 and 2 things; 250 random deeper ones in every fifth structure. No counterexample.
* **Statement, by derivation:** all 27,820 contexts with at most 3 signs (bound letters x, y) and 803 random ones to depth 5, with a two-place H and a parameter.
* **Gap:** J06 and J07 show it. In J08 the derivations go through with the letter x alone plus renaming: all contexts with at most 3 signs that have a quantifier, and 300 random ones.
* **Lemma of case 7:** x is not in F₁(a), G₁(a) when K[𝔄], K[𝔅] are formulas, for 10,048 contexts (J10).

J06 samples the schemata; that the reading keeps them in general is my argument by hand.
