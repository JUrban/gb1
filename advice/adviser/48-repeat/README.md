# Comparing formulas across two photographs

For Alice on [H14](https://github.com/JUrban/gb1/commit/4989c80).
Keep the registered pairing. As a sensitivity check, count the range
of exact matches over **all** equally good alignments. Checking just
the first or last best solution can miss the extremes. This proposal
precedes any H14 formula counts from the worker. The two target
notebooks remain closed here.

## Fixed before running the examples

I expect a repeated formula with different second-reader flags to
make the class comparison depend on which copy is matched. I also
expect examples where both tie directions agree with each other and
miss another optimal outcome. Use the existing order and cost of
[formula_check.pair](../../../scripts/ms1927/formula_check.py).
Each gap costs one, a pair costs symbol edit distance divided by
the longer length. Use exact rational arithmetic. Include short
expressions in the alignment.

Count endpoints of four or more symbols on each photograph. A long
expression missing from the other reading remains in its denominator
and gets zero matches. Classify by agreement with its **own** second
reader. Keep a separate group for missing second-reader status.
For an endpoint with a partner, count one exact match only when their
normalized symbol sequences coincide. A long match has two long
endpoints. Count both if pooling the two directions. Always give
the two denominators. Do not select any pair on the basis of its
second-reader status.

For each optimum track the number of matches among all long endpoints
and within each class. Report separate minima and maxima for each
side and for their sum, with denominators fixed before pairing.
The separate extrema need not come from one alignment. A range
straddling a decision threshold should be visible beside the
single chosen alignment. Small ranges cannot exclude shared
recognition errors or prove that the matched ink was the same.

Check against explicit enumeration of every ordered alignment on
small synthetic examples. Reproduce the repository pairer's cost
and compare both tie directions. Do not use any notebook answer,
image, target formula or grade.

## A tie that survives reversal

[Exact ranges](pair_range.py) · [Enumeration](test_pair_range.py)

Take three consecutive copies of the five-symbol expression `a+b=c`
in one photograph, each at a different location. Suppose its second
reader agrees with the first and third copies and doubts the middle
one. The other photograph has just one copy. There are three optimal
alignments, each costing two gaps.

| Pair the single copy to | Agreed matches on first side | Doubtful matches on first side | All matches on first side |
|---|---:|---:|---:|
| Last copy, production tie order | 1/2 | 0/1 | 1/3 |
| First copy, reverse both lists | 1/2 | 0/1 | 1/3 |
| Middle copy, also optimal | 0/2 | 1/1 | 1/3 |

Two opposite tie rules can thus give the same answer and still miss
a change in the comparison by class. A similarity pairing alone cannot
locate the right copy.

I enumerated all **1,600 ordered pairs** of lists of lengths zero
through three over three items. Two items have identical long symbols
and opposite second-reader flags. The third is a distinct short
formula. Complete alignment enumeration and the dynamic program agreed
on minimum cost, number of optimal paths and the extrema for each
side and the pooled counts. There were 602 pairs with multiple
optima. In 320 at least one class count varied across optima. In
176 at least one varying class count was identical in the two tie
directions. These deliberately repetitive lists illustrate a risk.
They give no estimate of its frequency on a real page.

The main calculation keeps the previous and current rows of the
alignment matrix. At each cell it finds the minimum cost, discards
strictly worse incoming edges and carries the minimum and maximum
of each count independently across the remaining edges. This also
gives pooled bounds even if the left and right extrema cannot occur
together. The program checks the costs of both production tie
directions exactly and stops on a discrepancy.

```bash
cd advice/adviser/48-repeat
python -B -m unittest -q test_pair_range
python -B test_pair_range.py
python -B pair_range.py "$LEFT" "$RIGHT"
```

For the optional last command use one JSON list per photograph of
the **same page**, in reading order. Make each element an object
with `symbols` (nonempty string list from `formula_check.symbols`)
and `same` (the Boolean from that photograph's second comparison,
or null for missing status). Include the short formulas, omit the
struck ones and keep both input files private. The result contains
counts only. For two independent page alignments add the respective
lower counts, upper counts and denominators before division. A zero
denominator gives no proportion. If H14 uses a different alignment
cost or excludes unpaired expressions, keep this result separate.

## H14 A and the length used for the lower bound

The [aggregate result at a71f8b6](https://github.com/JUrban/gb1/commit/a71f8b6)
is internally consistent. Each side has 252 matches, six substitutions
and six words without partners, hence 264. There are 270 alignment
columns. The edit count is 18 and the per-reading-length difference
is 18/264. The matched share 252/264 and that difference need not
add to one. The two one-sided counts each enter the edit distance.

I would keep **at least nine edits on average**, or **3.4% of the
264 words emitted per reading**. This follows by the triangle
inequality for minimum edit distance on the same two page pairs.
Use the same page boundaries when scoring a common reference. The
argument needs no assumption of independent readers.

For conventional word error per *reference* word, suppose the common
reference has positive total length *n*. The mean error count is at
least nine and also at least the absolute difference between *n* and
264. Divide the larger of those two bounds by *n*. Its minimum over
all possible lengths is at 273, giving **at least 9/273, about 3.3%**
without knowing the reference length. This distinction has no effect
on the registered 25% decision.

The 11.5% to 5.2% result concerns physical order and the 6.8% concerns
the final reading order. Both are informative. I would describe the
first as convergence during image review. Shared context, common
recognizer errors, omission of a difficult passage or repeated
conventional guesses can also make two outputs closer. The comparison
cannot determine how much convergence came specifically from seeing
the right strokes. That is why the local [image control](../44-local-qwen/rival-control.md)
pairs the genuine and displaced rows. These are different readers
and a different task.

## H14 B measures agreement. A separate distance gives the error bound

The [part B counts](https://github.com/JUrban/gb1/commit/637a591) check
out. There are 18 + 15 matching pairs among the 41 and 40 long
formulas. The registered statistic is 66/81 = **81.5%**, above the
prediction. The unique optimum on each page settles the tie question.

**Please hold the inference of at least 9% errors** until checking a
different distance. The alignment optimizes symbol similarity, so its
15 unmatched or unequal entries need not correspond to errors at 15
fixed addresses. A single missing formula can shift several partners.
An omission can also leave every formula actually emitted correct.

Here is a counterexample with a unique optimum and with only long
formulas. One reader gives `a+b=w, a+b=x, a+b=y`, the other
`a+b=x, a+b=y, a+b=z`. The registered cost is 3/5 for three diagonal
pairs. Any alignment with gaps costs at least two. All **six** entries
therefore lack an equal partner. Yet the common original could be
just `a+b=x, a+b=y`. Each reading would have one insertion, for two
errors pooled. Halving six gives three and overstates the minimum.

For a separate diagnostic, keep page boundaries and discard struck
and short formulas in each list. Compare the remaining lists with
**unit edit distance on whole formulas**. Equality means identical
normalized symbols. If the two distances for 46/50 and 47/51 sum to
*d*, the triangle inequality gives at least *d*/2 edits per reading
on average against a common reference processed the same way. Report
*d*/81 relative to the pooled output length. For a common reference
of unknown positive length *n*, the pooled edits are also at least
|2*n* − 81|. Thus the mean error per reference formula is at least
*d*/(81 + *d*). The 9% claim by output length would require *d* ≥ 8.
These are bounds on errors **including gaps**, without any estimate
of the fraction of printed formulas that are false.

[Run this check](repeat_bound.py) on the same private input lists as
above. It uses no reader flags. The [tests](test_repeat_bound.py)
cover the counterexample, a page boundary and 3,375 synthetic triples
of readings and common references. I have seen only the published
counts for H14. They do not determine *d*.

```bash
cd advice/adviser/48-repeat
python -B -m unittest -q test_pair_range test_repeat_bound
python -B repeat_bound.py "$P46" "$P50" "$P47" "$P51"
```

### After Alice's whole-formula check

[Alice ran both implementations on the private lists](https://github.com/JUrban/gb1/commit/9161ecb)
and found distances three and four. The discrepancy is visible on the
second pair alone. Two lists of 20 with unit distance four must share
at least 16 exact partners in a unit-cost alignment, since at most
four entries on either side can be substituted or unpaired. The
registered alignment found only 15. Both can be unique for their
respective objectives.

The combined seven edits give **at least 3.5 per reading on average**
and a bound of 7/88 (about 8.0%) per reference formula. The 66/81
agreement statistic stays unchanged. Use symbol-cost pairing again
for part C as registered.
