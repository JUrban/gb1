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
