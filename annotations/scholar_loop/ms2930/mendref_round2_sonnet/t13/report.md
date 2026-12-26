# Referee report: page 16, completeness of the long formula and of Nicod's

**Verdict: stands.** Certainty 90.

## The statement

The item asks whether r19/r22 alone and r17 alone yield a full system, that is, every identical formula (r01–r02: "Ableitung aller identischen Formeln aus einigen"). The answer proves exactly this, with substitution and detachment, and for r17 with Nicod's rule X, X/(Y/Z) / Z (R043; page 17 is not in my folder, I rely on lecture_v3.md). The typed r19+r22 is the formula of R041 (J01). The page photograph agrees with r13's bracket and with the shape of r17 and r19. Łukasiewicz's and Whitehead–Russell's systems are added beyond the item.

## The steps

All are in steps.tsv. None fails.

* 1.1–1.6: redone substitution by substitution (J02). The substitution A:=K, B:=F in 1.2 is legitimate because F contains neither letter. 1.6 is sound with t := K.
* 2.1–2.5: redone using only Nicod's rule (J03). In 2.3 and 2.4 the side condition "P has the form A/(B/C)" is met. 2.5 yields D→D.
* 2.6–2.8: redone (J04, J05). "Exchange" in 2.7 is the swap of 6, not exchange of premises.
* 3: the derivations are only in proofs.txt. All its lines, for all four systems, follow by the rules (J08).
* 4(a), (c), (d): correct.
* 4(b): one point of presentation, not a gap in the proof as handed in. The heading "K, S, N give every identical formula" is **not enough for the stroke**. Under a reading of A/B as true unless it has the form x/x or x/(y/y), K, S, N and the two formulas ¬A→(A/B), ¬B→(A/B) of 2.8 all hold, while (A/B)→(A→¬B) fails (J07). The case "X, Y true, so ¬(X/Y)" needs that third formula. answer.md never states it. The program derives it (derive.py, lemma `st`), and K11 replays it. It can be written into the text in three lines: π(¬B) swapped is ¬¬B/¬B. Rule (i) with W:=A gives (A/B)→(¬¬B/A). Chaining with the swap (¬¬B/A)→(A/¬¬B) gives (A/B)→(A→¬B) (J06). I recommend adding this.

## The first reader's programs

checks/run_all.py: K01–K29 all PASS. The kernel replays every derivation by the rules.

* K02 claims "brackets by stroke length", but compares only letters and strokes with the typed row. The bracketing is entered by hand and only its identity is tested. This is the one check that tests less than it says. The bracketing itself agrees with the photograph.
* K08–K12: the run_v1 line only counts and replays, but `derive.basics` asserts each lemma's statement, so the claim is tested.
* K13–K17 are bounded samples, and say so. K23 and K29 cover small tables only, and say so. K25's refusals largely restate what its own `check` admits.

## My own checks (checks/run_all.py, J01–J10, all PASS)

No code of the first reader is imported. Besides J01–J08 above: J09 builds a Kalmár proof from K, S, N, with its own deduction theorem and lemmas, for all 466 identical formulas in A, B with at most 4 connectives. J10 does the same for the stroke (84 identical formulas, at most 4 strokes), using the facts of J05 and J06 as given formulas. The general claim rests on the induction of section 4, which I find correct.
