# The local editor found five of 158 suspect word positions

[Plan and replication](editor-plan.md) · [Results](editor-counts.json) · [Scorer](editor_score.py) · [Control for Alice](h-review.md)

The local Qwen4 editor proposed **19 places in 1,487 numbered output words**. Eleven places had no reference on their row. Eight were on scored rows, one apiece, with no invalid or repeated addresses. Only one of seven single-word proposals on those rows supplied the reference word at a previously wrong position. Two would change a correct word. The editor made no changes to any text.

| How a mark earns credit | Marks near an error | Precision | Mean hits with the same marks under rotations | Distinct bad positions found | Recall |
|---|---:|---:|---:|---:|---:|
| Exact word | 5/8 | 62.5% | 3.03/8 (37.9%) | 5/158 | 3.2% |
| Same row, within one word | 7/8 | 87.5% | 5.81/8 (72.6%) | 8/158 | 5.1% |

The prediction of at least 50% precision with one neighbour held. The exact-word rate exceeded the rotation mean by 24.6 percentage points, but there were only eight scored marks against the required 20. **The proposal rule did not qualify.** Widening the window added two observed hits and 2.78 expected hits under rotations. Rotations met or exceeded the observed counts in 10.5% of combinations for exact locations and 24.9% with one neighbour. These are sensitivity measures conditional on the rows chosen, no test of independent words.

There were 530 output words on 97 scored rows against 545 reference words. Of the 188 word edits in the [near condition](next.md), 143 substitutions and 15 extra words had an output position. Thirty omissions had none. A mark could cover more than one error with neighbour tolerance. Each covered position counted once for recall. This task does not measure the original H3 editor's ability to propose an omitted word or fix a block order.

All six runs finished in 274.8 seconds and generated 10,744 tokens. Frozen answers and prompts were checked against the strict text recreated from the earlier experiment, and the original source checks and 188-error baseline passed. The six runs were scored only after freezing the complete set.
