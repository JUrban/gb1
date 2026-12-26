# Referee's report on R061 (II, III, IV add no formula in → alone)

**Verdict: stands.**

## The statement

It is the page's. Page 24 r05–r11 says that adding II, III, IV makes no further formula built with → alone derivable beyond those from I. The answer proves: F in → alone, derivable from I–IV by substitution and detachment, is derivable from I. Page 23 r18–r20 names exactly these two rules (Einsetzung, Schlußschema).

The axioms are used with two corrections to the transcription. I looked at the photographs of page 22. In r12 the last letter is a B, not a C. The fourth formula of I is (B→C)→((A→B)→(A→C)), as r06 has it. With C the statement would be false.

## The steps

* **0.** Correct. The distribution formula does follow from I 2–I 4 (own derivation, J10). With I 1 it gives the deduction theorem for arbitrary premises, substitution being out of the way after step 1.
* **1.** Standard: substitution commutes with detachment. P is chosen after the substitutions. With a smaller P lemma (d) really fails (J07).
* **2.** T is well defined; no list is empty, since P is not empty. T(X) = X for X in → alone, by induction. Every member ends in a variable of P; for ∨ this is p itself.
* **3.** (a), (b): correct, also for lists of several members. (c): correct. (d): with c₁,…,cₖ as premises, T(X)⇒z gives T(X)⇒p by exchanging premises, likewise for Y, and d_p gives p. The head p of z lies in P, so d_p is in the list.
* **4.** I went through all thirteen axioms. III 3 is (d) with X = B, Y = C, Z = A of his formula; II 3 and IV 3 put lists together.
* **5.** Correct; for the last line T(F) = F.

"Sharper than the page" is also correct. With T(¬X) = T(X)⇒f₀, V 1, (A→Ā)→Ā and A→A̿ become derivable from I, and f₀ does not occur in F.

**A second proof, independent of the translation.** Take as worlds the sets of → formulas closed under derivability from I, ordered by inclusion. A variable holds at a world if it belongs to it; →, &, ∨, ∼ have the usual Kripke clauses. By the deduction theorem a → formula holds at a world exactly if it belongs to it. I–IV hold everywhere and detachment preserves this. So a → formula derivable from I–IV holds at the least world, that is, it is derivable from I.

## The first reader's programs

All 11 checks pass (32 s), but not as delivered in this folder: `proof/checks` looks for `logic.py` in `proof/tools`, which is missing. I ran them unchanged with the folder's `tools/` on the search path.

The judge `check` accepts only instances of the allowed axioms, detachments and declared premises. Every translated derivation goes through it, with no premises allowed and only I as axioms, and its last formula is compared with the original. K03, K05 and K06 are samples, and the answer says so: general lengths rest on the argument. One loose phrase: the 80 formulas of K05 concern group III only, not "every axiom of I–IV". I count no check that tests less than its own line claims.

## My own programs (`checks/run_all.py`, 11 checks, 4 s, no code of the first reader)

* The statement itself: each of the 3238 → formulas in A, B up to 5 arrows, and 3873 in A, B, C up to 4, is either found derivable by a backward search in the calculus of → alone, or refuted in a tree frame where I–IV hold (J01–J03). No counterexample.
* Step 4 with my own translation and search: 15552 formulas (J05).
* Lemma (d) for 471 formulas Z (J06), and its failure when P is too small (J07).
* A forward closure of 4868 instances of I–IV under three rounds of detachment, 6382 theorems: every translation is derivable from I, and so are the 201 theorems in → alone (J08, J09).
* The variant with A∼C fails, and the search refuses Peirce's formula (J11).

My search outputs no derivations; it agrees with the frames in all 7111 cases.
