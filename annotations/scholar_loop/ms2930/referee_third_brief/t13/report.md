# Referee's report: page 16, the long formula and Nicod's as full systems

**Verdict: stands, with a gap, at 4(a), which I close below.** The result is right.

## The statement

I compared the formulas with the photograph of the page: r12–r14 (with the bracket of r13), r17, r18–r22 are the formulas used. The rules are substitution and detachment, for Nicod his own rule as R043 gives it. The statement proved is the one the item asks about: each formula alone yields every identical formula in its signs. The page itself only lists the formulas; `answer.md` says so.

## The steps

**Section 1.** All six steps are right; I rebuilt them from the text (J03). One loose word in 1.6: "A→t [is a case] of K" is not so for every theorem t. K gives t→(A→t), and t is detached.

**Section 2.** Steps 1–8 are right; I rebuilt them from the text (J04). In step 4 the last Σ belongs to the longer P, not to A/(B/C). Harmless.

**Section 3.** Only a list of stations; the derivations are the program's. I read `proofs.txt` with my own parser and rules, and every line follows (J02).

**4(a), the gap.** The deduction theorem is claimed "by induction on the length of the derivation, from K and S". The answer has fixed its rules at the head: substitution and detachment, and for Nicod the detachment X, X/(Y/Z) : Z. For these rules the induction has two cases that K and S do not give.

* *Substitution.* From the hypothesis A the rule gives B, but A→B is not identical, so it is not derivable (J09). As worded, 4(a) is false.
* *Nicod's rule with Y other than Z.* Under a hypothesis H one needs, from H→X and H→(X/(Y/Z)), H→Z. S gives this only for X/(Z/Z). K, S and N together do not give (A/(B/C))→(A→C). To see it, treat as a free letter every stroke that is neither X/X nor X/(Z/Z): all theorems of K, S, N stay true, this implication does not (J10).

The result rests on 4(a), since (d) removes the letters by it.

*Closing it.* Call a derivation from hypotheses *plain* if its lines are hypotheses, theorems of the system, or come by detachment from X and X→Y (in the stroke X/(Y/Y)). For plain derivations the induction runs: the hypothesis H itself by H→H; a theorem or another hypothesis by K; a detachment by S. The derivations in (c) are plain: they use the letters, barred or not, substituted cases of the theorems in (b) and of X→¬¬X, and detachment of implications. The deduction theorem turns a plain derivation into a plain one, so (d) can remove one letter after another. The programs of the first reader work in just this way: substitution is made in theorems only, and `lam` treats only implications. Only the condition is missing from the text. (In Nicod's system the missing implication is also derivable, J11.)

**4(b)–(d)** are otherwise right. The heading "K, S, N give every identical formula" is short: for the stroke K, S, N alone do not suffice (J10). (b) covers this, because its lemmas are derived in each system from that system's own formulas.

## The programs of the first reader

All 20 checks pass. I read them: theorems arise only from axioms, substitution and detachment, and are replayed by separate code; the completeness runs go through all formulas of the sizes named. I found none that tests less than claimed. `run_all.py` does not re-read `proofs.txt`; my J02 does.

## My own checks (11, all pass)

None uses the first reader's code; J02 reads his listing. J01: the formulas are identical. J02: the listing. J03, J04: sections 1 and 2 rebuilt. J05, J06: the lemmas of 4(b) derived anew in both systems; for Nicod, K, S, N are taken over from the listing checked in J02. J07, J08: the statement itself, in the letters A, B, C: a proof is built for each of the 216 identical formulas with at most 3 connectives (long formula), and for each of the 222 with at most 4 strokes (Nicod). J09–J11: the gap in 4(a) and its closing.
