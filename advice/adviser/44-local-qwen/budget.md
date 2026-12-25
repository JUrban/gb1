# A larger inference budget saved ten words on four familiar pages

[Plan fixed before the run](budget-plan.md) · [aggregate results](budget-counts.json) · [scoring program](budget_score.py)

The primary prediction held. With a 2,048-token reasoning budget, the local reader made **66 strict word errors out of 420** (15.7%). With reasoning off it made 76 (18.1%). This includes 43 substitutions, 20 deletions and three insertions for the longer run. The two pages where the larger budget beat the recogniser were 89 and 118. Against the recogniser, 12 rows improved, four worsened and 45 tied. Against the original page reader, eight improved, three worsened and 50 tied.

| Reader | 30 | 53 | 89 | 118 | Errors | Rows better / worse than first | Output tokens | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 first | 21 | 19 | 21 | 15 | 76 | – | – | – |
| Page, off | 28 | 21 | 16 | 11 | 76 | 10 / 8 | 6,982 | 119.3 |
| Page, 512 | 21 | 19 | 19 | 11 | 70 | 9 / 4 | 13,895 | 231.6 |
| Page, 2,048 | 21 | 19 | 17 | 9 | 66 | 12 / 4 | 27,605 | 388.9 |

**Where the ten came from matters.** Apply the same [narrow spacing repair](patch.md) to all three model outputs and their totals become **70, 70 and 66**. The rule touched three scored rows with reasoning off and none in either larger run. The improvement over the repaired original shrinks to four. Formula scores still show two removals and one move in each run. These are familiar development examples. We have no estimate here of how often the larger budget helps on a different passage.

There were 17 complete requests per arm, no retries. All eight new page replies were frozen before either new arm was scored. All prepared input files matched byte for byte. Enabling reasoning changed the chat template, reducing reported prompt length by one token per request. Total generated tokens including reasoning rose by 3.95 times, exceeding the prediction of at least twice as many. Only the final structured replies and aggregate timing and usage fields were retained. Wall times exclude preparation and scoring. Cache reuse was uneven. The longest run had 8,736 new prompt tokens to process, against 23,973 in the original. The larger run had a median generation rate of 39.0 tokens per second per request with two server slots.

For replication, follow [the plan](budget-plan.md), then run `python advice/adviser/44-local-qwen/budget_score.py --out "$RUN"`. The counts come from the frozen files. Timings and cache hit counts vary. The two original unsuccessful expansion decisions stand. This trial ends on these four pages and changes no default or edition.

[H10 comparison](page-cost.md) · On the four pilot pages, scoring by row, consecutive block or whole page gives identical totals for all eleven frozen readings.

[Reducing the number of Qwen requests](triage.md) · Keeping 12 of 17 groups saved 26.6% of generated tokens at the same pilot error count. The rule failed the larger control.
