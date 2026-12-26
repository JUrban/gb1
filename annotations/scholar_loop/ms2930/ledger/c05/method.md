# Method

**Checked.** All formulas of the derivations are read by program from `text.md`, so the checks test the page as it stands; steps are compared sign for sign. Whole derivations were rerun with actual expressions. The conditions on variables were tested by countermodels. For page 20 a program builds real derivations from the list and seven laws.

**Meaning of FAIL.** Of the seven, two (L17, L31) are places where no formula had been read; three (L03, L05, L07) are transcribed readings that the ink corrects; L22 is a letter used twice; L50 a struck-out trial. A `reading` line judges the text as it stands; the note says what became of the proposal.

**Formalisations corrected once:** L23, L45 (my examples were badly chosen; see the notes).

**Not checkable:** a question (L02), an unfinished struck-out formula (L27), a doubled sign (L32). L01, L09 and L59 are samples; the general proofs are in `proofs.md`.

**The checker** has no derivations and no stroke; `from_tex` was not used, since German letters and braces needed a converter of my own (`checks/base.py`). The choice of the seven laws is mine: the page only names them.

**A next reader should compute:** whether the long formula of page 16 is the G of page 19 for a suitable F, and what follows from it; whether the list of page 20 has superfluous members (independence, not only non-use, L60).

**Folder.** `asked/page017.tsv` agrees with the first reader at both places. L07 repeats a doubt already on record, hence it is not in `page017/changes.tsv`. `lecture.md` overstates the one-axiom result (L61). The gallery now has no cutting of "darunter", and only one each of "darin" and "dabei".

`checks/run_all.py ledger` also rewrites `ledger.tsv`. The run takes about a second.
