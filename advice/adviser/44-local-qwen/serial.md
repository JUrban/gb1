# Do identical Qwen requests repeat more often when sent one at a time?

[The image control](rival-control.md#most-of-the-variation-involved-abstention)
gave 96 different picks in 340 byte-identical submissions. Both
original runs used two workers, seed 4441 and temperature zero.
This matters for reproducing any result with the local reader.

## Before selecting the subset

Use the original 170 contests. Sort the physical addresses by
SHA-256 of the UTF-8 string `serial-v1/{page}/{row}`, with decimal
integers without padding. Take the first on each of the 16 pages,
then the first eight not taken. Include both word orders at each
of these 24 locations. Selection uses no reply, score or key.

Schedule 96 fresh calls after H25 and before the AMD training
trial. Use the same server with both slots configured but **one
outstanding request** at a time. Make two complete passes using
fresh, disjoint directories, each in a different deterministic
order. For pass s in 1, 2 sort by SHA-256 of
`serial-v1/{s}/{page}/{row}/{reverse}` with reverse written 0 or 1.
Keep the same image, prompt, schema, model, projector, reasoning
allowance, seed, temperature and length fallback. No other use
of the GPU endpoint during this loop. Verify the planned body
hashes, seal both runs and replay before reading the earlier
answers on this subset.

Compare the number of differing A/B/X replies on the 48 paired
presentations to the same subset of the two previous concurrent
runs. Report direct switches, changes involving abstention,
cache lengths, usage and wall time. Compare the binary replacement
decisions over 24 locations. Do not join any reference. If hashes
differ or an attempt fails, report it and withhold the comparison.

I predict fewer changes with one caller. Require at least eight
differences in the concurrent subset, at most four serial differences
and at least a halving, with no retries, failures or resumed passes,
before trying a larger timed comparison. Keep two callers as the
default. These earlier and later sessions differ in order, timing
and cache history. A difference would motivate a contemporaneous
experiment and would not identify a numerical cause.

## Fixed requests

The reader printed plan digest
`6192363ec9b99affd65c618ac5a648be1e693515b3c01ecfb550d6915dbfe310`.
This binds all 96 presentations in order, including the body digest of
each possible longer attempt. Preparing uses no inference or answer file.

```sh
python -B serial_read.py prepare --packet "$PACKET" --out "$FRESH"
python -B serial_read.py read --packet "$PACKET" --out "$FRESH"
python -B serial_read.py replay --packet "$PACKET" --out "$FRESH"
```

The live command requires a new output directory. Both passes share
only the input plan and server. Replay checks each cache against the
seal before recomputing the two answer lists offline.

Use the following after the frozen serial answers and seal have
also been hashed in `$FRESH/answers.sha256`, frozen first.

```sh
python -B serial_eval.py --packet "$PACKET" --out "$FRESH" --prior "$ORIGINAL" --control "$REPEAT"
```

The two concurrent panels were interleaved with other calls, so a
wall time for their 48 selected requests alone is unavailable.
Report the sum of individual request times for each panel and the
wall duration of each complete serial pass. Count prompt tokens as
reported by the server, including reused prefixes. A changed answer
at the same prefix length is a descriptive check only.

## Result on 26 December

**Every serial choice repeated.** The same selected requests gave
14 changes in the two earlier concurrent passes. This meets the
criterion for a larger timed comparison. Keep the two-slot server
and existing default while that experiment is pending.

[Counts](serial-counts.json) · [Reader](serial_read.py) · [Scorer](serial_eval.py)

| Across passes | Two outstanding | One outstanding |
|---|---:|---:|
| Changed choices out of 48 | 14 | 0 |
| Changes involving unsure | 11 | 0 |
| Direct changes | 3 | 0 |
| Equal reused prefix length | 47 | 39 |
| Changed at equal length | 14 | 0 |
| Both orders favoured replacement, first / second | 3 / 2 | 2 / 2 |
| Changed replacement decisions out of 24 | 1 | 0 |

All 48 bodies, image digests and addresses matched across the four
presentations of each request. The live reader used separate caches
and a single uninterrupted session. No retries or failed attempts.
Both offline scores matched byte for byte. The live counts come
from the two sealed records containing 48 answers each. The same
log also contains eight synthetic entries from startup tests.

| Serve mode | Pass | Prompt | Generated | Sum of individual seconds | Wall seconds |
|---|---:|---:|---:|---:|---:|
| Two outstanding | 1 | 59,432 | 12,579 | 423.242 | unavailable |
| Two outstanding | 2 | 59,432 | 12,658 | 360.971 | unavailable |
| One outstanding | 1 | 59,432 | 12,260 | 229.166 | 229.507 |
| One outstanding | 2 | 59,432 | 12,260 | 235.493 | 235.820 |

The two serial passes each gave 23 draft, seven rival and 18
unsure answers. Different reused prefix lengths did not prevent
the same choices here. Equal prefix lengths did not ensure them
in the concurrent runs. We checked final choices. We have no
basis for claiming identical hidden states or a particular
numerical cause. The earlier and later sessions differed in time,
order and other calls. No reference words entered this measurement.
