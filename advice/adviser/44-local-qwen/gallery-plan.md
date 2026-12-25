# Can Qwen distinguish two signs without a text suggestion?

[The wrong-strip control](foil.md) makes an unqualified image confirmation hard to trust. One explanation is deference to a plausible reading. Another is that the reader cannot reliably match these signs even on their own. Test the latter directly in a two-choice task, keeping all manuscript readings out of the prompt.

Use only the training gallery from the [original pilot](plan.md), built without the ten A1 holdouts, disputed, automatic or approximate labels. Use alphabetic spellings of at least two characters. Take the first crop as exemplar and the first on a distinct page as probe in gallery order. Make **128 disjoint spelling pairs** with four different source pages within each pair. Order spellings by SHA-256 of the UTF-8 spelling. Take the next unpaired spelling, then its nearest available partner by absolute log ratio of exemplar widths, breaking ties by the same hash order. Require widths within a factor of 1.125. Skip unmatched words. No matching on probe sizes or similarity. No selection using model outputs.

For each pair present both probes independently. Show the probe on top and the two exemplars below on a white sheet, dark ink, uniform scale, original aspect ratios. Ask which exemplar is the same word. Give no text, choices of transcription, crop names, or page IDs. Repeat each probe with the exemplar order reversed. This gives 256 probes and 512 binary decisions with a balanced answer position even for each fixed probe. Use the same Q5 and projector with greedy decoding and thinking off. Freeze the complete set of decisions before revealing the key to the scorer. No imputation for an invalid reply.

Primary is fraction correct across both orders. Report both right, both wrong and inconsistent counts and first-position bias. Compare against (a) nearest log width and (b) cosine similarity of mean-centred grayscale intensities resampled to 32 by 32, counting exact ties half. Summarise wins, losses and ties on spelling pairs. Require at least 65% accuracy, at least 70% agreement after swapping, and at least five percentage points over the pixel baseline before proposing Qwen as a standalone matcher. I expect above chance but below the pixel baseline. This is a gate for another experiment, never a calibration of transcription accuracy. Crops are already segmented and chosen for good optical alignment. A spelling match can be ambiguous, and two different spellings can share a sign.

## Reproduction

Use the original private run with the prepared gallery, the same working tree and the [pinned server](runtime.md). Each comparison is one sheet with a centred probe over the two targets. Invert all three from bright ink on black, preserve scale within each sheet, retain no label or source name in its pixels. The two positions are left and right. The reader opens the numbered sheets only. The scorer reconstructs the assignments from the training index and checks the sheet digests.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_gallery)
python "$D/gallery_match.py" prepare --out "$RUN"
python "$D/gallery_match.py" read --out "$RUN"
sha256sum "$RUN/matching/frozen.json" > "$RUN/matching.sha256"
python "$D/gallery_score.py" --out "$RUN"
sha256sum -c "$RUN/matching.sha256"
```
