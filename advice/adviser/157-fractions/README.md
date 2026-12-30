# Study 157 · Which three digits would a scholar ask to see?

**Look at the numerator first.** On [40.07](../../../edition/pages/p040.md)
the edition prints `(½, 3/[4]) → ⅝` and `⅝ → 3/[4]`. With the
numerators given, the intended argument requires both fours even
when **all 24 denominators** in the last three rows are hidden.
If the first 3 could be a 7, then `(½, ⅞) → ⅝` is a valid rival.
A reader looking only at the smudged feet of the two digits could
miss the most informative question.

Keep the brackets. The proof tells us what works. A writer can still
slip, and a photographic comparison below changes with the examples.
These are familiar development pages, with no changes to the edition
or benchmarks. [Plan](plan.md) at `3c8abc83`, [marks](digits.tsv) at
`39ef5eb4`, worker through [H113](../../../notes/NOTEBOOK.md) at `f99f1a49`.

## The argument with every denominator missing

Follow [the worker's L28–29](../../../annotations/scholar_loop/ms2930/ledger/c10/checks/make_ledger.py)
on the nine points from 0 to 1 in eighths. Keep 40.02–03, the layout,
integers and numerators of 40.04, 06 and 07. For every fraction allow
any denominator in 2, 4, 8 larger than its numerator. Even a repeated
fraction can change independently. [Study 10](../10-hertz-reply/README.md)
varied the extra premises but fixed the return arrows.

| Conditions, cumulative | Possible tables | Digits forced /24 |
|---|---:|---:|
| Proper fractions | 204,073,344 | 4 |
| Derive all increasing implications and no decreasing ones | 323 | 11 |
| Every rule indispensable | 8 | 14 |
| Through row 04 also give exactly the quarter grid and its increasing implications | 2 | 22 |

**All 323 already agree on both disputed digits.** Starting at ½,
one must reach ⅝ without ever reaching ⅜. Only one rule can introduce
⅝ given the numerators. It cannot require ⅜. The return from ⅝ cannot
lead down to ⅜ either. With the rest of the table given there is one
solution for the bracketed pair. I expected the return to constrain
its digit more strongly. Both are forced at the same stage.

[One solver](table157.py) represents a rule by the truth assignments
it excludes out of 512. Collectively the rules must exclude exactly
the 502 assignments that violate increasing order. Independence means
each rule excludes some assignment that satisfies all the others.
A [second solver](audit157.py) parses the two wave-one transcriptions,
starts from each point and repeatedly applies the rules. It checks
deletions separately. Both give 323 and the same eight survivors.

**Stress test.** Changing exactly one of the 24 numerators to a different
odd digit below eight gave 72 searches, each reopening every denominator.
Thirty changes allowed exact closure, 13 also allowed independence. Only
the 3 to 7 change at slot 18 altered either bracketed answer among the
independent tables. The return still gave ¾. This assumes correct rule
boundaries and a finite grid. It does not cover simultaneous numerator
errors or a missing rule.

## How to spend three checks

Number just the fractions from left to right starting at 1, continuing
through all three rows. The eight independent tables contain the same
rules as sets. One may exchange the first sequent of 04 with the
first of 06, exchange their second sequents separately, or reverse
the two premises leading to ⅜. Each choice is binary.

| Check | Position | Published denominator |
|---|---|---:|
| 1 | First fraction of 04, before the first arrow | 2 |
| 3 | Third fraction of 04, before the second arrow | 4 |
| 12 | Fifth fraction of 06, first premise leading to ⅜ | 4 |

These positions distinguish **all eight** readings without seeing
their values in advance. There are 32 such triples and no pair suffices.
Ask for 1–4 and 12–13 to tolerate one missing reply. Six is minimal
for that guarantee. A wrong reply can still mislead. With the extra
quarter-grid condition, 12 or 13 alone suffices.

### Simulating a tiny handwriting gallery

After seeing the survivors, try all 384 ways of naming one clear 2,
one 4 and one 8. This assumes access to a correctly labeled example
of each. Exclude those three and the two bracketed digits from accuracy.
Give the three answers to the proof search. Compare each remaining digit
to the examples, then sum those similarities over each surviving table.

| Method | Mean matches /19 | All 19 right /384 |
|---|---:|---:|
| Nearest image | 16.36 | 68 |
| Also require proper fractions | 17.09 | 88 |
| Uniform choice among surviving tables | 16.08 | 121.25 expected |
| Highest total image similarity among survivors | **19.00** | **384** |

The answers alone selected a unique table only six times. Preserving
aspect ratio also gave 384 complete matches in the combined test.
**A simpler convention works here too.** Among the eight, no eighths
in 04 plus writing joint premises in ascending order selects the same
answer without any digit images. All trials reuse one table. This
cannot establish a general advantage or a new transcription rate.

## What the photograph supports

I marked boxes myself knowing the readings. Compare blurred 32 × 32
ink masks by cosine similarity. With each row in turn excluded from
the gallery, both nearest and class mean matched all 22 unbracketed
digits. Restricting to proper fractions and adding the proof gave no
gain. With other clear digits supplied, 04, 06 and 07 had 1, 2 and 1
legal readings respectively. Neither scoring rule tied.

* Both methods chose 4 twice. Nearest retained those choices in all
  25 common box shifts up to two pixels per axis. It matched 20–22
  clear digits. With just one example per class from 04 and 06, 104
  of 140 selections gave two fours and 25 gave two eights.
* Use only [39.17](../../../edition/pages/p039.md) on another photo,
  where ¾ and ⅞ occur together. For the binary 4/8 task the same
  normalization matched 15/16 clear digits and gave **4, 8**. Keeping
  aspect ratio gave 16/16 and **4, 4**. For the nine 3/7 numerator
  contrasts it got 7/9 and 6/9. Slot 18 switched from 3 to 7.
* **For Alice.** [Section 1b](../../../reports/hertz_checks.md#L78)
  reports 6 twos, 7 fours and 9 eights on the 22 agreed cuts. The
  [edition](../../../annotations/formulas/p040.tsv) and both later
  wave-one texts give **6, 8, 8** after excluding slots 18 and 21.
  Reconcile the original cut IDs before using that tally. The discrepancy
  alone cannot identify an erroneous reading. The earlier isolated
  reader leaned toward 8 twice.

## Can the reader find the table?

Separately apply [156](../156-arrows/README.md) unchanged to the
two full leaves 38–39 and the top 1,300 pixels of 40. Include the blank
bottom margin. Score [live sequent arrows](arrows.tsv) one-to-one.
The fixed size found 17/35. The scaled detector found 33 in 53 peaks,
all within 15 pixels horizontally and 10 vertically. Requiring possible
letters on both sides kept 32 in 36 peaks. Two extras were in the drawing
on 38. The search found the formula beside prose at [38.06](../../../edition/pages/p038.md#L68),
present in a note but absent from the scholar loop's T/M row text.

The two misses were the third arrows of 40.06 and 07. One is exactly
the arrow into ⅜. The denominator experiment supplied the layout.
For the next scholar packet, try asking which of two adjacent premises
comes first, with a full row visible. Include examples in reverse
numerical order and allow “missing arrow” as a reply. Score the order
and the number of invented signs, even when the argument works.

## Reproduce

Use [132's environment](../132-proof-bars/README.md#reproduce) and
the original photographs. Run from this directory.

```sh
export OPENBLAS_NUM_THREADS=1
for task in locate table audit numerator digits parallel questions test
do
    python -B "${task}157.py"
done
```
