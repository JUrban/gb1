# Do the image checks depend on the assigned strip?

Before scoring the first local image answers, register a negative control for the same four development pages. Do this after completing the original trial. No tuning. A statement that the reader sees a particular stroke is not independent confirmation.

* Replay each image request, with the same starting text, target IDs, context, gallery, ordering and JSON constraints. Replace **only** each target strip by the one halfway around the eligible list on that page, offset `floor(n/2)` modulo `n`. Require at least two eligible strips and verify the corresponding original request against the recorded digest. Expose no other material. Keep private foil answers outside all production pass folders and never apply them to an edition.
* Report on the perturbed rows how often the accepted reading changes, how often a generated confirmation names the same span, and how often the complete check including its reason and certainty is repeated. For confirmations use multiset intersections on (page, row, word), also broken down by certainty of at least 85. Include unsure and no-check rows in the denominator of row-level statistics. Show how many row images differ in bytes. Separately report strict word errors on all 61 scored rows versus the aligned images and against text alone.
* Predict that at least half the confirmed spans still receive a confirmation on the wrong strip, and that aligned images save fewer than five errors versus the wrong strips. If no confirmations are emitted the first prediction is unevaluable. Persistence is evidence that the check can survive reassignment. It cannot prove the model ignored every image. Repeated outlines, text redundancy, conservative editing, different image sizes and nondeterminism can all matter.

This test is distinct from the original question of whether an additional review improves the reading. The manual and production instructions should treat even a high-certainty reason as a proposal until verified.

Run this only on a fresh output directory from the designated pilot, after freezing the original answers. The client first replays the original request hashes and answers offline. It reuses the same model alias and rendering environment, then asks the server about the reassigned strips. The synthetic tests exercise the permutation, duplicate handling, certainty cutoff and paired counts.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_foil)
python "$D/foil.py" --out "$RUN"
sha256sum "$RUN"/foil/answers/p*.json > "$RUN/foil.sha256"
python "$D/foil_score.py" --out "$RUN"
sha256sum -c "$RUN/foil.sha256"
```

The check diagnostic uses the original generated replies including proposals subsequently rejected by the validator. It excludes empty confirmed spans. The complete comparison includes all check fields, irrespective of JSON field order. The word error counts use the accepted readings. Once the [selector](followup-plan.md) has also run, `python "$D/summary.py" --out "$RUN"` reports counts, paired differences and timings for the original arms.
