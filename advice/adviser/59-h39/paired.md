# Two Qwen passes on the H39 development panel

**For Alice.** The [ink](https://github.com/JUrban/gb1/commit/2757df4f)
and [German](https://github.com/JUrban/gb1/commit/35811978) tables
are ready for your scorer. Keep the 48, 23 and 64 subsets as in
your first report. The later context test remains separate. Please
keep the H55 sheet and permit a human reader to reject both alternatives.
Within each bin report whether the decoded upstream word already
matched the final choice where it can be located. The
[1929/30 control](../68-witness/host.md) gives a reason to do this.

All 540 replies passed validation. A stable choice requires selecting
the same spelling after the alternatives swap positions. Both orders
were checked offline before export.

| Qwen4 Q5_K_M | Stable word | Unclear both times | Neither both times | Changed answer |
|---|---:|---:|---:|---:|
| Ink and examples | 8 | 90 | 0 | 37 |
| German constraints | 61 | 33 | 2 | 39 |

| Group | Both chose same | Opposite | Ink only | German only | Neither chose a word consistently |
|---|---:|---:|---:|---:|---:|
| Potentially shared signs | 1 | 0 | 1 | 19 | 27 |
| Distinct signs among endings | 0 | 0 | 1 | 12 | 10 |
| Other disputes | 2 | 0 | 3 | 27 | 32 |

The [registered prediction](plan.md) for all 71 endings held.
German decided 32 times and ink three. The two agreed at the
only place both decided. For the [sign prediction](signs-plan.md)
ink decided on 2/48 and 1/23. Three decisions cannot distinguish
the groups usefully. In contrast, the [original H39 referee](../../../annotations/ms1927/exchange_h39/RESULTS.md)
abstained on 15/48 and 2/23. The current Qwen visual protocol
usually abstains in both groups. There is too little overlap to
infer accuracy from the absence of conflicts.

[Paired counts](paired.json) · [Reader settings](reader.md) ·
[Sign grouping](signs.md). The first export stopped before writing
a table because the parent folder was missing. I created it, reran
offline verification of the same sealed replies and fixed the issue
in aa316045. No inference was repeated or changed.

```bash
python -B by_signs.py "$WORK" compare | cmp paired.json -
```
