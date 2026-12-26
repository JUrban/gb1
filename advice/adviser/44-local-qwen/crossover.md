# Does one outstanding request make local Qwen decisions repeatable?

## Plan before selecting addresses or issuing requests (26 Dec 03:09 UTC)

The [first serial test](serial.md) gave 0 changes in 48 paired
presentations versus 14 on the same questions in two earlier
concurrent passes. The sessions also differed in time, cache history
and request order. This test interleaves both settings in one run.

Exclude all 24 physical addresses selected by serial-v1. Rank the
remaining 146 by SHA-256 of UTF-8 `crossover-v1/{page}/{row}`, writing
the integers in decimal without padding. Take the first 64 as eight
consecutive blocks of eight. Include both word orders of the original
image question at every location. Use no prior answers or key.

Run four rounds per block in sequence. S has one worker with at most
one request outstanding. D has two workers pulling from the same
ordered queue. Keep two server slots in both settings. Alternate
SDDS on odd numbered blocks and DSSD on even blocks starting at 1.
For the first appearance of each setting in a block use pass 1,
then pass 2. Within each pass queue the sixteen questions by SHA-256
of `crossover-v1/{pass}/{page}/{row}/{reverse}`, reverse 0 or 1.
Thus S and D share the same planned order for a given pass. Actual
arrival and completion order can vary with two workers.

Use the same model, projector, server flags and request builder as
serial-v1. Run on a freshly launched local server after the AMD
training job. No other user of that endpoint during these 512 calls.
Use fresh directories by round. Record wall time and client intervals
around each call. Check every request hash including possible longer
attempts against the plan, freeze the results and verify them offline.
Withhold the comparison if interrupted, resumed, retried, failed,
mismatched or if any D round has no overlapping client calls.

For each setting count changed final choices among 128 repeated
presentations. Break out direct switches, changes involving abstention
and changes to the replacement rule requiring two rival votes at the
same location. Report differences per block, shared and unique changes
between settings, cache lengths, token use and total round wall time.

I predict fewer changes for S. For future repeatability audits prefer
S if there are at most 6 changes out of 128, at least 16 for D, fewer
in S in at least 6 of 8 blocks, and total S wall time is at most 2.5
times D. These are engineering thresholds. They do not measure reading
accuracy or establish a cause inside the runtime. Keep D for bulk work.

## Locked question schedule

The read-only preparation on the sealed source gave SHA-256
`5e85364c063543adf7b17c8d041bb8e5aa24bb9fca1a89fd312ef1667d1ec1a6`.
This covers both possible bodies and presentation order in each of
the 32 rounds. Each client times the HTTP call and checks the digest
immediately before submitting it. Offline replay verifies each saved
body identity, call interval and response, including the final round.

```sh
python -B crossover.py prepare --packet "$PACKET" --out "$FRESH"
python -B crossover.py read --packet "$PACKET" --out "$FRESH"
sha256sum "$FRESH/frozen.json" "$FRESH/seal.json" > "$FRESH/answers.sha256"
python -B crossover.py replay --packet "$PACKET" --out "$FRESH"
```

## Score only after replay

```sh
python -B crossover_eval.py --packet "$PACKET" --out "$FRESH" > counts.json
```

The scorer checks the frozen schedule and both answer hashes.
Overlap is measured around the local HTTP requests. It establishes
client concurrency only. The rounds include local request preparation
and saving. Simulation checks 512 separate responses, identical offline
replay, a corrupted final cache, all four decision thresholds, a retry,
missing overlap and a synthetic pattern of known changes.

```sh
python -B -m unittest -q test_crossover test_crossover_eval test_serial_read test_serial_eval
```

## Supplemental timing check during collection

The first five completed rounds have wall times and overlap peaks.
I have seen the speed of submissions but no decisions. After the
original checks and replay, measure how long both clients really
had a call outstanding. Use the same monotonic request intervals.
Partition each round into idle, single and double coverage. A
short overlap at any point qualifies under the original protocol.
The time at double coverage quantifies how much of a concurrent
round was spent there. Report generated tokens per round wall
second in each setting. A client interval includes local processing,
queuing and transport. It cannot establish simultaneous GPU
execution or time spent in a specific kernel.

Independently count changed responses grouped by request digest,
both orders' joint replacement changes and win counts by block.
Check the original report and timing decision before releasing any
new counts. No changes to the decision thresholds. If the original
comparison is withheld, withhold this diagnostic too.

[Overlap check](crossover_overlap.py) · [Synthetic interval tests](test_crossover_overlap.py)

Rebuild SDDS and DSSD directly from round position. Group
responses by the digest of the submitted bytes, verify four
presentations of each digest and map back to physical addresses
to recount the decision requiring both orders. Count outstanding
requests between consecutive endpoints. This agreed with direct
per-tick enumeration on all 3,375 ordered triples of nonempty
intervals on a five-tick clock. Durations in the output correspond
to zero, one and two outstanding client calls, in that order.
Run after two identical copies of the original report.

```bash
python -B -m unittest -q test_crossover_overlap test_crossover_eval test_crossover
python -B crossover_overlap.py "$FRESH"
```

## Results from 26 December, 04:43 UTC

The original decision qualifies. **Use one outstanding request
per endpoint for future repeatability audits.** Keep two for bulk
work. The server had two slots throughout. The 512 calls finished
without retries or failures. All 16 D rounds had overlap. Both
offline scores matched byte for byte. The independent count from
the request digests reproduced the differences and timing decision.

| Across repeats of an identical question | S | D |
|---|---:|---:|
| Different choices out of 128 | 4 | 38 |
| Including an unsure answer | 3 | 28 |
| Direct switches between draft and rival | 1 | 10 |
| Same reported cache length | 93 | 75 |
| Different choices among those | 0 | 23 |
| Locations replaced in passes 1 and 2 out of 64 | 3, 3 | 4, 6 |
| Locations whose replacement decision changed | 0 | 6 |
| Prompt tokens per pass | 160,190 | 160,190 |
| Generated tokens in both passes | 65,362 | 66,548 |
| Round wall seconds | 1,278.369 | 935.145 |
| Generated tokens per wall second | 51.129 | 71.163 |
| Time with two requests outstanding | 0% | 97.573% |

Changes in blocks 1 through 8 were 2, 0, 2, 0, 0, 0, 0, 0
for S and 3, 6, 6, 3, 8, 3, 4, 5 for D. Thus S won all eight
blocks at 1.367 times the elapsed time. Two presentations changed
only in S, 36 only in D, two in both, 88 in neither. Requiring
agreement in both orders removed all the observed instability of
the S **replacement decision** on these 64 locations. It left six
unstable choices in D. Neither the repeated prompts nor the two
orders at one location constitute independent evidence of correctness.

Reported cache length alone cannot account for the differences.
This comparison does not locate a cause in the server or establish
whether either setting makes better transcriptions. New whole-page
requests have longer prompts, different images and a different
answer schema. Measure their reliability separately.
