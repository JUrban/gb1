# Bernays reader investigation kit

Tested with the public checkout JUrban/gb1 at b6b440c90fe40f1b7e35a43ed42fad598a64e538. No model calls, uploads or edits to the project. Python 3.10+ and NumPy suffice. Run without Python -O, as the tests and proof checks use assertions.

## Suggested first hour

Read Review.md. Keep the primary-source findings and predictions.md away from the first visual reader. Do not mix the qualitative source investigation and the quantitative trial. The latter excludes the focus pages, old dev pages and fixed test pages.

### 1. Check the passages on the original handwriting

From the checkout on the worker, set KIT to the extracted folder. The worker needs its private data/pages/pNNN.png and data/linecrops/pNNN/lLL.jpg or data/lines/pNNN/lLL.png. The full pages are essential for insertions. The selected rows can be broad or include several columns.

```bash
KIT=/absolute/path/to/bernays-investigation
OUT=$(mktemp -d)
echo "$OUT"
python "$KIT/desk.py" focus . "$OUT/focus"
```

Only give the first visual reader focus/rows. The shuffled filenames do not reveal page or row. The photographs themselves may have contextual clues. Collect any unaided readings, common beginnings or endings, repeated marks, ambiguous joins and possible signs outside the baseline. Ask the reader to cluster similar outlines before naming words. The evaluator alone sees PRIVATE.json. Then inspect the wider context in focus/pages. Finally present the proposed alternatives, in randomized order with an open alternative. Record exact bounding boxes and tell apart what is visible, what is inferred and what remains unresolved. Compare with the prewritten predictions and source references. For stronger controls, have a different person choose additional lookalike distractors. Never use these selected cases to estimate deployment accuracy.

### 2. Compare two ways of rereading

```bash
python "$KIT/desk.py" make . "$OUT/study" --images
```

Omit --images for a public text-only dry run. The default 60 targets are ten from each of two strata in each published Opus fold, seed 1730. One stratum has exact whole-row agreement among the first, strict and best readings. The other has a difference. Eligibility requires four letter tokens in the best output and some scored context within three lines on the page. Sampling favours page spread. No target is selected for its error. A case's context entries are relative offsets, drawn only from scored Opus-best rows and sometimes discontinuous. Absence of an offset tells you nothing about what Bernays wrote. This deliberately enriched sample cannot estimate whole-manuscript WER.

Use one fresh context per case and condition. Do not allow project access or show a batch containing another target's neighbours to the same reader. Never expose the output root, PRIVATE.json, the review, source TeX, public edition or archive to a reader. Use readers without prior participation in these cases. No outside services are called by this program.

**Arm A, conventional reread.** Show previous/Cxxx.json, context/Cxxx.json, eyes/Cxxx and page/Cxxx. Ask for the best full row after reviewing the evidence. Permit two inspections or consultations with a fixed token and time budget.

**Arm B, independent proposal and test.** Split the same budget as follows.

1. With context/Cxxx.json alone and offset 0 hidden, state the mathematical or grammatical role of the missing row. Record one plausible phrase, one serious rival, and an observation that could distinguish them. Abstention is fine.
2. Independently show eyes/Cxxx to a visual reader who has seen no guesses. Record partial forms, row layout, possible formula boundaries and areas where the sign is unclear.
3. Give a judge both records, previous/Cxxx.json and the row and page images. Use the same resources as Arm A. Look for the distinguishing observation before accepting a new proposal. Allow a new spelling, an insertion, split, join or preserved old reading. Record any counterevidence. Keep contextual readings marked.

Both arms start from the same existing hypotheses and see the same eventual evidence. These packets use the public archive, which lacks the full raw trace. If available, provide identical raw A1 text to both arms at the final decision, using the worker's verified blind outputs. Do not show the raw trace to either independent observer before they save their first responses. Record the change in protocol. If retrieval is added, share the same fold-restricted source menu and budget with both arms. Never use other folds' prediction files as if they were fresh unlabelled pages.

For each arm fill template.json. Use the project's normalized lowercase, single spaces, ss for ß, ¤ for formula regions. The comparator uses whitespace tokens as given. Retain the previous best for abstentions. For a change, support must be visual, layout, context or mixed, with an observation. The test field holds the previously chosen distinction. An alternative may be kept even when the incumbent wins. Save separate files for each arm. Score after all responses are frozen.

```bash
python "$KIT/desk.py" score "$OUT/study/PRIVATE.json" "$OUT/A.json" "$OUT/a-score.json"
python "$KIT/desk.py" score "$OUT/study/PRIVATE.json" "$OUT/B.json" "$OUT/b-score.json"
```

Compare total reader edits, paired per case, separately for both strata. Lower delta is better. Inspect every improvement and loss. Report novel_right against novel, where novelty means a spelling absent from the three displayed whole rows. These are normalized letter-token counts with a one-to-one edit alignment. Novelty says nothing about the unseen full beam. Preserve per-case IDs and evidence types. For a rigorous follow-up freeze the protocol and run on fresh material before inspecting it.

## Public evidence and reproducibility

```bash
python "$KIT/checks.py" .
python "$KIT/analyze.py" . "$OUT/metrics.json"
python "$KIT/composition.py" . > "$OUT/composition.json"
python "$KIT/audit.py" . > "$OUT/replay.txt"
python "$KIT/frege.py" > "$OUT/frege-proof.txt"
python "$KIT/hertz_check.py" > "$OUT/proof.txt"
```

* The core scores, bootstrap intervals and coverage are in metrics.json. Entries under errors give raw word edits followed by letter-only edits. Intervals use page chunks in config/folds.json sampled within folds. The independent-reader treatments in the kit have not been run on the private photographs.
* composition.json reproduces the worker's reference-position frequency counts by rebuilding the aligned text, applying the project's typo table to training text and using correct.py's own alignment. It also reproduces the five-link oracle check on p. 9. The baseline outputs, references and raw spelling convention are unchanged.
* PLAN.md records the procedure for my exploratory reread. stage1.tsv and stage2.tsv contain changed rows only. Stage two overrides stage one. fixed.sha256 verifies their saved contents and is not an external timestamp. To inspect the displayed inputs use python "$KIT/read.py" . 0 and the same command with --math, replacing 0 with 1 or 2 as needed. The formula aid uses reference-derived spans and is unsuitable for blind evaluation.
* The Hertz article is linked in Review.md, with print and scan pagination. The proof checks are self-contained. In frege-proof.txt implication associates to the right, and MP cites the premise followed by the implication. A finite check in proof.txt concerns the p. 39 argument. It does not certify any literal reading.
* tests.txt records the verification run. The public case maker and scoring were exercised locally. The focus photo loader was exercised with dummy image files, since the originals are not in the public repo. Never show this kit to a first-pass reader.
