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
