**Checked.** All formulas of the four pages by truth tables; all "suffices", "derivable", "provable" claims by derivations, run through a small kernel (`checks/kernel.py`: condensed detachment, premises removed by K and S). Sufficiency of S I, S II, S III, the →-system and I–V is proved by induction, the step lemmas being derived by machine; not only sampled. Independence by stored tables (`tables.txt`), found by search. `find_*.py`, `dump_s1.py` are those searches; `run_all.py` does not need them and takes two seconds.

**Only evidence.** L35 (II–IV add nothing) and the general half of L32: up to four arrows, two variables.

**Not checkable.** The remark page 21 r09–r12; definitions on page 23.

**Main new result.** L22: "only one dependence" on page 22 is false; I 3 also follows from the rest. Both derivations are written out line by line and rechecked with `logic.py`. Earlier readers tested independence only against preceding groups and took the count as true. The ink shows what is transcribed.

**Checker.** `logic.py` has no derivation search or proof checker beyond single steps; I added them. Its tables need a connective table for every sign.

**Next reader.** (1) With A→¬¬A as V 2: is I 1 independent of all the rest? No table with three values, nor with four and one distinguished; larger searches timed out. (2) Pages 26–30: does any later remark rely on the count of dependences, or correct it? (3) A machine-checked general proof for L35.

**Folder.** Nothing missing. The last line of page 23 is not in `text.md` (only the fragment r23); L32 needs it. L28 uses the ink's bracket count as I read it, with the transcription's count computed. Ink: five row photographs, three more for comparison, the four overviews.
