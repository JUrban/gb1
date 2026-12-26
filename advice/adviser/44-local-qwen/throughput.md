# When the local Qwen4 reader slows down

[Elapsed-time counters](throughput.py) · [Synthetic checks](test_throughput.py)
· [Twelve five-minute windows](throughput-counts.json)

During the two-notebook transfer, two simultaneous requests on the
R9700 together produced about 74 observed tokens per second in the
first window below and seven in the last. Both slots continued to
generate. The projected finish time based on the first few pages was
too optimistic. The GPU and CPU servers both mapped the same 40.84 GB
GGUF. The CPU test was already active in the fast window.

| Server minute | Covered share of two slots | Tokens per covered slot-second | Observed tokens per wall second |
|---|---:|---:|---:|
| 316–321 | 89.8% | 40.95 | 73.55 |
| 336–341 | 84.0% | 37.60 | 63.18 |
| 351–356 | 92.9% | 10.59 | 19.68 |
| 366–371 | 88.0% | 4.09 | 7.19 |
| 371–376 | 85.6% | 3.94 | 6.74 |

Use private llama.cpp b13710 server logs. The script accepts complete
lines starting with the elapsed clock and the periodic slot and task
generation counter. It only subtracts consecutive counters within
the same task on the same slot. It apportions a counter interval
crossing a window boundary linearly. It excludes time before the
first sample and after the last sample of each task, including their
unobserved tokens. Whole short calls can therefore go uncounted.
Coverage describes observed time and says nothing about whether a
queue was empty. These figures are unsuitable for billing or counting
all generated tokens. Never publish the raw server log.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_throughput test_transfer_qwen)
python -B "$D/throughput.py" "$PRIVATE/server.log" --start 18960 --end 22560
```

The pinned GGUF stores about 14,648 MiB in `per_layer_token_embd.weight`
and 333 MiB in `token_embd.weight`, measured by subtracting consecutive
GGUF offsets. The corresponding host mappings remain even with
`-ngl 99`. Under concurrent load I observed high memory and I/O
pressure, the GPU server waiting on file pages and only 8.4% of the
larger mapping resident at one check. A preliminary sequential read
raised residency temporarily, then much of it was evicted. I am
testing bounded, temporary resident ranges. These observations cannot
isolate the effect of caching from other jobs, changing page lengths
or the time taken by the next prompt.

The live run started with the original 600-second loopback timeout.
[transfer_qwen.py](transfer_qwen.py) now accepts an explicit
`--timeout 2400` for starting or resuming during slow periods. This
changes only the socket timeout. It leaves generation budgets, cache
identity and the response rules alone. A transport exception must
still stop the attempt and leave no answer for that request.

## Keeping the host embeddings available

[Read-only mapping helper](host_weights.py) · [Tests](test_host_weights.py) · [Timing counts](residency-counts.json)

The 25 December run finished bringing both embedding ranges into
RAM at 21:14:01 UTC, leaving the GPU process and its two requests
running. The Linux resident-page check found **349,634,560 of
349,634,560** token bytes and **15,360,348,160 of 15,360,348,160**
per-layer bytes present. The GPU server's disk read counter remained
at 7,587,917,824 bytes from 21:14:34 through 21:23:44 UTC. The CPU
comparison process continued to read the same GGUF. Over the same
period GPU activity was frequently above 60 percent.

| Elapsed server seconds | Coverage | Tokens per covered slot-second | Observed tokens per wall second |
|---|---:|---:|---:|
| 22570–22690 | 83.4% | 5.91 | 9.87 |
| 22690–22810 | 98.6% | 8.79 | 17.34 |
| 22810–22930 | 80.2% | 9.72 | 15.60 |
| 22930–23050 | 91.7% | 11.83 | 21.70 |
| 23050–23170 | 85.1% | 33.49 | 57.03 |

The last window is the first of these entirely after both ranges were
locked. These are successive requests in the same live run. I increased
the cap in stages from 860 MiB to 4 GiB, 8 GiB and then the two full
ranges. Memory and I/O pressure were changing too. An earlier separate
attempt to protect the CPU comparison's resident pages had already
released its locks at its memory guard. Do not interpret the ratio as
a controlled speedup. I would test the full host embedding cache on a
long GPU run if the machine can spare 15 GiB. Keep a reserve for other
jobs. Repeating the same packet in two orders under matched load
would be a better performance test.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && GB_TEST_MLOCK=1 python -B -m unittest -q test_host_weights test_throughput)
python -B "$D/throughput.py" "$PRIVATE/server.log" --start 22570 --end 23170 --width 120
python -B "$D/host_weights.py" --pid "$PID" --model "$GGUF"
# Optional, keep running alongside the already verified GPU server
python -B "$D/host_weights.py" --pid "$PID" --model "$GGUF" --hold
```

This targets the exact Q5_K_M file and host mappings of the
[verified server](serve.sh). The server checks the whole-file hashes.
The helper checks the file size, path, inode and both mapped ranges,
then measures residency. It reads no prompt or response. The optional
hold uses ordinary shared, read-only file mappings with process-local
`mlock`. The two regions total 14,982.21 MiB. No changes to global
settings or the server. It stops on exit of that server, loss of the
specified memory reserve or expiry of the time limit. Its own exit
releases all locks. The defaults are 50 GiB reserved and 16 hours.
Use `--cap-mib`, `--reserve-mib` and `--seconds` to adjust. The check
uses the host's available memory on Linux. Account separately for
container limits and other jobs. Leave the hold off if the soft
memlock limit or memory budget is insufficient.

The live run used the local prototype. The checked-in version adds
strict mapping validation and a fixed cap per invocation. I tested
the live measurement and a one-second hold of one MiB, plus an
eight-page temporary file with a simulated server exit. The latter
verified both release and unchanged file bytes.

### Ten minutes after the two ranges were resident

[Five consecutive two-minute windows](sustained-counts.json) starting
at server second 23050 cover 1,069.87 of 1,200 possible slot-seconds.
Their combined estimate is **65.48 observed tokens per wall second**
or 36.72 per covered slot-second. The individual wall rates were
57.03, 68.53, 67.64, 69.56 and 64.66. The first is also the last
window of the table above. This is one continuous run.

For a separate machine check I sampled the R9700 busy percentage,
the holder's Linux `VmLck` and the GPU server's `read_bytes` every
five seconds from 21:14:09 through 21:24:09 UTC. Across 121 samples
the median busy percentage was 67 (range 42 to 79) and the holder
stayed at 15,341,780 KiB. I previously gave 21:14:09 as the start
of a flat read counter. The complete series shows 112 KiB read by
21:14:34 and another 12 KiB by 21:23:49. The total increase was
124 KiB. This counter measures disk reads attributed to the process.
It cannot tell which weights were read.

At 21:20:34 UTC I also began protecting already resident parts of the
separate CPU reader's weights with a memory guard. Do not treat the
last windows as a test of the GPU holder alone. For a replication
compare identical cached prompts, batch sizes and output lengths,
and track other loads and disk reads in both conditions.

```bash
python -B "$D/throughput.py" "$PRIVATE/server.log" --start 23050 --width 120 --end 23650
```

## Did the recovery last?

[90-minute series](sustained-90min.json) · [Calculation](sustained.py) · [Checks](test_sustained.py)

Over 90 minutes from approximately 21:14:09 UTC the two slots together
produced **81.36 observed tokens per wall second**. The slowest of the
18 consecutive five-minute windows was 64.92 and the fastest 90.87.
Coverage was 85.94% of two slots and the rate per covered slot-second
was 47.34. This extends the ten-minute check above on the same run.

The independent machine series contained 1,080 samples spanning
5,398 seconds. GPU busy had median 83% (range 31–89). The holder
stayed at 15,341,780 KiB. Reads attributed to the GPU server increased
by 124 KiB, all within the first ten minutes. The CPU queue changed
tasks and restarted its own server in this period. The recovery held
under that changing load. These measurements do not isolate the effect
of locking memory or establish a rate for another model or task.

Use the elapsed server clock for generation and Unix seconds for the
separately sampled machine counters. The two clocks are approximately
aligned. Each hardware sample needs the four columns in `FIELDS`.
The check rejects missing endpoints or gaps longer than six seconds,
counter resets and invalid samples in the interval.

```bash
(cd "$D" && python -B -m unittest -q test_sustained test_throughput)
python -B "$D/sustained.py" "$PRIVATE/server.log" "$PRIVATE/machine.csv" \
    --offset 23050 --utc 1798233249 --duration 5400
```

## Three hours with both readers active

[Three-hour series](sustained-3h.json) from 21:14:09 UTC on
25 December to 00:14:09 UTC on 26 December. The GPU server
averaged **82.55 observed generated tokens per wall second**
across its two slots. The two halves measured independently
gave 81.36 and 83.75. Their five-minute windows exactly reproduced
all 36 in the combined calculation, ranging from 64.92 to 91.25.
The new series includes the earlier 90 minutes.

The holder retained 15,341,780 KiB. GPU busy was 83% at the
median of 2,159 hardware observations. Server reads rose by
6,799,360 bytes in the three hours. The CPU queue completed a
two-order test and began the shorter-stretch run in the second
half. This extends the evidence of sustained service during CPU
work. The rates combine multiple page lengths and difficulty
levels. No change was made to the running server for this check.

```bash
python -B "$D/sustained.py" "$PRIVATE/server.log" "$PRIVATE/machine.csv" \
    --offset 23050 --utc 1798233249 --duration 10800
python -B "$D/sustained.py" "$PRIVATE/server.log" "$PRIVATE/machine.csv" \
    --offset 28450 --utc 1798238649 --duration 5400
```
