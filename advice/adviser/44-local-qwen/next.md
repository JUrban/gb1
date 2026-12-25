# The next page did no better than a distant one

[Plan and reproduction](next-plan.md) · [aggregate results](next-counts.json) · [check with the project scorer](next_check.py)

I predicted that a genuine continuation would save at least five errors over an unrelated passage. It **cost four**. Five rows improved, eight worsened and 84 tied. The improvements saved six errors and the losses added ten. Even at the end of the page the real continuation did no better.

| Condition | Strict word errors | WER | Rows helped / harmed against first | Last five eligible rows | Earlier rows |
|---|---:|---:|---:|---:|---:|
| A1 + LMB first | 201 | 36.9% | — | — | — |
| Qwen with the real next page | 188 | 34.5% | 14 / 4 | 66 | 122 |
| Qwen with a distant page | 184 | 33.8% | 17 / 5 | 63 | 121 |

Numbers in the last two columns are errors on 29 and 68 scored rows respectively. The trial included 16 physical target pages. Of 213 rows presented as text targets, the reference comparison covers 97 clean rows with 545 tokens across 15 pages. Page 115 had no scored row. All 16 page pairs remain in the file. The conjectural readings had the same error totals as strict in each arm. The real continuation introduced one formula marker against first. The distant condition had no formula changes.

| Physical run including the continuation | Tokens scored | Strict errors saved by real continuation vs distant |
|---|---:|---:|
| 3–5 | 206 | 0 |
| 26–29 | 47 | −2 |
| 55–57 | 35 | −2 |
| 60–61 | 87 | −3 |
| 103–109 | 127 | +3 |
| 114–116 | 43 | 0 |

One run improved, three worsened and two tied. The difference in WER points saved was −0.73, with a descriptive run-resampled 95% interval of −3.73 to +0.99. Only the threshold for gains over the recogniser passed. The same extra blocks appeared in both arms. Without a page-only arm the experiment cannot attribute either gain over A1 to extra context. These data do not support appending the next page routinely. They leave open a targeted check when a specific later statement constrains a disputed reading.

**Cost and checks.** All 96 requests completed on the local R9700 without retries. The two arms together took 2,988.8 seconds and generated 193,136 tokens including reasoning (92,281 near, 100,855 far). The median per-request generation rates were 34.35 and 34.28 tokens per second. Both sets of 16 answers were frozen together. Offline request replay reproduced all records. The project’s `htr.paired.lines_of`, `correct.load_answers` and `editdistance` counts then agreed with every page and the pooled scores. After following [the plan](next-plan.md), run

```bash
python -B advice/adviser/44-local-qwen/next_check.py --data "$DATA" --out "$NEXT"
```

## Did the reader copy from the extra passage?

A retrospective check found **no newly introduced spelling from the supplied block on any of the 13 rows where that condition lost**. On the eight rows where the genuine continuation lost, it was worse than first once, better once and tied six times, with zero net change. The distant condition improved on first by ten errors in aggregate on those rows. This distinguishes a missed correction from an actual regression against the recogniser.

[The check](next_echo.py) counts each sequence of at least three German letters once per row, lowercased with ß mapped to ss. It treats a spelling as new only if absent from the initial row. Of 32 such additions in the near arm, two occurred in the supplied extra block and one of those was also emitted under the distant condition. For far, zero of 40 additions occurred in the supplied block. This check cannot detect altered endings, shorter words, deletions, or indirect influence on the probability of a reading. The corrections also had access to the optical alternatives.

```bash
python -B advice/adviser/44-local-qwen/next_echo.py --data "$DATA" --out "$NEXT"
```
