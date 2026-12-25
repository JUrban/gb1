# The next two signs can find a parallel, but how often does it fill a gap?

**Use this for an uncertain phrase in the first reading.** On 8.22 the first reading ends *beschränken wir*. Searching the page's actual ink finds *dieselbe Wahrheitsfunktion* on 6.10 and 6.11. The next word is *wie* in both examples. This is worth looking at even if the mathematics has already suggested what to expect. By the time we have five readings, the gain from exact repeats in other folds is very small.

[Plan](plan.md) · [all comparisons](results.json) · [location test](location-plan.md) · [location results](locations.json) · [next experiment in the gaps](../34-gaps/plan.md).

## Give a reader three examples

From the [archived development rows](../13-choices/README.md) keep 532 on 67 pages with 2,796 reference words. Exclude all four pages that prompted the [cross-page discovery](../32-avoidance/README.md) and 22.20, along with the usual six test pages. The gallery offers 770 eligible named example lines across 103 pages. For each query use only the lines from the **other four folds**. Any line with an indexed word can be an example, regardless of length. Use at most three examples per query.

A hit is a retrieved line that shares a consecutive word pair with the reference, with at least one word of length five or more. For the triple column require three words and at least one of length five. Keep consecutive indexed word IDs in the example. Normalization can drop intervening formulas or punctuation in the reference. For a useful hit the pair must include a reference word missing anywhere on the line from the first reading or, in the last column, from **all five** saved readings. These are counts of distinct **query rows** with at least one such hit.

| Other folds | Pair | Triple | Pair with first miss | Pair with five-way miss |
|---|---:|---:|---:|---:|
| All available examples | 202 | 41 | 34 | 16 |
| First reading, text search | 180 | 38 | 7 | 3 |
| Single whitespace group | 21 | 4 | 2 | 1 |
| Two groups | 55 | 8 | 3 | 0 |
| Three groups | 40 | 3 | 2 | 0 |
| Single connected component | 9 | 2 | 0 | 0 |
| Two components | **65** | 11 | **6** | 1 |
| Two, example reversed | 15 | 6 | 4 | 1 |
| Two, different query image | 5 | 0 | 0 | 0 |
| Three components | **85** | 16 | **9** | 1 |
| Three, example reversed | 9 | 2 | 0 | 0 |
| Three, different query image | 9 | 0 | 2 | 1 |

The main comparison clears the planned thresholds. Ordered pairs win 56 rows net against singles and 50 against reversal, with three first-miss rows missed by text. I underestimated the opportunities after five readings. Even so, only **23 of 246** absent positions occur in an eligible repeated pair. Single words without such a pair account for another 119. After the first reading those numbers are 49 and 268 of 611. This is one reason to read by context even if the gallery is good.

### Check the physical location of each proposed parallel

Did a good hit match the disputed writing? I used the forced word boxes **only after ranking**, requiring the query row's gallery words to agree exactly with its reference in order. Take the horizontal centre of each winning component and ask which boxes it lies inside. A direct match puts the query and example centres in corresponding words. A row passes the weak test if one such correspondence exists for either word. A strong pass requires both words in the same pair to be matched by the same window.

| Other folds | Hit | Registered | At least one word | Both | Both with unique box assignments |
|---|---:|---:|---:|---:|---:|
| Two components | 65 | 62 | 55 | 42 | 42 |
| Three components | 85 | 83 | 76 | 57 | 56 |

The strong test did better than I expected. Of the seven first-miss **positions** found by two components, six register and four have direct matches. On the three additional lines over the text method each has at least one. These are the exact examples to check.

* **8.22** matches *dieselbe Wahrheitsfunktion* on 6.11 and 6.10. The window does not cover *wie*, which comes along for free. Compare [what is written above the braces](../../../annotations/align/p008.txt) with the ditto marks on 8.24. Text retrieval separately gets the neighbouring line 8.21.
* **16.02** matches *Formeln aus* on 69.04. The first reading gives *Formeln und einige*, the reference *Formeln aus einigen*. The search locates *aus*. The adjective still needs a decision.
* **122.10** matches *so haben* on 6.13 and *haben wir* on 51.20. Both matches cover *haben*, where the first reading had *hat*. A reader of German hardly needs a search to repair that agreement.

All three are already addressed in subsequent readings. The single five-way miss found by an ordered pair, *und* on 1.16, belongs to a [cancelled ending](../../../annotations/align/p001.txt). The three-component method's only five-way miss, *des* on 82.16, lies in an insertion and outside the matched part of the row. The text method also finds both.

### Allow neighbouring pages

In the editorial comparison with **all other pages**, 226 rows have a possible hit, 56 with a first miss and 26 with a five-way miss. Three components get 91, 17 and five respectively. Text gets 192, 11 and four. Here are all five five-way hits of the three-component method, covering eight word positions.

| Query | Match | Interpretation |
|---|---|---|
| 9.07 | 10.06 | *dieselbe Wahrheitsfunktion wie* is represented by ditto marks on 9.07. Even the reversed control retrieves this pair. |
| 81.21 | 82.20 | *ersetzt* for *ersetzen*. The word itself fails the box check. |
| 82.16 | 92.07 | *des*, again outside the match. |
| 122.07 | 41.23 | *hinzu genommen* against *hinzugenommen*. Two positions pass the check, a single orthographic decision. |
| 125.10 | 123.13 | *Prädikate* against *Prädikaten* after *von*. A direct match says little about a last stroke. See the [dative problem](../20-notes/README.md). |

All numbers are opportunities on previously studied development material. The same example can serve many queries. Word boxes depend on a working text that may be mistaken. Keep a proposed comparison separate from a correction and keep both diplomatic and expanded readings when appropriate.

## Computation

[echoes.py](echoes.py) takes automatic outlines from [kit 32](../32-avoidance/README.md), sorts them within each row and finds the best pair of equal-length windows between query and example using mean cosine. For components sort by left edge then ID. Whitespace groups use token order. No word positions, query labels or predicted counts for the visual score. Use increasing page and row on ties. The rotated control substitutes the next image in a fold sorted by usable object count, page and row, wrapping once. Exclude the substituted source page too. Text search sums 1 + log((N+1)/(df+1)) over unique shared words and doubles the contribution of any in a shared pair. Compute frequencies only from the eligible example rows for the query. No suggestions from text if no words overlap.

Use the environment and private arrays from [kit 16](../16-headings/README.md#reproduce-locally) and [kit 32](../32-avoidance/README.md#for-the-worker). Run here with the same private temporary directory. The menu of example row indices is private. The JSON reports contain counts and locators, including zero-based positions in normalized text, and component IDs for the location check.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B experiment.py "$O/search.npz" "$O/census.npz" --local "$O/menu.json" | diff -u results.json -
python -B locations.py "$O/search.npz" "$O/census.npz" "$O/menu.json" | diff -u locations.json -
```
