# Do short Qwen choices identify useful full requests on different pages?

## Decision before preparing any new answers

The [retrospective selector](selective-choice.md#results-on-the-same-20-pages)
passed its thresholds, with only two fewer errors than full strict
across the 20 familiar pages. Test **that exact rule** on all 22
1929/30 development pages of historical blind A1 + LMB fold 1. Its
known baseline is 303 errors on 165 scored rows with 1,078 tokens.
The machine has the blind projections for folds 0, 1 and 2. Fold 1
is disjoint both from the 20 pages and from the separate forward-only
study on fold 2, which is still running. Neither its result nor any
choice on it affects this plan.

The earlier [unqualified full-page pilot](followup-plan.md) stays
closed. Its zero-reasoning follow-up, and the patch experiment, will
not run. The GPU comparator here is the later strict reader with 2,048
reasoning tokens and guarded spacing. This is a new development test.
No reserved inputs or other notebooks. No next passage for either
reader. No reference, previous answer, continuation, or training
example in any request.

1. Prepare one common set of page packets. Use the same CPU Qwen4
   short prompt, marked first option and eight alternatives at most.
   Alternate the order of the forward and reverse calls between
   pages. Keep the existing length retry and first fallback. Check
   all reply hashes and replay locally.
2. Before GPU replies or scores, freeze the rank of the full calls
   (groups of five targets or the page remainder). Count differences
   of decoded strings under reversal. Descend by count, then ascend
   by physical page and group index. Keep half rounded up. Freeze the
   same three controls by displayed disagreement, length and forward
   switches. Untargeted rows retain first. Include pages without any
   eligible rows in coverage.
3. After the notebooks and the queued displaced-image control, run
   every full group using two GPU slots. Neither the full calls nor
   their prompts see the short choices. Freeze all answers and replay
   them offline. For each rank, take strict for every target in a
   selected group and forward everywhere else. Score once. Charge
   all calls required for each policy, including retries, counting
   both short orders for the primary and forward only for controls.
4. Predict at least two fewer word errors than forward and no more
   than two extra versus full. Require both, at least 35% less total
   generation than full, lower errors than the exact mean uniform
   half and at least two fewer errors than the best of the three
   controls. Also require at least ten fewer errors than optical
   first. Use integer counts for decisions. No choosing a different
   rank if this fails.
5. Report paired gross gains and costs, page wins and losses, prompt
   and generated tokens, separate measured run times and failures.
   Report the exact uniform subset tail with ties and paired
   bootstrap intervals for percentage points saved over forward and
   full (10,000 whole-page draws, seed 4441, descriptive only).
   Adjacent pages are dependent. Even success would warrant a timed
   scheduling experiment, not a change to the running readers.

### Reproduce the short reader and the ranking

[Reader and ranking](selective1.py) · [Retry, coverage and replay tests](test_selective1.py)

Keep the [CPU runtime and alias](choice-plan.md#procedure). Use
private empty paths. The two orders have 317 decisions each over
22 pages, with 44 requests in total before any retries. The longest
prompt has 11,462 characters. Preparation copies only the recogniser
fields to the packet. Neither inference nor ranking takes a path to
the historical reference.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_selective1 test_selective_choice test_choice)
python -B "$D/selective1.py" stage --packet "$PACKET" --data "$DATA"
sha256sum "$PACKET"/{INSTRUCTIONS.md,sources.json,pages/*.txt} >"$PRIVATE/inputs.sha256"
for mode in plan read
do
  python -B "$D/selective1.py" "$mode" --packet "$PACKET" --out "$SHORT" || exit 1
done
sha256sum "$SHORT/frozen.json" >"$SHORT/answers.sha256"
python -B "$D/selective1.py" rank --packet "$PACKET" --out "$SHORT"
sha256sum "$SHORT/plan.json" >"$SHORT/plan.sha256"
sha256sum --quiet -c "$PRIVATE/inputs.sha256"
sha256sum --quiet -c "$SHORT/answers.sha256"
```

### Reproduce the full comparator

[Independent GPU requests](selective1_full.py) · [Failure and length tests](test_selective1_full.py)

The GPU reader receives only the common input packet. The local
template and tokenizer counted 320,215 prompt tokens in 71 requests.
The longest uses 5,057 prompt tokens. Even a retry with a limit of
6,144 tokens fits the 16,384-token slot. Check the original packet
seal and the short ranking seal before starting. The GPU program
does not consume the ranking.

Ask for 2,600 answer tokens plus 2,048 reasoning tokens. On length
only, retry once with 4,096 plus 2,048. Record usage separately on
each attempt. Keep first for an unresolved group. A connection error
interrupts the run. Replaying a missing answer cannot make a live call.

```bash
(cd "$D" && python -B -m unittest -q test_selective1_full)
python -B "$D/selective1_full.py" size --packet "$PACKET"
sha256sum --quiet -c "$PRIVATE/inputs.sha256"
sha256sum --quiet -c "$SHORT/plan.sha256"
python -B "$D/selective1_full.py" read --packet "$PACKET" --out "$FULL"
sha256sum "$FULL/frozen.json" >"$FULL/answers.sha256"
python -B "$D/selective1_full.py" replay --packet "$PACKET" --out "$FULL"
sha256sum --quiet -c "$FULL/answers.sha256"
sha256sum --quiet -c "$PRIVATE/inputs.sha256"
```

### Checks added to the scorer during CPU inference

The short run began with the registered `0b9dfa0` reader. The GPU
comparator stays at `ea11d8d`. A separate synthetic review found
several edge cases. Keep the two readers, routing rule, sample, and
thresholds fixed. Add the following checks and descriptive counts
before looking at real choices or scores.

* Reject negative, fractional or Boolean short token costs and a
  successful cache entry for a request also marked as failed. Check
  source row uniqueness as well as exact projection on replay.
* A failed order contributes its optical fallback as registered.
  Count how many groups and selected groups involve a failed order
  and how many order changes occur there. Do not silently drop them.
* Use the [same handling of empty reference draws](forward2.md#page-support-correction-before-examining-scores)
  on the paired page intervals. Report unscored pages separately.
* Verify the private ledger hashes of raw requests and failure
  markers before scoring. The page seals by themselves cover derived
  replies. Two distinct raw replies could normalize to the same text.
  Use elapsed times from the original reader logs. Summing times
  from successful cache entries misses failed attempts and ignores
  overlapping GPU calls.

### Paired evaluation

[Scorer](selective1_eval.py) · [Checks](test_selective1_eval.py)

After both readers have finished and the raw records have been
archived, verify the corresponding input and output files, then
replay and score. Do not copy the full ledger to a public location.

```bash
(cd "$D" && python -B -m unittest -q test_selective1_eval test_selective1_full test_selective1 test_page_bootstrap)
python -B scripts/reader_ledger.py --root "$ROOT" --ledger "$LEDGER" verify
python -B "$D/selective1_eval.py" --packet "$PACKET" --out "$SHORT" \
    --gpu "$FULL" --data "$DATA" >"$SHORT/counts.json"
```

### CPU checkpoint before the GPU comparison

The sequential CPU loop finished 44 calls in 4,564.8 seconds
on 25 December. Replay selected **36 of 71** groups for the
half-budget arm. The two orders and their plan have separate
receipts. No paired outcomes were computed at this checkpoint.

| File | SHA-256 |
|---|---|
| `frozen.json` | `54db2ef4aaefa58238c1893c791f5a147a2a662c1b1b308267792b6a07fe6fa8` |
| `plan.json` | `cf7e186dbaca1620a031012f79120a4e69c5c1d532f4a514bb514a5a24361254` |

### Page binding correction before scores

The first scoring attempt completed both reader replays, then raised
`KeyError: pages` on the first page before calculating any score.
Its test fixture had included packet hashes in the ranking plan.
The live ranking procedure retains the group addresses and ranks,
and stores the hashes separately. Recompute the page hashes over the
exact packet bytes after verifying their equality with the source
projection. Require each recorded GPU source digest to agree. Check
the page roster and test rejection of a stale digest with the actual
plan layout. No request, answer, threshold, ranking or source changed.
The initial scoring file was empty. The dependent support check also
uses this corrected reader replay before evaluating its fixed estimates.

## Result on 22 different development pages

**The ranking failed.** Full strict made 273 word errors, the selected
half made 282, and the short forward reader made 290. The exact mean
for 36 uniformly selected groups was 281.38028. Of all subsets of
that size, 58.98% matched or beat our chosen groups. Picking the
longest groups or counting switches away from the first reading
also gave 282. Keep the existing full reader for this task.

[Counts and intervals](selective1-counts.json) · [Changed-word check](support.md)

| Policy | Errors | Prompt tokens | Generated tokens |
|---|---:|---:|---:|
| Optical first | 303 | | |
| Short forward | 290 | 87,179 | 2,215 |
| Full strict | 273 | 320,215 | 130,479 |
| Order changes, 36 groups | 282 | 339,776 | 72,614 |
| Displayed disagreement | 284 | 254,433 | 79,579 |
| Length | 282 | 256,166 | 79,588 |
| Forward switches | 282 | 254,559 | 78,114 |

The primary policy generated 44.35% fewer tokens and required 6.11%
more prompt tokens than full. Both CPU orders together took 4,564.8 s.
All 71 full GPU calls together took 1,318.3 s. There were no retries
or fallbacks. Selecting half saves generation but cannot speed up the
full GPU run with that CPU selector on this machine. Of 317 targets,
180 changed their text under reversal. The selection took 174 targets,
including 74 with scored references. The 165 scored lines include
untargeted lines. They contribute 1,078 reference words.

| Compared with | Gross saved | Added | Better / worse / tied pages | Points saved (paired interval) |
|---|---:|---:|---:|---:|
| Optical first | 28 | 7 | 12 / 2 / 6 | 1.948 (0.791 to 3.303) |
| Short forward | 16 | 8 | 7 / 2 / 11 | 0.742 (−0.401 to 1.989) |
| Full strict | 7 | 16 | 2 / 6 / 12 | −0.835 (−2.017 to 0.383) |

Two pages lack scored references. Both replays reproduced the same
counts. A second implementation recomputed word distances and ranks
from page records, then counted uniform subsets by multiplicity of
each group gain. It matched every total and exact tail. Fifty of
71 groups gave the same word error count with either reader. Five
favoured short and 16 favoured full.
