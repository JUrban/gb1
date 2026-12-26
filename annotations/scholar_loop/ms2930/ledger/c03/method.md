**Checked.** Every formula, step and general statement on pages 9-12: 44 lines, 37 PASS, 5 FAIL, 2 not checkable. The script takes formulas from `text.md` by token, so they are tested as read; repaired formulas and split rows (p. 9 r10, r11; p. 10 r17) are typed in the script. General statements (sufficient signs, complementary members, the theorem of p. 12) were run for up to 3 letters; the general reasons are in `proofs.md`.

**FAIL.** Five, each cured by one change which the ink shows. A sixth change, the formula missing from the transcription of p. 10 r09, contradicts nothing and is a PASS. All six were already found by the first reader: they are confirmed here by calculation, not discovered. Two of the five are not purely logical: p. 9 r02 turns on a word, p. 11 r14 on a comparison of letters.

**Where the calculation is silent.** The letter U or A on p. 11: both pass. Words (p. 10 r07, r08, r13, r17; p. 12 r15, r21): no claim depends on them, so the first reader's word proposals are neither repeated nor contradicted.

**Formalisations corrected once.** p. 10 r12 (opening bracket supplied) and r13 (∨ binding more strongly than &, the brackets being left out).

**The checker.** `from_tex` does not know the stroke or unpaired brackets, and it has no function for distribution without simplification; an equivalence test alone passes the wrong reading of p. 10 r12. That function (`distribute`) is in `checks/run_all.py`.

**Next.** Compare the consequent letter of p. 11 with secure U's on later pages.

**Folder.** p. 11 r15-r16 (M) repeat lines of the display in r14 (T); p. 12 r15.1-r15.3 cut one formula into three tokens. `checks/make_ledger.py` rewrites `ledger.tsv`.
