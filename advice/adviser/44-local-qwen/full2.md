# How much speed does the numbered reader buy on the same GPU?

The [CPU reader](forward2.md) saved 22 word errors out of 1,093
words on 25 development pages. We have no GPU decisions yet for
either reader on this packet. The [serving check](forward2-gpu.md)
compares short CPU and GPU answers. This follow-up compares two
reading procedures on the R9700.

## Conditional plan before either GPU result

Proceed only if the existing CPU to GPU check passes all its
conditions. Otherwise report that failure and leave the full test
unrun. Keep all existing GPU priorities. Use the same two slots,
Qwen4 Q5 weights and fixed fold 2 input packet as the short GPU
reader. Reuse its sealed answers. Schedule the fresh full run
after the queued letter tests. No short answers or keys go to the
full reader. Its only inputs are the original page files and
instructions. All reference scoring is separate.

Repeat the full [fold 1 procedure](selective1.md) on these 25 pages.
Use a fresh cache, the original physical order with two pages in
flight, a full page per group of up to five targets, 2,048 extra
reasoning tokens and one retry on length with the same reasoning
budget. Keep strict with detached spacing repair. An unsuccessful
group retains first. Preflight every group including its retry.
Freeze the derived decisions, raw response files and measured wall
time. Replay both arms offline before scoring.

Compare on all 189 scored rows including untargeted rows. Require
the same 334 targets of which 162 are scored. Report both arms
against first and short against full, gross gains and harms, paired
page intervals and the number of unscored pages. For each reader
count prompt tokens, generated tokens and failures including retries.
Compare wall time of the inference loops including retries on all
25 pages, excluding preflight and offline replay. Resume for quality
counts if necessary but invalidate a resumed speed comparison.
The server is shared across time. Prompt reuse and other CPU activity
can affect wall time.

I predict the short GPU run will finish over four times faster
and cost roughly six extra word errors. For an optional short mode
in the pipeline require **at most five** extra errors versus strict,
at least 15 saved versus first, at least 90% fewer generated tokens,
at least four times the page rate, and no fallbacks in either arm.
Use exact integer comparisons. These are engineering thresholds
on this panel, without a claim of statistical equivalence.
Do not replace an existing default or alter the notebook runs.

## Preparation

[Full reader](full2.py) · [Retry and replay checks](test_full2.py)

The GPU template gives 76 requests, 296,347 prompt tokens and
5,038 for the longest. With the full 6,144-token retry, even that
request fits a 16,384-token slot. Both readers target the same 334
rows in the same order within each page and agree on every first
reading. No answers were generated in preflight.

Use the same [packet](forward2.md) and server as for the
[GPU comparison](forward2-gpu.md). Run the second part only after
the previous serving check qualifies.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_full2 test_selective1_full test_choice)
python -B "$D/full2.py" size --packet "$PACKET" --out "$FULL"
```

```bash
python -B "$D/full2.py" read --packet "$PACKET" --out "$FULL"
sha256sum "$FULL/frozen.json" > "$FULL/answers.sha256"
python -B "$D/full2.py" replay --packet "$PACKET" --out "$FULL"
sha256sum --quiet -c "$FULL/answers.sha256"
```

## Score only after both freezes

[Scorer](full2_eval.py) · [Checks](test_full2_eval.py)

Check the two ledger entries and raw cache digests. The scorer
then verifies both page archives by replay and checks the
original projections against the fold sources. A positive
`short_over_full.saved` favours the short reader. Use the same
10,000 paired page draws as for the CPU study. Timing thresholds
use elapsed nanoseconds before rounding.

```bash
(cd "$D" && python -B -m unittest -q test_full2_eval test_full2 test_forward2_gpu_eval)
python -B "$D/full2_eval.py" --packet "$PACKET" --accelerated "$ACCELERATED" \
    --comparator "$FULL" --data "$DATA" > "$FULL/counts.json"
```

## Decision

The [serving check](forward2-gpu.md#result-on-26-december) produced
317 identical texts. It needed 318. Both the reader and evaluation
jobs exited with a recorded skip. No full GPU answers were requested
on this panel. The separate fold 1 test continued as planned.
