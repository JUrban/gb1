# Referee's report: the two definitions of infinity (120 r09–r15, 124 r09–r23)

**Verdict: stands, with a gap** (section 5, second model: the reason given for "pairwise disjoint" does not give it). The gap is closed below.

## The statement

It is the page's. I compared both photographs. D1 is 120 r10–r12 and 124 r10; Ord is irreflexive and transitive (124 r01). D2 is 124 r12–r13; Umkeind is Eind both ways (123 r16). D2W is 120 r14–r15 and 124 r17: the ink of 120 r14 has (x)(y)(u)(v) and the three members of W, not transitivity as `text.md` still prints. So "no repair of the paper" is right.

What the pages assert is that W may stand in place of Umkeind and that D2 leads to D1 (footnote). Sections 1 and 2 prove this. Sections 4 and 5 (choice, models without choice) go beyond the page; they answer the item, and the answer does not ascribe them to Bernays.

## The gap

Section 5, "D1, but not D2W": L₀ = E, Lₙ₊₁ = the J-successors of Lₙ, "pairwise disjoint because on N never K(x,x) (section 2, 5)".

The claim is true, but it does not follow from that. Take the numbers with n → n+1 and n → n+2. Every thing has a successor, 0 has no predecessor and is in no chain, and K(x,x) never holds. Yet L₁ = {1,2} and L₂ = {2,3,4} meet (J07). W fails there, and W is what the reason leaves out.

**Closing it, with what section 2 has.** By step 2, J(x,u) & J(y,u) → x≡y, and J does not change under ≡. So every Lₙ is closed under ≡ (E too: things with the same predecessors have none together). Let u be in Lₘ and Lₙ, m < n. If m > 0, u has a J-predecessor w in Lₘ₋₁ and one w′ in Lₙ₋₁; then w≡w′, so w′ is in Lₘ₋₁ and Lₙ₋₁. After m such steps something in E lies in Lₙ₋ₘ, so has a J-predecessor and hence a Y-predecessor: contradiction. J04 confirms the mended lemma on all relations with W on 1–5 things. The rest of the paragraph then holds: no Lₙ is empty (E is not, and Y is total), each has the support F, and there are only 2|F|+1 cells.

## The other steps

* **Sections 1, 3, 4, 6**: right.
* **Section 2, 1–6**: right. In 5, w≡u gives J(x,x) by invariance; K(u,w) gives K(x,w), then K(x,x), since K too does not change under ≡ (from 2 and 3). In 6, "anything in E" needs that E is not empty: the third clause of D2W, in force but not named. Not a gap. A slip of wording: the chain of p. 125 contains its starting thing, K begins with the successors.
* **Section 5, first model**: right. That F is not empty follows from the sentence before.
* **Section 5, third model**: right. If f(x) lay in another pair outside F, exchanging that pair would move f(x) and not x.
* **Transfer to sets without atoms** (Jech–Sochor): cited, standard.

## The programs

All 14 pass. K02 is a real derivation: 27 steps, each from named premises, the predicates put for Z visible. K12–K14 are labelled as finite parts, K04 as a control.

Two test less than their labels say: K10 ("the constructed order") and K11 (the chain order and the completed one) decide formulas typed in by hand; nothing compares them with the construction of section 2. J08 does so for the two final orders below 40, and they agree. No program touches the disjointness of the levels.

## My own programs

`checks/run_all.py`: 11 checks, 11 pass, no code of the first reader.

* J01–J05: the statement and the steps of sections 1–3 on small relations (with W: 25226 on 1–5 things).
* J06: each clause of D2W is needed to exclude finite models.
* J07: the counterexample to the inference. J08: the orders of section 6.
* J09–J11: the three models, with up to 2 fixed atoms, up to 1, and one fixed pair of three.

No counterexample to the statement was found. Sections 4 and 5 in general rest on argument, followed by hand.
