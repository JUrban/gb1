# A proposed reading inside the gap on 49

**49.28, after the formula, “Ferner kann S mit P vertauscht werden.”** In English, “Furthermore, S can be interchanged with P.” The last word is supplied chiefly by the grammar. The [German transcription](../../../transcription/de/p049.md) leaves the page blank. The [formula work](../../../annotations/formulas/p049.tsv) spotted the tall V three times and explicitly raised the possibility of shorthand. I think we can name it and several surrounding words. These are editorial proposals. No text or training labels changed.

| Row | Words I would put before a second reader | Remaining doubt |
|---|---|---|
| 49.19 | Hier kann [nur?] M … M̄ vertauscht werden. Wir bekommen so … | The connector looks different here. Leave it open. |
| 49.20 | Die Vertauschung von S mit P ist nicht … | The writer cancels the number. Preserve the continuation and the cancellation for review. |
| 49.24 | … gibt auch bei Vertauschung von M mit M̄ keine zulässige … | *Dies* or *Diese* at the start, unclear last noun. |
| 49.27 | Hier kann [cancelled and unclear material] P durch P̄ ersetzt werden | Uncertain word after the cancellation. |
| 49.28 | Ferner kann S mit P vertauscht werden | Check the two verb forms against 62.16. |
| 50.12 | … durch Vertauschung von S, P | First sign unresolved. Compare the pair of letters without *mit*. |

## Three chances to be wrong

1. **The shape.** [I first expected *und* or *oder*](plan.md). Neither ever makes the top five. On all three disputed outlines the highest scoring other-page **spelling** is *mit*. Its left edge rises into a short oblique stroke, doubles back and sweeps up to the right. The logical disjunctions I checked start with a short downward leg. The three unknowns measure 1.93, 1.60 and 1.81 local scales high. All 18 comparison disjunctions on pages 7, 73 and 86 are between 0.49 and 1.38. The best check by eye is on 7 itself. Compare the little formula signs with component 132 just below them, in “Die Verbindung **mit** den Gesetzen …” (7.08). This comparison was chosen by eye.

| Sign | Nearest *mit* | Score | Best disjunction | Best conjunction |
|---|---|---:|---:|---:|
| 49.20 | 100.12 word 6 | .988 | .876 | .800 |
| 49.24 | 63.19 word 1 | .975 | .904 | .828 |
| 49.28 | 118.14 word 3 | .983 | .879 | .829 |

2. **The phrase.** [Before looking up the neighbours](lead.md) I predicted *Vertauschung von* on 49.20, .24 and 50.12. All six individual first choices agree. The three nouns all match the **same example**, 69.19 word 0, at .960, .949 and .918. Their final turn has two distinct descending parts. The right-hand stroke ends separately at the bottom. On .27 the connector between P and P̄ instead matches *durch* (60.13 word 3, .984), followed by an outline closest to *ersetzen*, *Ersetzung*, *ersetzt*. Direct comparisons with the three *ersetzt* examples give .951, .944, .903. The first of those has a similar descending stroke. The exact ending still needs grammatical interpretation.

3. **A word absent from the search.** The first words of the next line match *Ferner* and *kann*. The last two give *die wir* in a literal nearest-example lookup. The sign after P resembles the one after M̄ in .19, with a single lower loop. I [predicted *vertauscht*](verbs.md) and found an occurrence in the text, **outside the hand-only pool**, at 62.16, “x mit y durch Umbenennung vertauscht werden”. I committed the comparison before seeing its ink. Whole component 187 falls at the expected location following *Umbenennung*. It matches the two predicted verbs at **.953 and .956** versus .896, .881 and .896 for the three nouns. The final crescent at 62.16 returns *wir* too, although the text has *werden*. The repeated frame *kann … vertauscht werden* explains both. These scores are similarities, with no conversion to posterior probabilities.

## Why this is the right place for the operation

Follow the four figures at the bottom of 49 and the [table at the top of 50](../25-figures/README.md). Begin with M → P and +(M & S), hence +(S & P). Replace P by its complement and one gets the second displayed argument, ending in +(S & P̄). Interchanging S and P in the **premises** of the first gives the third after reversing their order. The affirmative conclusion converts. A caution about the fourth is essential. “Some P is outside S” cannot simply be converted. Obtain the fourth by complementing P in the third, or check its witness directly. That gives the displayed OAO. The handwriting and context support an instruction about exchanging letters. They do not license silently reversing a negative conclusion. The preceding rejected construction is a reason to keep the author's reservations.

## How much weight should one match have?

I ran the descriptor on every indexed hand-aligned word in the same pool, excluding the query's page. Of 47 first choices *mit*, 35 agree with the index (43 indexed occurrences). For *von* it is 81/106, *Vertauschung* 4/4, *Ferner* 4/5, *kann* 16/18, *werden* 12/24, *wird* 1/11 and *ersetzt* 0/4. The last two are especially unsafe. Index errors, word boundaries and repeated phrases affect these counts. They are checks on reliability, not a held-out test of page 49. I selected the components by hand, knew the mathematics and had seen earlier work.

## For another reader

Give only the generated `reader` directory to someone who has not seen this proposal. Ask first for groups and distinguishing strokes, then possible names. Use a fresh seed. On A test whether the three disputed signs group with 7.08 and 62.16, apart from the formula signs and *durch*. On B check the pair on 49.19 and .28 against 62.16, and the separate group on 49.20, .24 and 50.12. Check 49.27 against 81.21, 82.20 and 104.23. Allow abstention. Then offer original colour lines with the immediate diagrams and ask for the German independently. A recovered grouping is only one part of a reading.

## Replay

From this directory use the [kit 16 image environment](../16-headings/README.md) with the original photos. The gallery excludes the six reserved pages. I reused the kit 16 archive. The first search excludes both pages 49 and 50, and each query also excludes its own page. The 62.16 comparison uses the image directly. Labels in the gallery depend on forced alignment. The [results](results.json) give component IDs after cleaning, five nearest spellings in order with page.line.word (zero-based line and word), explicit alternative ranks, and gallery counts as indexed / predicted / agreed. Lines 49.19–28 are selected components in reading order, skipping math, corrections and some punctuation. A word can span components.

```bash
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B ../16-headings/wider.py "$O/search.npz" --jobs 3
python -B match.py "$O/search.npz" | diff -u results.json -
python -B blind.py "$O/cards" --seed 621649
python -B -m unittest -v
```
