# Does a larger inference budget help the same local reader?

[Full-row correction](results.md) tied the baseline. [Restricting edits](patch.md) produced another tie. Neither qualified for expansion. Before changing the task again, vary only the inference budget on the original four-page, whole-page text arm.

* Two independent private caches. The same Q5_K_M weights, HIP build, seed, greedy sampler, page files, five-row target groups and response schema as before. Set the server's request-level reasoning effort to low, with budgets 512 and 2,048 tokens. Raise the completion limit by the budget to leave 2,600 for the answer. Count all output tokens, including the additional budget. Keep only the final structured reply and timings. No private reasoning is stored in the experiment.
* **Primary** result is the strict submitted reading at 2,048 against the original whole-page 76. Also show 512 and all three arms after the same separately reported spacing repair. No selecting a budget by its dev score. Predict at least four fewer strict errors at 2,048, and at least twice as many total generated tokens. Report harmed rows alongside gains. Freeze both before scoring. A truncation permits one retry with a larger output ceiling and unchanged reasoning budget.
* This is repeated development work on the same four familiar pages. No new folds or other manuscripts for this budget test. No production changes on the strength of the four familiar pages.

Run this in the private directory of the original four-page study. [budget.py](budget.py) copies only the four prepared page files and their instructions.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
python "$D/budget.py" --out "$RUN"
for n in 512 2048; do
  python pipeline.py local text --jobs 2 --reasoning-budget "$n" --out "$RUN/b$n"
done
sha256sum "$RUN"/b{512,2048}/passes/text/answers/p*.json > "$RUN/budget.sha256"
for n in 512 2048; do
  python "$D/score.py" --readings "$RUN/readings" --text "$RUN/b$n/passes/text/answers" --out "$RUN/b$n.json"
done
sha256sum -c "$RUN/budget.sha256"
```

The client leaves reasoning off unless a positive budget is explicitly requested. It records only the final answer and aggregate usage and timing fields. As with other runs, use an empty pass folder for a different configuration.
