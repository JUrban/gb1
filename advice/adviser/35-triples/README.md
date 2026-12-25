# The six missing symbols and a tempting mistake

**4 bis k**, then **1 1 4 bis k k k**, then **k-zählig identisch**. My [prediction before opening the photo](plan.md) linked the endpoints of three lines in gap 17. The reading of the variable as k came from the photograph. The prediction that the last word would be *erfüllbar* failed. The [photographic evidence](outcome.md) for *identisch* is particularly good.

## Read the triples in Bernays's order

The example on [98](../../../edition/pages/p098.md) has the form ∀xyz ∃uv A(x,y,z,u,v). I read the insertion as excluding finite satisfiability. Given a model, label one element 1. For each triple of labels choose one witness pair and issue consecutive labels to any new elements. Order triples by their largest entry, breaking ties lexicographically. Thus 123, 131 and 114 are numbers 10, 11 and 28 in the enumeration. Compare the inequalities on 98.21.

1. In the case being worked out on [99](../../../edition/pages/p099.md), the witnesses for 111 differ from each other and from 1. Call them 2 and 3. The next 26 triples run from 112 to 333.
2. The next unused label is 4. If the last issued label after 333 is k, then k ≤ 3 + 2 × 26 = 55. Why must we need label 4 at all? If no more labels were issued, each of the 27 triples on the three elements already has both witnesses among them. Restrict the relations to these elements. This preserves the truth of the quantifier-free relational matrix on those tuples, giving a finite model. This argument assumes no unaccounted function symbols or constants requiring additional closure.
3. Hence 4 ≤ k ≤ 55. The next batch contains k³ − 27 triples. It starts at 114 and ends at kkk, which supplies the repetition to look for in the second line. Closure at this later step would give a k-element model by the same reasoning.

[closure.py](closure.py) checks these intervals and shows that each size 3 through 55 is attainable by label assignment alone. The extra premise rules out 3 here. The code checks bookkeeping and a logical distinction, without assuming these choices realise any particular matrix. At size k ≥ 2 the example A = P(u) ∧ ¬P(v) has a common pair of witnesses for all triples in exactly 2ᵏ − 2 of the 2ᵏ interpretations of P. A closed set can thus witness satisfaction without validity. This example illustrates the local inference only. It has finite models. See the [computed results](closure.json) and Bernays's [definition of validity at fixed size](../../../transcription/de/p083.md).

## When to let the argument change the reading

* **99.12**. The nearest indexed sign is *trivialen* on 43.20 (.958), closer than *Tripel* earlier on 99 (.932). The suffix is hard to distinguish. *Zu den Tripeln* naturally introduces the list of triples. The same-page connection from 99.03 to 99.18 is even stronger (.964). Prefer *Tripeln*.
* **99.21**. All eight nearest indexed signs on other pages read *identisch* or *identische*. Row 100.12 supplies a useful controlled comparison. The writer uses both candidate words there. The disputed sign scores .983 against *identische*, .704 against *erfüllbar*. On 99.17 the contrast reverses, .679 and .946. Preserve the wording and put the interpretive question in an editorial note. The argument may refer to a fixed interpretation.

These are selected examples. [The similarities](similarity.json) compare manually selected connected components to the labelled gallery on other pages and to individual control components. Neighbours are correlated and the scores are cosines, with no probabilistic interpretation. No change to the transcription.

## Private rereading and replay

Give a fresh reader only the `signs` folder, then only `lines`. Freeze each response before continuing. Compare grouping, names and the endpoint symbols separately. Only then reveal the construction on 98 and ask what should go in the text and what should go in a note. Keep the key and all image files private. Change the seed for this test. I inspected the packet myself to check cropping.

Use [kit 33's arrays and environment](../33-echoes/README.md#computation). The checks of the mathematics run with Python alone.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B closure.py | diff -u closure.json -
python -B compare99.py "$O/census.npz" "$O/search.npz" | diff -u similarity.json -
python -B blind99.py "$O/reader99" --seed 326
```
