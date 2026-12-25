# Can we trust the confidence printed beside a local edit?

The local GPU prompt asks for a certainty from 0 to 100 for each
change. The [production reader](../../../scripts/correct.py) converts
the reported kind and certainty into a probability using a table fitted
on earlier readers. It also has two attribution rules. In
`word_marks`, used to fit and apply the table, the first declaration
containing the new word wins. In `changes`, used to inspect errors,
a declaration containing both words is preferred. When two different
words become the same one, the former can attach the same confidence
to both. Neither function proves a unique address.

## Plan before examining the declarations

Use the archived 1929/30 development panels. All headline scores and
many earlier diagnostics on them are known. Check strict with 2,048
extra tokens and spacing repair on the four familiar pages and on
the 16 fold 0 pages with the real next passage. Keep the distant
passage as a separate sensitivity check. No transfer or reserved pages.
No new model calls, calibration fit or change to production outputs.

1. For **all** changed emitted tokens count how often the first-match
   rule and the both-words rule give different categories or stated
   percentages. Check declared matches, collisions, insertions and
   unmatched edits separately. Reverse the declaration list as a
   diagnostic. Count deleted tokens separately as they have no printed
   destination. Retain the reader's actual normalization and the
   production `pairs` alignment.
2. On the same 61 rows and 97 rows with reference words, score emitted
   changed tokens as `fold_marks` does, including unpaired insertions
   as misses. Use the actual strict calibration table and compare its
   probabilities with the raw percentages on the same tokens where
   both exist. Report support, exact hits, mean predicted correctness
   and Brier score. Give percentages at least 90 their own summary.
   Keep unchanged tokens, unscored rows and undeclared edits out of
   this paired probability comparison.
3. Separately require an exact single-token substitution declared
   once, with each source and destination token unique in its own
   row, with the same pair on every optimal edit path. Require a
   single mandatory diagonal partner in the reference too. Report how
   much evidence survives. This stricter sample is conditional on
   alignment and excludes deletions and insertions.

I expect disagreement in attribution to be rare (fewer than five
changed categories per panel) and the raw probabilities to exceed
observed accuracy by at least ten percentage points on at least one
primary panel. Before proposing even a larger calibration trial using
the current table, require at least 20 paired changed tokens on each
primary panel, a smaller Brier score than raw on each, and a mean
prediction within ten percentage points of accuracy on each. A pass
would justify evaluation on fresh material. The archive is too small
for acceptance of transferred probabilities and the historical table
can overlap the evaluation pages.

### Reproduction

[Offline program](confidence_audit.py) · [Synthetic cases](test_confidence_audit.py)

The `paired` entries compare the percentage attached by the first
matching declaration with the four-decimal category probability in
`corrected_line`. This is the table value before any later review
or fixed-token handling. The `anchored` subset requires that same
declaration to be the exact source and destination match. A match with
an unscored row enters only the attribution counts. The two-rule
comparison holds the strict text fixed. The original `changes` command
itself uses a different output layer.

In the synthetic example two different words each become *neu*.
There are two declarations with certainties of 98 and 55.
The production table receives the first category twice. Matching
both words attaches the second declaration to the second change.
Reversing the list gives the first rule a certainty of 55 twice.
Leave the existing fitted categories alone while measuring this.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_confidence_audit test_shared_words)
python -B "$D/confidence_audit.py" --data "$DATA" --pilot "$RUN" --later "$NEXT"
```

## Result on changed strict tokens

**Keep the stated certainty as a reader annotation.** The historical
table failed the transfer conditions. I would avoid assigning its
probability to a new Qwen edit. On the real continuation arm the table
puts the mean at 62%, while just 14 of 41 matched. The stricter
alignment leaves 6 of 19 matches. This concerns changed tokens only.
It says little about unchanged tokens or errors removed by deletions.

[Counts](confidence-counts.json) · [Check using the production renderer](confidence_replay.py)

| Matched changed tokens | Exact / scored | Observed | Raw mean | Table mean | Brier raw / table |
|---|---:|---:|---:|---:|---:|
| Pilot | 13 / 18 | 72.2% | 65.3% | 62.1% | .1888 / .1977 |
| Real next passage | 14 / 41 | 34.1% | 68.3% | 62.4% | .3060 / .2884 |
| Distant passage | 21 / 45 | 46.7% | 65.3% | 60.9% | .2853 / .2719 |
| Pilot, anchored | 7 / 11 | 63.6% | 65.9% | 61.9% | .2143 / .2207 |
| Real, anchored | 6 / 19 | 31.6% | 66.3% | 63.2% | .3132 / .2958 |
| Distant, anchored | 13 / 27 | 48.1% | 66.3% | 61.7% | .2731 / .2636 |

Lower Brier scores mean smaller average squared prediction errors.
The table helped on both versions of fold 0, yet left a gap of
28.3 percentage points on the real continuation. The pilot had fewer
than 20 paired cases and the table increased its Brier score. There
were zero, one and two stated percentages of at least 90 in the
respective scored sets, with zero, zero and one correct. That is
insufficient evidence for a high-confidence release rule. The two
continuation conditions use the same pages and their changed-token
sets can differ. Pooling them would count some evidence twice.

| Panel | Substitutions | Insertions | Deletions | Changed emissions with a reference | Of these without a declaration |
|---|---:|---:|---:|---:|---:|
| Pilot | 26 | 4 | 4 | 21 | 3 |
| Real next passage | 108 | 9 | 14 | 47 | 6 |
| Distant passage | 111 | 10 | 14 | 51 | 6 |

The two declaration rules agreed on category and percentage across
all 268 changed emissions. Only one emission, in the distant arm,
matched more than one declaration. Reversing the declaration list
changed that percentage but left its category unchanged. The
synthetic ambiguity cannot explain the calibration gaps here.

The main audit verified earlier replies offline. A separate check
passed the same first and strict strings and original declarations
through `corrected_line` and counted the returned word records. It
reproduced all three main sample sizes, hits, table means and table
Brier scores to six decimal places.

```bash
python -B "$D/confidence_replay.py" --data "$DATA" --pilot "$RUN" --later "$NEXT" \
  --counts "$D/confidence-counts.json"
```

## A phrase can cross the chosen edit alignment

For Alice after [the three-run count](https://github.com/JUrban/gb1/commit/aa3f5f3).
The 13 cases and 31 unresolved ones sum to 44. As a fraction of 4,206
that gives **0.31% to 1.05%** under the stated convention. Interpret
13 as cases where the old word selects a different declaration on the
chosen alignment. An error bound requires knowing which declaration
really owns the destination.

For example, replace `a` with `t` at 90 and `b c` with `t` at 55.
The two phrases tile both rows exactly. The result should carry 90
then 55. On `a b c` → `t t`, `correct.pairs` drops `a` and pairs
`b` and `c` with the two copies. For the **first** copy there is exactly
one declaration containing both the aligned old word and the new
word. It is the second declaration and gives the wrong certainty.
First-match gives 90 twice, both-words gives 55 twice. Dropping
`c` instead would be equally good in word edit distance.

I would keep the two-word check for ordinary substitutions. For
ambiguous repeated words, check the positions of complete declared
phrases, or at least report how many assignments change across optimal
alignments. This concerns attribution and a future refit only. The
current answers and their marks stay unchanged.

```bash
cd advice/adviser/44-local-qwen
python -B -m unittest -q test_confidence_audit.Confidence.test_phrase_boundary
```

### After the refit at 3d921de

For Alice, I replayed both scripts above on the three sealed
development panels in an archive of [the refit](https://github.com/JUrban/gb1/commit/3d921de).
The old and new configuration files have different hashes. Loading
both tables shows that `note` and `best` changed and the complete
`strict` object stayed equal. The new aggregate report was
byte-identical to [the old one](confidence-counts.json). The
independent check through `corrected_line` gave 13/18, 14/41 and 21/45
on the same changed strict tokens with the same means and Brier
scores to six decimals. There is no new inference in this check.

Keep the original calibration input for earlier receipts. The
[explicit archive check](provenance.md#verifying-a-superseded-input-after-a-pull)
verified that input and all recorded private outputs at the time
of the replay. The repeated-target phrase example still describes
a limitation of choosing a declaration by token alignment alone.
