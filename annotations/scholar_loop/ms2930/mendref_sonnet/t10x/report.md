# Referee report: R061

**Verdict: stands, with a gap.** The gap is only in the added remark "Sharper than the page". The proof of the page's statement is complete.

## The statement

Page 24, r05–r11: adding II, III, IV makes no further formula built with implication alone derivable than from I. The answer proves exactly this, for the calculus of the lecture (axiom groups of page 22, substitution and Schlußschema, pages 17 and 23). I looked at both page images: group I's fourth line reads (B→C)→((A→B)→(A→C)), and r12 ends in A∼B. Both readings the proof assumes are in the ink. So the statement is the page's.

## The steps

- **0.** The distribution formula does come from I 2, I 3, I 4 (checked by principal type). With I 1 this gives the deduction theorem.
- **1, 2.** Standard. Every member of T(X) ends in a variable of P, and pure formulas are unchanged.
- **3(a)–(c).** Follow as stated, also under further premises.
- **3(d)**, the delicate one. z is c₁,…,cₖ⇒p with p in P, so d_p is literally a member of T(X∨Y) and nothing is substituted in it. T(X)⇒z and T(Y)⇒z are literally members of T(X→Z) and T(Y→Z). Discharging T(X) leaves the cᵢ in place, even if the two overlap. It follows.
- **4.** All thirteen axioms of I–IV are covered. The II and IV cases use (a) implicitly, which is harmless.
- **5.** Correct; for the last line T(F) = {F}.

## The gap

"V 1 and V 2, in both forms, are also translated into formulas derivable from I (K04, K07)" is a claim about all instances, supported only by samples. The general construction is in `conserv.py`, but `answer.md` gives no argument. It closes at once. Read ¬X as X→f₀, so (a) and (b) apply to it.

- V 1: from X→Y, ¬Y, X get Y by (b), then f₀; apply (a) three times.
- V 2: from X→¬X and X get ¬X, then with X again f₀; apply (a).
- X→¬¬X: X and ¬X give f₀; apply (a) twice.

With f₀ in P, step 3(d) is unaffected. The remark is therefore true.

## The first reader's programs

`run_all.py` gives 15 of 15 (47 s). The judge in `conserv.py` accepts only axiom instances, detachment and named premises. The checks are samples where they concern all formulas, and do not say otherwise. None tests less than it says. Two small points: K10 also allows the second form of V 2 although its line says "V1, V2, V3"; part of K14 concerns an earlier argument that is no longer in `answer.md`.

## My own checks (`checks/run_all.py`, 8 of 8, 30 s)

None of the first reader's code is used.

- 7111 pure formulas (A, B to 5 arrows; A, B, C to 4): each has a proof from I or fails in a Kripke frame that keeps I–IV. No exception.
- The translation written anew: 651 members of translated instances of I–IV and 90 of V 1, V 2 are derivable.
- All 2318 formulas in A, B with up to 3 of →, &, ∨: for the 534 derivable ones, all of T is derivable.
- Lemma (d) on 400 random premise lists, and its failure when p is outside P.
- V 3 and Peirce's formula fail; the reading A∼C would give A→C.
