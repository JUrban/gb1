# Referee's report: page 28, r04, "then A→(B→A) is dispensable"

**Verdict: stands.** Certainty 97.

## The statement

Rows r01–r04: for the third formula of II one can also take [r03]; then the formula A→(B→A) is dispensable. The page thus asserts the second half of `answer.md` (I 1 follows once the new formula is in). The first half (I 1 does not follow while II 3 stands) is what "then" implies, and what the item asks a model for; the answer says that the page gives neither. The calculus is that of page 22 (with I 4 and IV 3 as corrected in the account), with substitution and detachment.

The statement needs & in r03.1, where the transcription has ∨. I looked at r03 and r18: r03 has a looped & with a stroke to the right, the ∨ of r18 is a small open angle. The change is justified; with ∨ the sentence would be false.

## The steps

* **§1, table.** Typed from the prose, not from the program: all fifteen other formulas always have the value 2, detachment keeps 2, and I 1 is 0 at A=1, B=2. Page 22 allows two forms of V 2; the answer names the one it uses, (A→¬A)→¬A. This condition belongs to the result.
* **"Three values are the least number."** K08 tries only 1 as distinguished value. That suffices: 0 is the same up to renaming; with both distinguished I 1 holds, with none I 2–4 fail.
* **§2, derivation.** I wrote out the seven literal lines. Each is an instance of I 4, II 1 or the new formula, or a detachment.
* **"II 3 comes back from the new formula and I 2–4."** K11 allows II 1 too, but its printed list shows II 1 unused. My own derivation uses only I 2, I 3, I 4 and the new formula.
* **§3, A→A gives I 1.** The outline is short, so I rebuilt it from its three bullets. Every bullet goes through: (A→A)→(C→C); C→(T→C); B→(C→(T→B)); (T→B)→B. My proof has 82 lines; with A→¬¬A and ¬¬A→A for A→A, 102. So with A→¬¬A as V 2, I 1 is indeed dependent. "From V alone by the chain" uses I 4 as well.
* **§5.** The tables test the new list with III and IV, not V; the answer claims no more.
* **Open point.** The independence of I 4 in the new list is rightly left open. The search mentioned there was not kept and cannot be checked; nothing rests on it.

Every step follows; no case is missing.

## The programs

`proof/checks/run_all.py` does not start where it lies: it looks for `tools/` and `units/` inside `proof/` (ModuleNotFoundError), an effect of the copying. With only the root folder changed, 20 of 20 pass.

The table checks run over all assignments. The derivation checks generate lines by unification, then verify each line (instance of an allowed formula, or detachment from two earlier lines); they are derivations, not tautology tests. K20 only compares the transcription; no program tests the ink. I count no check that tests less than claimed.

## My own checks

`checks/run_all.py`, 11 of 11, with my own evaluator, unifier and line checker:

* J01–J03: the table typed from the prose.
* J04–J05: the derivation in literal lines; II 3 without I 1 and II 1.
* J06–J08: §3 rebuilt, with A→A and with A→¬¬A.
* J09: attempt to refute half 2. Of all two- and three-valued tables for → that keep detachment and satisfy I 4 (258, all choices of distinguished values up to renaming), 97 refute I 1. None of them admits an & satisfying II 1 and the new formula.
* J10: six tables satisfy I 2–4 and refute I 1, all three-valued.
* J11: attempt to refute §3. Two of the six satisfy A→A; neither admits & and ∨ with II 1, II 3 and III. No ¬ on the six satisfies A→¬¬A and ¬¬A→A unless A→A holds.

No counterexample. J02 failed in my first run because I expected A=1, B=2 to be the only refuting assignment; A=B=1 refutes I 1 too. The answer does not say otherwise; I corrected the check.
