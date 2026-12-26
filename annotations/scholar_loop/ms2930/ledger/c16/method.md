# Method

**Checked.** The propositional claims of page 65 are taken from `text.md` by program and decided by truth tables. For the predicate rules I wrote a small syntax checker (`checks/claims.py`): formulas with a marked argument place, formula concept of 63 r21, substitution, renaming. The theorem of page 66 is run step by step, sign for sign, on 300 random pairs; soundness is tested in all structures of 1 and 2 things. That is evidence, not proof; countermodels are refutations.

**Verdicts.** In lines of kind `reading` PASS or FAIL is that of the proposal. The claim line before it shows the standing text. A proposal is `allowed` where the standing text does not fail (66 r06, 67 r18); such places are not in `changes.tsv`, though the ink shows both proposals clearly. L56 (67 r01) is a mismatch of kinds, set by hand, not a computed countermodel. L49 is a FAIL that confirms his own cancellation.

**Where the checker fell short.** `logic.py` has no substitution of individual variables, no renaming, no test for bound letters, and no formula variables with arguments; `from_tex` reads propositional formulas only and calls \frA `fA`.

**Not independent.** I had the first reader's decisions before me when I formalised and when I looked at the ink; I saw nothing they had not proposed except the conclusion of 63 r05, which its argument.md already names.

**Next reader.** Compute the renaming of page 59 and page 62's exchange formulas together with page 66. Prove the theorem of page 66 by induction on formulas instead of sampling. Page 64 would settle whether renaming was in the survey.

**Folder.** Row division on page 65 (r17-r20) mixes points 5), 6) and II; the text of an insertion stands in the wrong row. Otherwise nothing wrong.
