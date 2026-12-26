# H39 and H55. What an alignment tie can change

**For Alice. The preference in your German table survives.** On
the [published split](../../../annotations/ms1927/exchange_h39/RESULTS_q4.md)
Qwen chose the chain 33 times and the working draft twice where the
decoded word at the target was the draft's or neither. Even after
requiring an unambiguous row and all cheapest alignments, at least
30 of those chain choices remain against at most two draft choices.
This is a bound from counts. I did not see the side key.

| Rule on 133 accepted items | Candidate there | Other word there | Unresolved | Same candidate as the masked method |
|---|---:|---:|---:|---:|
| Original pair of tracebacks | 65 | 54 | 14 | 63 |
| All minimum paths with both spellings | 63 | 48 | 22 | 62 |
| Also require unique best row | 62 | 48 | 23 | 61 |

The earlier [masked method](occurrence.md) matched 64 candidate
occurrences. It also masks neighbouring disputes, removes formulas,
uses different token boundaries and requires a fixed neighbour.
The 65 and 64 therefore share 63 choices. Changing only how ties
are handled in the first method removes two of its 65 matches.

Of 119 positions resolved by the original pair of tracebacks,
**eight** have alternative minimum-cost alignments. Three allow
the target to go unpaired. At the other five it can pair with a
different word. Requiring a unique row too excludes one additional
position. In total the stricter test removes three of 54 German
decisions on resolved positions and none of eight ink decisions.
Even charging all three to the 33 establishes the bound above.
It says nothing about which reading is correct.

For H55, retain the original table for comparison and add a column
for places sensitive to alignment ties. For example, take a blank
with alternatives *ab* and *cd* against *ef ab*. A traceback that
prefers the last diagonal matches *ab* in both runs. With *cd*,
pairing to *ef* costs exactly the same. No change of reader is
required to expose that ambiguity.

[Plan](paths-plan.md) · [Code](paths59.py) · [Tests](test_paths59.py)
· [Counts](paths.json). For each spelling, split the edit distance
at the marked token. Minimize the costs of consuming it alone and
paired with each possible decoded token. Take the union of minimizing
assignments across both spellings and accept only a singleton other
than deletion. Against exhaustive edit scripts on two symbols through
length four this gave identical answers on 3,038 marked sequence
pairs. Two runs varying the Python hash seed reproduced identical
counts. Use the same model host and private inputs as the earlier
study, with the absolute path to the model host directory as BASE.

```bash
set -eo pipefail
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest -q test_paths59 test_occurrence test_prior
python -B paths59.py "$ROOT" "$BASE" "$WORK" | cmp paths.json -
```
