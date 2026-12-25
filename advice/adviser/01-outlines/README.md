# Reading Bernays one outline at a time

Read **Bernays.md** for the research plan, experimental design and interpretation. The scripts are stand-alone diagnostics for [JUrban/gb1 at 5b2c284](https://github.com/JUrban/gb1/tree/5b2c2845fd504df651f8f14a5869e4e195a492df). They print JSON, leave the checkout unchanged and do not require a network connection once the checkout and dependencies are available.

## Reproduce the public-data experiments

Unzip this kit beside a checkout named `gb1` at revision `5b2c2845fd504df651f8f14a5869e4e195a492df`. The two directories should be siblings. I used Linux with Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0. Use a fresh environment with these packages. The scripts import Python modules from the checkout. No checkpoint is needed.

```bash
cd gb1-study
export OPENBLAS_NUM_THREADS=2
PYTHONPATH=../gb1/src python -m unittest -v test_search test_decoder
python probe.py ../gb1 > my-probe.json
python endings.py ../gb1 > my-endings.json
python context.py ../gb1 > my-context.json
python bank_audit.py --root ../gb1 > my-bank.json
```

Compare each output to its included counterpart without the `my-` prefix. Floating-point ties may vary by platform. The report's four public probes exclude the standard four development and six test pages from measured samples and exemplars. These probes are exploratory. Candidate groups, descriptors and example comparisons were chosen while examining the data.

| Output | How to read it |
| --- | --- |
| `probe.json` | `corpus` counts Bernays line targets, vocabulary and overlapping sources of help under page and five-page holdout. `sheet` measures cross-page nearest-exemplar retrieval. The sheet generator used the entire edition to curate and align the crops. Its metadata is needed to reconstruct the cell positions before filtering. The family rule is a suffix heuristic. The related-form task conditions on an available relative and removes the exact spelling from search. The supplied-choice task restores spelling exemplars and restricts search to a named group. |
| `endings.json` | Leave out one pair and all pages supplying its queries. Estimate a direction for adding a final -(e)n from the remaining pairs. Compare per-pair AUC for right edge, whole and left edge, then average the pairs equally. `swap_tail` counts equally or more successful orientations among all 128 pair-wise label flips. |
| `context.json` | Counts correct choices in each supplied group. This cloze task uses reference neighbors and the project's trigram code, training outside the query page plus the earlier lecture. Groups overlap. |
| `bank.json` | Type coverage after excluding approximate examples and applying the 30th-percentile score rule to the public occurrence table. The original training-time model and geometry filters can give different results. The grouping key is the first run of German letters. |

## Additional audits on the original project machine

These commands need files missing from the public revision. Run from the **gb1 root** in its own environment, adjusting directory names as needed. Start with the four development pages. Use a training-only index, blind readings and the matching trusted local character checkpoint.

```bash
python ../gb1-study/bank_audit.py --index data/wordbank_b4a/index.jsonl > bank-local.json
python ../gb1-study/search_audit.py --readings data/readings_blind_f2r2 --other data/readings_blind > audit.json
python ../gb1-study/search_audit.py --readings data/readings_blind_f2r2 --model models/f2_joint_r2_s1/best.pt > gates.json
```

* `bank_audit.py --index` adds the crop geometry checks in `BankLines`. For another split, set `--exclude` to a comma-separated list of all excluded page numbers. The audit rejects excluded pages present in the index.
* `search_audit.py` expects the project's blind `pNNN.json` format with ordered candidates. It checks the blind flag and any recorded held-out page list. Verify model, data, bank, language model and truecasing ancestry independently. Scoring uses nonempty, exact T lines. The default `--pages` is `30,53,89,118`.
* `wer` gives rates as fractions. `first` is the current first choice. `list_oracle` selects the lowest-error complete line. `anchor_oracle` also allows switching paths at a matching word unique in both the first path and the other path. `--other` adds analogous pooled oracles. These are diagnostic lower bounds on error for the specified candidates. A joined line can still be incompatible with the image.
* `--model` uses `src/autoalign.py` and `data/lines` for full-line CTC sums. For each changed stretch found by Python's SequenceMatcher, replace only that stretch in the first choice with the reference and keep the rest fixed. A positive `ctc_delta` favors the repair. `blocked_by_gate` counts feasible repairs made impossible by the per-frame new-symbol gates, with defaults `--top 5 --floor 0.001`. `higher_ctc_absent` counts repairs with a higher ungated sum that are absent as complete lines. The language model, penalties or beam pruning could each explain that absence. The audit does not simulate their combined effect. Changed stretches need not coincide with minimum-edit alignments and are counted separately from word errors.

The tests cover exact and gated CTC sums by exhaustive enumeration, compare gated scores with the repository decoder on small synthetic inputs, and check recombination, a blocked repair and blind file handling. I ran the public probes and these tests. The private file paths and end-to-end checkpoint run remain unverified. No line-level performance improvement is claimed.
