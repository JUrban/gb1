# A blinded read-ahead trial for gb1

See Review.md for the findings and research design. Code targets JUrban/gb1 at 70916d3f1df57ef83e253a046eaf0b59497cb907. All scripts are local. Nothing is sent to any service. The packet maker and scorer do not perform inference. Keep packets and results outside git. The archive contains no reader responses, scans, weights or private A1 predictions.

## First priority · can a reader recover a spelling outside A1's list?

Use original blind outputs. Run in the worker's /project checkout with an absolute path to this extracted directory. The private key contains the references. Only the evaluator should have access to the output root.

```bash
cd /project
KIT=/absolute/path/to/bernays-read-ahead
P=rocm-venv/bin/python
OUT=$(mktemp -d)
echo "$OUT"
for k in 0 1
do
  "$P" "$KIT/reading_trial.py" make . data/cv/a1_lmb "$OUT/f$k" --fold "$k" --n 10
  "$P" "$KIT/examples.py" . data/cv/a1_lmb "$OUT/gallery$k" --fold "$k"
done
```

The packet maker selects one clean target per sampled page, requiring two following images. Seed 964 is fixed. It does not choose by correctness, confidence or the words in the answer. The next rows may contain formulas or non-text. This is a feasibility study on scored rows, biased against row ends and long gaps. Use fresh readers with no access to this review, the answer key, the checkout, other cases, galleries of other folds or external retrieval. Case IDs repeat across folds. Keep them separate. Exported gallery images are training-bank examples from up to four distinct pages per spelling, excluding auto and approximate rows. These are machine-cut examples on annotated lines. Review any cited crop. The underlying bank's img directory can link to images from other folds. Serve only exported files, ideally through a spelling lookup.

### Freeze these rules before looking at answers

1. **First attempt.** Give the reader just before/Cxxx for one case. It contains the current line (offset 0) and up to two previous lines with raw and first readings. Ask for the full reading of line 0, any unresolved spans and up to three literal competing readings. Allow words and segmentations outside the first reading. Save the answer.
2. **Read ahead.** On copies of the same initial response use independent sessions. Reveal later/Cxxx in one and control/Cxxx in the other under a neutral name such as continuation. Use equal time and image budgets. These are two following rows on the true page or two rows from another page in that fold. Ask which earlier spans should change and which observable distinction could settle each dispute. Save answers before showing the shortlist. The continuations include blind machine guesses which can carry the model's previous context. An image-only continuation is a useful extra control. Compare with the first attempt as well, since a mismatched continuation can actively mislead.
3. **Look again.** Now supply revisit/Cxxx with A1's alternatives and the current fold's gallery lookup. Let the reader zoom the original row, seek another informative word and test the predicted contrast. For a separate visual judgement, show the disputed crop and examples in random order without the preferred answer or surrounding prose. Allow no decision. Save the final response for each branch. If resources permit, add an equal-budget reader restricted to selecting one of the twenty lines, under the same evidence. To isolate the extra effect of visual retrieval give one matched branch the list alone.
4. **Separate contextual reconstruction.** Retain the baseline at unresolved positions in the scored transcription. Record conjectures alongside, particularly plausible endings with no visible support. Keep the capitalization and formula rules of src/htr/charset.py. Do not repair German syntax silently. Keep the other stages' responses frozen.
5. **Score only after all responses have been locked.** Collect one copy of template.json per fold per stage and branch. Use all case IDs. Each text is a complete lower-case, space-separated line with punctuation, ss for ß and ¤ for a formula region. The scorer compares whitespace tokens as given. Evidence entries should state the proposed contrast, source or crop ID, observable feature and verdict. Uncertain entries should describe the ambiguous span and any contextual alternative. Do not give readers PRIVATE.json.

Example response shape for one fictitious case, to be aggregated by the evaluator.

```json
{
  "C001": {
    "text": "es gilt ¤",
    "evidence": ["Middle outline, two examples examined, final join obscured, retained first choice."],
    "uncertain": ["middle outline"]
  }
}
```

```bash
"$P" "$KIT/reading_trial.py" score "$OUT/f0/PRIVATE.json" "$OUT/answers-f0.json"
```

The primary outcome is total word edits on the same targets, summing errors and reference counts across folds before computing WER. Negative delta_wer_points favours the reader. Compare the real continuation to both the no-continuation and wrong-continuation responses. Report better and worse lines separately. New whole lines can recombine old words. The alphabetic_tokens table counts proposed, correct and available tokens whose normalized spelling occurs nowhere in that target's original list or first reading. Correctness uses one-to-one minimum-edit alignment on punctuation-stripped cores. Gained and lost words use the same positions. Ambiguity of alignment in repeated sequences remains possible. Inspect each new success and failure. These diagnostic counts exclude insertions from reference recall, so they cannot replace WER.

For a second study, provide a closed, identical collection of relevant textbook entries, Faulhaber training examples and permitted mathematical text in both branches. Keep the first trial cheap. Verify crop provenance, textbook references and possible overlap with the evaluated text first. Log which resource was requested and what changed. No reader should see gold annotations or transcriptions from its held-out pages.

## Separate assisted-context replay

```bash
cd /project
"$P" "$KIT/gap_replay.py" a1 data/cv/a1_lmb --folds 0,1 --out "$OUT/gap.json"
```

Requires complete original folds and the matching checkpoints, language models, source fingerprint and decoder. Uses the project's frame cache, which may be populated if absent. Blind first choices must match, even on unscored rows. Do not weaken the checks if the active code has since changed. Use the matching version or regenerate matched readings. The known condition reveals each reference only after decoding the corresponding row. hide1, hide3 and hide7 withhold the immediately preceding 1, 3 or 7 segmented rows for each target. Earlier available references remain visible. In the additional known_roles condition annotated X rows leave context untouched and F rows feed a formula marker. This uses editorial metadata.

On untranscribed U rows there are no references. The sum of word edit distances between systems bounds the absolute difference in their total errors by the triangle inequality. These counts cannot establish a gain. Inspect changed_untranscribed manually. The regression test exercises gb1's actual decoder with synthetic frames. The private end-to-end replay, gallery export and reader trial require worker data and have not been run here.

## Public reproduction and diagnostic patch

Run from the root of a clean checkout of the specified commit with Git, Python 3.10+, NumPy, SciPy and Pillow. Use the extracted kit as KIT and an empty temporary directory as OUT. No models required.

```bash
python "$KIT/test_reader.py"
python "$KIT/test_review.py" .
python "$KIT/context_rows.py" . > "$OUT/context.json"
OPENBLAS_NUM_THREADS=2 python "$KIT/lookahead.py" . --records "$OUT/records.json" > "$OUT/summary.json"
git apply --check "$KIT/aligned-errors.patch"
```

Compare with tests.txt, context.json and summary.json. The two examples in Review.md have slot [114,2,5] and [120,4,5]. Numerical rounding can vary with platform. The summary's left and both columns are the earlier-only and two-sided models, check is the exploratory vertical-position test and supported means the reference has a training exemplar. The diagnostic left_second_if_position challenges the left model with its own runner-up, without later context. The temporal order in this pilot is within each short window. It does not test full-page comprehension.

The optional aligned-errors.patch affects scripts/cv_errors.py only. Run test_review.py before applying it, as that test compares the original and a temporary patched copy. To use it after inspection, apply in a separate checkout with git apply, then run the project's cv_errors.py on the original fold outputs. The raw categories should sum to the official word-edit count. Punctuation-insensitive reference misses must equal the sum of offered and unoffered counts. A menu hit at a position means at least one aligned alternative supplied it. Multiple positions can require mutually incompatible alternatives.
