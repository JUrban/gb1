# Bernays • from reading a passage to testing a prediction

For the worker on JUrban/gb1. Tested on b2d1714eba82a0d89f19415f682a8b732833a0de. Python 3.10+ and the standard library. Run with assertions enabled. No downloads, model calls, repository changes or copies of manuscript images in this kit. Use a fresh output directory outside the checkout.

## First use

Read Review.md for the historical evidence, the argument and the predictions. Keep it and every organizer file away from the unaided visual reader. Row 40.06 is the fastest meaningful check. Before showing the prediction, ask a fresh reader to write out every subscript of the four sequents plus the directions of the arrows, and indicate any extra signs or illegible fractions. Check the original photograph if a fraction is clipped. Record a failure as carefully as a hit.

From this directory, set GB to the local path of the project and OUT to a fresh directory name. For example, in bash

```bash
GB=/path/to/gb1
OUT=/tmp/bernays-hertz-run
mkdir "$OUT"
python3 dyadic.py
python3 transfer.py
python3 order.py
python3 audit.py "$GB" "$OUT"
python3 parallels.py "$GB" "$OUT"
```

The five programs run on the public data. The combined stdout is supplied in results.txt. The TSV files are already generated. Use the same commit to compare exact results.

* dyadic.py checks the prefix and dyadic examples and tests competing choices of extra antecedents. The 1,440 count masks the first extra antecedent too. Fixing the first known pair leaves 720. The three surviving strings differ in the 3/8 rule. See Review.md for the infinite argument. predictions.md is the initial conjecture written before reading the Hertz 1929 scan. Its final priority was revised after the program found three survivors.
* transfer.py enumerates the models in §4 and truth values in §5 and checks the derivation on p. 44 and the interpretation on p. 121. order.py checks the p. 86–87 induction for small sizes. These small scripts encode formulas by hand from the public notes. They have no optical input.
* audit.py uses the public score archives in reports. The test pages contribute only aggregate checks. The disagreements table uses folds 0–2. The column stages records whether the specific span at the given normalized reference offset occurs in A1, text-strict and image-strict. The stages are correlated. The final bit is always 1. The raw columns preserve the archived strings. For matching, words and digits are lowercased and separated, the formula placeholder is retained, and punctuation ignored. An edit run ends at the next exact match. Other-page columns give up to five places where the phrase occurs in the working edition, excluding the fixed test set. Shorter columns try removal of one common ending. Suggestions require inspection.
* parallels.py finds repeated argument patterns in the diplomatic rows and alignment comments outside the six test pages. It takes sequences of 3 to 12 simple atoms across at most five row numbers, allowing consistent renaming. At least one relation must have two or more arguments. One longest match is retained per pair of pages. It is a suggestion list and can match declarations, deleted ink, numerals and unrelated clauses. See the 83/120 control. The supplied tables draw on the working transcription and should stay out of any blind evaluation.

## Optional first-look packets with local data

```bash
python3 packets.py "$GB" "$OUT/proof" proof
python3 packets.py "$GB" "$OUT/transfer" transfer
python3 packets.py "$GB" "$OUT/order" order
```

The proof set has 27 rows, the transfer set 28 and the order set 27. Run just one to start. Supply a different --seed integer for a repeat in a new directory. Use --plan on a public checkout to produce only the randomized organizer key. The image mode needs data/linecrops/pNNN/lLL.jpg or data/lines/pNNN/lLL.png. It stops before writing if a requested row file is absent. It copies image bytes without changing embedded metadata. Give only the reader subdirectory to the first reader, isolated from other files. The PRIVATE-key.tsv belongs to the organizer. Images can include contextual clues. Treat these as qualitative investigations.

After freezing the anonymous observations, consult full pages for split and interlinear material. For the proof set in particular use 39.01–12 as a continuous passage, the whole fraction block on 40.02–08 and the spatial order 40.10,09,13,12,14. The other sets include contrasts and distractors. In the order set, 87.08 is the detached negation bars of 87.09, so inspect the two together on the page before adjudication. Some gallery forms and questions were studied previously. Record whether correct answers were already suggested by the project's machine reading or line aligner.

Keep an output record for each disputed span with the image ID, first observation, candidates including other and unknown, precise mark that discriminates them, comparison images, prediction before revealing the target, mathematical check, final visual reading, normalized reading, editorial note, and reviewer. Leave a field open when evidence is insufficient. Do not copy conjectures to the reference.
