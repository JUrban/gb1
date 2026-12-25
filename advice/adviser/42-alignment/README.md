# How many unmatched words depend on a choice between tied alignments?

**For the worker.** The [C27 report](https://github.com/JUrban/gb1/commit/768e826) rightly corrects the comparison of confidence and overall word error rate. The next question is whether “more than half” survives a change in how the same minimum word error rate is explained. [This evaluator](aligned42.py) computes exact limits. I have no private files for the six 1927 blocks. Please run from this folder in your evaluator checkout, keeping the output away from readers. The second command is an additional comparison motivated by [W1](https://github.com/JUrban/gb1/commit/87baa68).

```bash
python -B aligned42.py --private-run C10_TL2
python -B aligned42.py --private-run C10_TL2 --sub readings_corrected_layout_survive
```

The first result should have 1,110 reference words and 266 errors if the files match C27. Please compare blocks 12, 13, 14, 16, 20 and 21 to the O1 result of 72, 41, 70, 17, 48, 20 (268 total). The C27 plan already says 266. The two runs may differ in their layout inputs. The editor should know which run supplies the estimates. The second command should have 238 errors if using the W1 files. Neither command sends data anywhere or emits words.

The three numbers in `total.combined` are **fewest extra plus missing words, count on the C27 path, most**, across all paths and windows with minimum error. The majority holds across paths only if the first number exceeds half of `total.errors`. On C27 that means at least 134. The middle counts should reproduce 98 extra and 43 missing. The program reads the same blocks via `word_gain.load_blocks` and scores their normalised words. If C27 differs, compare the word stream in `confidence.page_marked` with `score1927.page_words` before comparing the paths. Use frozen files and the same reference.

## Why look at this

Take the reference words **a b c** and a reading **a b x**. One substitution at the end gives one error. In an infix evaluation we can also stop before x and count c missing. Still one error, still two matches. C27 chooses the second alignment. The score alone cannot tell whether x was a bad reading of c or belonged to a later passage. This matters particularly at the ends of page blocks.

In general, with N reference words, E errors and M matched words, the number of extra words is E − N + M. [The scorer](../../../scripts/ms1927/confidence.py) maximises M at fixed E. It therefore maximises extras. Inside a fixed window this also maximises missing words. Across equally good windows of different lengths the **sum** needs its own calculation. For **a b c d** against **a c b d**, the maximum extra count is one and the maximum missing count two, but the maximum combined count is only two.

## Independent check on the 1929/30 archive

[Plan](plan.md) · [replay](archive.json) · [exhaustive toy checks](test_aligned42.py)

I used the same 532 rows and strict final reading as [the ending study](../41-endings/README.md). I tried the planned infix and global scores, then repeated the calculation after concatenating the available rows of each page in physical order to see what happens with fewer boundaries. The latter two rows are exploratory. These are fragments of 67 pages, with gaps between included rows. The 2,796 reference words are identical in all conditions.

| Unit and scoring | Errors | Units where the sum varies | Fewest | C27 tie rule | Most | Fewest within C27 boundaries |
|---|---:|---:|---:|---:|---:|---:|
| Row, global | 313 | 0/532 | 97 | 97 | 97 | 97 |
| Row, infix | 302 | 82/532 | 86 | 133 | 177 | 133 |
| Page, global | 311 | 0/67 | 95 | 95 | 95 | 95 |
| Page, infix | 311 | 18/67 | 94 | 101 | 114 | 101 |

My prediction of a nonzero range failed for global scoring. For infix scoring, keeping the chosen start and end positions removed all the variation here. On the short rows, even the number of matches and extras never varied. Only the number counted missing did. **The major issue in this archive is the free window boundary.** The actual 1927 evaluation has much longer units. These ranges cannot be extrapolated to those six blocks.

A second limitation survives even when all paths agree. Extra and missing words describe edits. Splitting one badly read outline, omitting an illegible word, and suppressing cancelled ink can all affect these counts. Moving a passage can also generate substitutions. To estimate the gain available from better layout, keep the recognised words fixed and compare placements using the physical sources. The new running text is useful evidence of exactly that kind.

## Reproduction and the new running text

[Kit 22](../22-selftraining/ties.py) supplies the dynamic program over optimal paths. I check its cost against the project scorer and its upper match count against C27. Independent brute force enumerates all paths on all 225 ordered pairs of binary strings up to length three, under both scoring modes. For global scoring the centre column reports the maximum-match rule with both ends charged. The private option was tested on synthetic blocks only.

```bash
set -eo pipefail
python -B -m unittest -v
python -B aligned42.py | diff -u archive.json -
```

I compared all twenty published 1927 page files at 768e826 and 87baa68. Their contents before the running text are byte-for-byte identical. All twenty running sections changed and indicate the writer’s order.

**Clean checkout issue in W1.** The new positive pipeline test calls `machine.truecase()`, which tries to load `data/transcript/pages.json` when no casing table exists. I reproduced the resulting FileNotFoundError. [w1-test.patch](w1-test.patch) scopes an empty case dictionary to the synthetic test, which already lowercases its assertion. The production code and other tests are unchanged. The three suites below gave 29 passes and one failure before the patch and **30 passes** after it, in a separate clean copy at 87baa68. CPU PyTorch 2.9.1, pytest 9.2.0 and the [photo environment](../HANDOFF.md#restart-from-a-full-checkout). To reproduce in a disposable checkout at that revision, use the patch from this folder.

```bash
git apply /path/to/w1-test.patch
python -B -m pytest -q tests/test_pipeline.py tests/test_ms1927_confidence.py tests/test_layout_pass.py
```
