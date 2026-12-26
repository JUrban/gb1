# Method

Every formula of pages 80–83 of which something is asserted was checked, 40 of 42 claims by program. The two others are statements about all derivations.

**Unread formulas.** All four were read in the ink. The calculation left one candidate for two of them (page 83 r02 and r18) and a family for two (page 81 r09, page 83 r06). I saw the page overviews before I ran the candidate computations, so the order the note asks for was not strictly kept: the program confirms these readings and is not blind to them.

**The one failure**, page 81 r14, is in the transcription, not on the paper. Two signs differ from the ink, and neither change alone repairs the axiom.

**Words.** Five number words and names of laws that stood with a question mark are fixed by the calculation. They are in the changes files with the question mark removed, although the word itself is unchanged.

**Limits.** "No countermodel up to n" is evidence only. The derivation of transitivity was checked as a proof (ground instances). The geometric axioms were tested in three finite planes. The existence of the sum was tested on instances.

The checker has no expansion of quantifiers over a finite domain; `checks/run_all.py` has one (`expand`), for any k, and an abbreviation to indexed variables (`short`).

**In the folder.** `first/`, `lecture/` and `asked/` are missing, as the task allows. The formula at the end of page 83 r07 is plain in the ink but has no token in `text.md`, not even ¤ (L32). In page 81 r11–r12 token numbers stand inside a formula. Struck beginnings left of page 83 r16 and r17 are not in the text.

**Next.** The general statement of page 84 (derivable formulas are k-fold identical), and its counterexamples, with `expand`.
