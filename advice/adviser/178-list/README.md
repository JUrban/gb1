# Study 178 · One labeled list number

**Use the handwritten 2 itself as the example of 2.** On list
numbers from other photographs this raised correct readings from
**15.9% to 89.8%**. Using the same label to help choose an example
of 4 changed that choice only once in eight trials. That switch
increased false 4s on the other list numbers.

## Eight trials on the same small set

[177](../177-choice/README.md) chose a formula 4 using eight subscript
2s as the only negative controls. Several list numbers then fooled
the reader. I took every one of the eight list 2s in [the text
sample](../176-shape/locations.md) retained in 177, one per trial.
The reader never scored the photograph that supplied the extra label.
This also removed the facing 8 on page 6 when using page 7, two 4s
when using page 53 and one when using page 79.

Every method sees three reference marks at reading time, one each
for 2, 4 and 8. The baseline selects 4 from the twelve older formula
labels and matches examples of 2 and 8 by size and thickness. With
the extra label, either repeat the selection of 4 with one more
negative photograph, or keep the original 4 and replace the example
of 2 with the list number. A control replaces it with a subscript 2
from page 83 or 93. Both gradient comparisons must agree on a unique
winner. Otherwise the reader skips.

These are expected percentages at the recorded boxes. Average the
eligible reference draws exactly within each of 177's two sources,
then weight sources equally and trials equally. Each trial tests
seven list 2s and six to eight 4s. The 56 list comparisons and
61 comparisons on 4s reuse **only eight distinct marks each**.

| Use of label | List 2 right | Wrong | Skip | Of all list 2s, called 4 | True 4 right | Wrong | Skip |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 15.9 | 51.6 | 32.6 | 29.2 | 76.1 | 0.9 | 23.0 |
| Reselect 4 | 15.8 | 51.6 | 32.6 | 30.4 | 77.9 | 0.8 | 21.3 |
| Use list 2 directly | 89.8 | 3.1 | 7.1 | 0.0 | 75.2 | 1.0 | 23.8 |
| Use subscript 2 directly | 62.8 | 18.7 | 18.6 | 9.9 | 73.9 | 7.1 | 19.0 |

The [plan](plan.md) required at least five points fewer false 4s
with at most five points lost on true 4s. Reselection failed. Direct
use passed, losing 0.95 points on true 4s. Every list example beat
the subscript control on other list 2s. The average hides a risk on
4s, particularly when the new example came from page 76.

| Source of list 2 | Reselected 4 | Other list 2s right with direct use | True 4s right at baseline | True 4s right with direct use |
|---|---|---:|---:|---:|
| 3.09 | 40.p2 | 92.9 | 76.6 | 71.9 |
| 7.11 | 40.p2 | 92.1 | 76.6 | 78.8 |
| 17.03 | 40.p2 | 84.3 | 76.6 | 78.8 |
| 53.23 | 40.p2 | 85.5 | 68.8 | 71.8 |
| 66.05 | 40.p2 | 87.9 | 76.6 | 72.6 |
| 76.13 | 40.p2 | 92.9 | 76.6 | 65.6 |
| 79.09 | 40.p8 | 90.7 | 80.4 | 82.9 |
| 108.12 | 40.p2 | 92.5 | 76.6 | 78.8 |

The old choice was position 2 in the page 40 table. Only 79.09
switched it to position 8. In that trial false 4s rose from 24.6%
to 33.9% under reselection. Direct use produced zero false 4s on
list 2s even when averaging over 25 shifts of the scored box. List
accuracy then averaged 89.8% against 16.1% at baseline. At center
the direct score was 85.3% with page 35 supplying the formula 8
and 94.4% with denominators.

**Limit the inference to list numbers.** On the lone 2 within a
sequence (89.08), direct use cut accuracy from 58.7% to 35.1%.
On the lone 8 (6.08), correct readings rose from 45.1% to 47.2%
but errors also rose from 14.3% to 28.8% as skips fell. This is
a retrospective test on familiar development photographs with
hand-located boxes and just three possible digits.

## Could an existing 2 do the job?

After seeing the gain I tried each existing 2 directly, without
matching size. The [control](sources178.py) fixes that example across
all eight trials, keeps the same scoring exclusions and 4, and
averages the same choices of 8. Results at center in percent.

| Source of 2 | List right | List called 4 | True 4 right | Best list score in hindsight |
|---|---:|---:|---:|---:|
| Six page endings | 14.4 | 29.6 | 76.0 | 77.1 |
| Subscript on 35 | 24.8 | 28.8 | 78.5 | 24.8 |
| Eight denominators on 40 | 48.0 | 11.8 | 75.5 | 91.7 |
| Eight subscripts on 83 and 93 | 62.8 | 9.9 | 73.9 | 89.1 |

Weight the subscripts on 83 and 93 equally by photograph as in
the main test. Other rows give each example equal weight. An
existing 2 can work very well, but the last column uses test
scores to find it.

**For Alice.** The two halves on [40.03](../../../edition/pages/p040.md)
give the best and worst denominators for this task. Using the first
2 gave **91.7%** correct list readings and zero false 4s. The second
gave **3.5%** correct and 35.4% false 4s. Both kept 78.5% correct on
true 4s. The edition records agreement on both halves and describes
the second 2 as faint at the top. The result depends on which
occurrence supplied the example, even with author, line and digit
fixed. Faintness is a hypothesis. Try varying only the reference
threshold on [these two boxes](../173-examples/examples.tsv), then
check all eight denominators. Does the mask miss the top stroke
at the original threshold?
If so, does recovering it help recognition on other photographs?
Keep the text images fixed and report new errors on 4s as well.

## Reproduce

Started at `d25ca7a7` with worker notes through `f99f1a49`.
[Plan](plan.md) at `aecfd39e`, [reader](list178.py) at `60620cbc`.
Use [177's environment](../177-choice/README.md#reproduce) and
original development photographs. Run here with

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B list178.py
python -B sources178.py
python -B test178.py -v
```

The tests check exclusions, independently rank the examples, replay
all centered trials by enumerating pairs and comparing squared
distances, and check the averages across shifts. The edition,
uncertainty marks and benchmarks are unchanged.
