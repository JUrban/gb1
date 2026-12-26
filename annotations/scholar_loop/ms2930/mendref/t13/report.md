# Referee's report: page 16, completeness of the long formula and of Nicod's

**Verdict: stands.** Certainty 93.

## The statement

Page 16 r01–r02 sets the problem of deriving all identical formulas from a few, and lists systems for it. The item asks whether the long formula (r19, r22), and Nicod's (r17), each suffice. That is what `answer.md` proves, and it says rightly that the page itself does not assert it. I compared the formulas with the photograph: the brackets of the long formula, the stroke lengths in r17 and the bracket in r13 are as used. The rules are substitution and detachment. For Nicod it is his own rule (R043: from X and X/(Y/Z) infer Z). That rule is not on page 16, and the answer says where it takes it from.

## The steps

`steps.tsv` has every step. All claims are true and all follow. The places where I stopped:

* **1.2, 1.4, 1.6.** The substitutions are simultaneous; F has no A, B, T or U, so nothing clashes.
* **2.4, a slip of notation.** The result is written ((Σ₁/π(D₁))/π(D))/(Σ/π(D)). Here Σ must be the Σ of the *new* P, that is with A:=A/(B/C) and B:=Σ₁. With the letters of the abbreviation the line is not even identical (J04). "In 3 take P:=…" gives the right one, and step 5 drops this member, whatever it is. Hence no gap; one should write Σ′.
* **2.6, brief.** "With it the chain rule, and X→Z and X→Y." These follow from (i), 5 and the swap:
  * X→Y: (i) with W:=¬Y gives (¬Y/Y)→(X/¬Y); ¬Y/Y is π(Y) swapped.
  * X→Z: (i) on (Z/Y)→(Y/Z) with W:=X gives (X/(Y/Z))→((Z/Y)/X). Detach, swap: X/(Z/Y). Then as before.
  * Chain rule: (i) on X→Y with W:=¬Z gives (¬Z/Y)→(X/¬Z); ¬Z/Y is Y→Z swapped.
* **2.7, "exchange".** It must mean the swap of 6, not the exchange of premises named in section 3. From (A→B)→((¬C/B)→(A→C)) one passes to B/¬C, which is B→C, by the swap theorem, (i) and the chain rule. All are available.
* **3.** The text only names the intermediate formulas. The lines are in `proofs.txt`, and I decided them independently.
* **4(a).** The sense of "derivation from premises" excludes substitution in premises and the general form of Nicod's rule. The three cases then are all cases, and each follows from K and S. With no premises left the last member is a theorem.
* **4(b)–(d).** The four cases of the connective are derived in the signs of each system, so the result does hold for the stroke itself and for ∨ with the bar. The induction and the removal of letters are sound.

## The programs of the first reader

All 26 checks pass. They test what they say. The kernel makes theorems only by axiom, substitution and rule, and `replay` decides the lines anew. K13–K17 are complete for two letters and the stated size. K23–K24 are finite tables and random samples, and are called so. In K25 the refusal of substitution cannot fail, since the checker knows no such reason; it illustrates the definition and carries nothing. `verdict.tsv` still gives 20 checks, the number before K21–K26 were added.

## My own program

`checks/run_all.py`, 11 checks, all pass, with nothing imported from the first reader:

* J02, J03, J05: steps 1.1–1.6 and 2.1–2.8 redone in their order in a kernel of my own.
* J04: the two readings of Σ in 2.4.
* J06: `proofs.txt` read as data and all 505 lines decided by my reader, against axioms I typed myself.
* J07, J08: my own deduction theorem and Kalmár procedure prove every identical formula in three letters with at most 3 connectives (long formula, 216) or 4 strokes (Nicod, 222), and some longer ones, Nicod's axiom among them.
* J09: the procedure refuses the 30 non-identical formulas in two letters with at most 2 connectives.
* J10, J11: attempt to refute. Among all two- and three-valued tables, those that keep rule and axiom (35 for Nicod, 265 for the long formula) also satisfy K, S, N, the double negations, Peirce's formula and others.

The general statement for all formulas rests on the induction of section 4, which I checked by reading.
