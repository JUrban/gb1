# Referee's report on R061

**Verdict: stands.** Certainty 96.

## The statement

Page 24, r05–r08 and r11: by adding the formulas II, III, IV no further formulas built with → alone become derivable than from I. The answer proves this: same axioms (page 22, r02–r12), same rules (substitution, detachment), same conclusion. It is the page's statement. I looked at both readings it depends on. In r12 the last letter is a B like the one in the first bracket, not the looped C; the fourth line of I is (B→C)→((A→B)→(A→C)).

## The steps

All steps are in `steps.tsv`. The places I doubted:

* **Step 2, no clause for the bar.** A derivation from I–IV might substitute barred formulas, for which T is not yet defined. This is no gap in the page's statement: the groups I–IV contain no bar, and Bernays himself evaluates them (r20–r26) without a table for it. If one wants barred formulas admitted, put a variable for every outermost barred part throughout the derivation: axioms remain axioms of the same form, detachments remain detachments, F is unchanged. The later clause T(¬X) = T(X)⇒f₀ does the same service.
* **Step 3(d).** The list for X∨Y has only the formulas d_p with p in P. The lemma therefore needs that every member of T(Z) ends in a variable of P. Step 2 says so, and step 1 chose P to make it so. The condition is really used: with p missing from P the lemma fails (J09).
* **Step 3(d), premises.** T(X)⇒p comes from T(X)⇒z only with c₁,…,cₖ as premises. The answer does so. Correct.
* **Step 4** is terse. For II–IV it does not repeat that (a), and for II 3 also (b), is used. Both are proved just before and have no further hypothesis, so nothing is missing.
* **V 1.** f₀ does not follow from T(Y)⇒f₀ and T(X) alone. The answer names the third premise, T(X→Y), gets T(Y) by (b), and removes all three in the right order. Correct.
* **"So I–IV with V 1 and V 2 …"** (beyond the page). The text says only that (a) and (b) carry over to barred formulas. For instances of III with barred parts (c) and (d) are needed too. They carry over word for word: (c) uses only the clause for ∨; for (d), T(¬X) is the one formula T(X)⇒f₀, which ends in f₀, and f₀ was added to P. One sentence would make this explicit. I count it as an ellipsis, not a gap, since the section's own definitions give it, and it does not touch R061.

## The first reader's programs

12 of 12 pass (34 s). The judge `check()` accepts only instances of allowed axioms and detachments, compares formulas literally, and allows no premises unless they are named. K03–K05 and K12 compare the conclusions with T of the axiom and judge every derivation; K06–K08 compare the final formula with the original one. Samples are called samples. I found no check that tests less than `answer.md` says. K10 uses both forms of V 2 at once; harmless, as the second follows from I, V 1 and the first.

## My own programs

`checks/run_all.py`, written without the first reader's code; 12 of 12 pass.

* J01–J03, the statement itself: every formula in → with A, B up to 5 arrows (3238) and with A, B, C up to 4 arrows (3873) is either derived from I, the derivation written out and judged, or refuted in a finite algebra in which I–IV, V 1 and V 2 hold. No formula is left over.
* J04–J05: forward search from instances of I–IV (then with V 1, V 2 and barred parts); every → formula that falls out is derivable from I. J06, control: with A∼C in r12 the same search finds A→B (A→A was supplied to it).
* J07–J08: step 4 tested by an independent decision procedure, J08 with barred parts, the case the text leaves unsaid.
* J09–J11: lemma (d) and the V steps from exactly the premises named, with controls that fail when one is dropped.
* J12: the translation of V 3 and Peirce's formula are not derivable from I.
