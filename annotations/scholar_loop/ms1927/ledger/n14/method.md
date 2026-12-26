# Method

**Checked.** Every formula on the four pages that is asserted, and every step of the three derivations on 077. Propositional formulas are read by program out of `text.md` and compared with a hand-written form; formulas with quantifiers are written by hand from `text.md`. Three kinds of check: truth values; proofs by detachment alone from his own formulas (`proves` in `run_all.py`, by unification); line-by-line derivations with his axioms and rules, including the variable condition. Finite domains are added as evidence.

**Result.** No claim fails, so no sign had to be decided in the ink and there is no `changes.tsv`. I looked at the four overviews and one sheet only. A PASS does not prove a reading: a different but also valid formula would pass.

**Two false alarms** in the first run, both faults of my program (names of the German letters; the proof builder), recorded at L30 and L44.

**Not checkable.** Two informal statements on 074 (L51, L52).

**No `reading` lines.** The first reader changed, doubted or left open no formula on these pages (words only), and there is no `asked/`.

**Where the checker falls short.** `logic.py` has no proof checking with axioms and rules and no operator besides `all` and `ex`; I wrote both. `follows` treats formulas with arguments as having no letters: `skel` replaces them by letters first.

**For a next reader.** The general normal-form theorem and its criteria are checked on families only (L15–L17). The small sign after 076 r07.1 is unread. The open words 074 r09.6 and 077 r14.1 cannot be decided by calculation.

**Folder.** Nothing wrong that hinders the work. Some rows in `text.md` stand on two lines and out of order (075, 076, 077). `checks/make_ledger.py` writes `ledger.tsv`.
