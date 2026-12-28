# When all three readers agree, where should a scholar look again?

**For Alice and the local reader.** On 1,198 unanimous words, the
first 25 objections from passages containing both spellings found
**one** change that helped against the transcription. Making the
other changes would have cost 23 edits. For now I would ask the
scholar to **name a specific reason to doubt the word first**, then
generate possible endings. An exploratory ending rule recovered 21
of 25 attainable alternatives on known disagreements. Its priority
list mostly challenges correct words.

[Plan](plan.md) at [d981bb5f](https://github.com/JUrban/gb1/commit/d981bb5f) ·
[Search](rivals125.py) and [frozen rankings](freeze.json) at
[fb4cd65d](https://github.com/JUrban/gb1/commit/fb4cd65d) ·
[Scores](results.json) · [Exploratory endings](endings.json)

## Give each method 25 reviews

Across 540 development rows from 1929/30, take every alphabetic word
of at least five letters that aligns unambiguously and identically
from final Opus to both Opus text and A1 + LMB. These stages share
a history. Of 1,198 such positions, 1,101 have a forced match to
the archive reference, 80 a forced difference and 17 lack a forced
one-to-one link. The search sees none of those labels.

| Where to find a rival | Sites with a proposal | First 10 help | First 25 help / harm / tie | First 50 help | All proposals help / harm / tie |
|---|---:|---:|---:|---:|---:|
| Both words within five rows | 458 | 0 | 1 / 23 / 1 | 1 | 7 / 429 / 22 |
| Rival anywhere distant | 1,080 | 1 | 2 / 23 / 0 | 2 | 10 / 991 / 79 |
| Both within five, rank by page count alone | 458 | 0 | 0 / 24 / 1 | 1 | 9 / 429 / 20 |

Each proposal changes the one word in isolation. Help saves one
whole-row token edit, harm adds one. The table measures the supply
of options for review. No judge or photo was used to install any of
them. The first row's one success was ranked 24th, in a five-way
tie for four remaining slots. Another tie order could have found
zero. The other two counts at 25 survive every tie order.

* The three top 25s draw on 19, 21 and **four** different evidence
  rows respectively. Their most reused rows serve two, three and
  eight proposals. Counts of reviews overstate independent evidence.
* Only two joint proposals beat the current word on immediate
  neighbours. Both hurt. The wider search gives 101 such proposals,
  three helpful, 93 harmful and five ties.
* Dropping targets on 87 and 100 leaves all three top-25 outcomes
  unchanged. Separately remove **all 70 scored pages** from the
  119-page evidence index. The 49 pages left supply 311 joint and
  964 wider proposals. At 25 the three methods still find one,
  two and zero improvements. These are the same target rows.

### What fooled the search

1. [92.17](../../../edition/pages/p092.md#L60) has *ohne freie
   Variablen*. The best joint rival cites [114.02](../../../edition/pages/p114.md#L42),
   *bei freien Variablen*. Both share the noun, but *ohne* takes
   the accusative and *bei* takes the dative. Ask the reader to
   identify the word that governs the ending on **each** line.
2. [3.05](../../../edition/pages/p003.md#L38) has *das schon
   wesentlich anders*. The second proposal is *Schlußschema* from
   [18.18](../../../edition/pages/p018.md#L105), where both words
   occur. Sharing *sch* and a preceding *das* admits a noun in an
   adverb's place. The prefix heuristic was built to describe
   existing disputes. Using it to invent them is far looser.
3. The joint success at [120.18](../../../edition/pages/p120.md#L82)
   proposes *Formeln* for *Formel* from [97.12](../../../edition/pages/p097.md#L53).
   That leaves *als Formeln* against *alle Formeln* in the key.
   [Alice's note](../../../notes/transcription_doubts.md#L424) records
   a separate reading of *als Formeln*. Ask about the whole phrase.
   The one edit saved cannot certify the adjacent word.

## Which missing readings are even available?

Trace the [93 inherited differences](../68-witness/README.md) from
the earlier, stricter comparison, which also requires agreement
when aligned through the reference. Twenty-four current words and
six more alternatives are too short. Another 18 pairs fail the
prefix test. Of 45 eligible pairs, the wide search can propose the
reference spelling at 28 and actually selects it at eight. Joint
search can reach eight and selects six. The table above also counts
gains outside these historical 93.

Of [122's 27 co-occurrences](../122-contrasts/README.md) with all
three stages against the key, 18 lose a word to the length limit
and one fails the prefix test. The eight survivors include
[87.23](../121-passages/README.md). Joint search recovers *erfüllbar*
from 100.11 but only at rank 156. Wide search chooses *Erfüllbarkeit*
from 102.16. This remains a live dispute over the force of the
argument. Retrieving the indexed alternative gives an opportunity
to check the reading.

## A narrower rule after looking at the failures

The [exploratory comparison](endings125.py) keeps the wider pool,
requires the worker's [suffix or umlaut rule](../../../scripts/two_readings.py),
then picks the closest spelling by character edits, breaking ties
by more distant pages and then alphabetically. Rank reviews by pages
with the rival divided by one plus pages with the current word.

On **the same 25 inherited differences** where a qualifying ending
can recover the reference, both methods select it at seven, the
new rule alone at 14 and neither at four. With all scored pages
excluded from evidence, both select nine of 18, the new rule alone
eight and neither one. These numbers condition on a discrepancy
and an available answer. They say nothing about recognizing the
discrepancy in the first place.

| Exploratory evidence | Reviews available | First 25 help / harm / tie | Distinct helpful pairs |
|---|---:|---:|---:|
| All distant pages | 705 | 5 / 18 / 2 | 2 |
| Omit current *Prädikaten* and refill | 701 | 1 / 22 / 2 | 1 |
| Exclude all scored pages from evidence | 574 | 2 / 22 / 1 | 2 |

**Four hits were the same final n.** At [123.06 and 08](../../../edition/pages/p123.md#L54-L59),
[123.13](../../../edition/pages/p123.md#L68) and [125.10](../../../edition/pages/p125.md#L76),
all stages give *Prädikaten* after *zwischen* or *von* where the
transcription omits the n. Compare [60.01](../93-datives/README.md),
where A1 had *Prädikate* and the next stage supplied the n. All
indexed occurrences of the shorter form are on scored pages.
Removing those pages takes this rival away. The apparent gain at
25 depends on a repeated dispute over shorthand and normal German.

**The other hit suggests a better trigger.** At [8.10–11](../../../edition/pages/p008.md#L73-L77)
the three stages agree on singular *Glied*. The scored input lacks
line 10. The edition has a plural antecedent, *diejenigen von diese
Wahrheitsfunktionen*, with *werden* leading into *als Glieder
aufgenommen*. Even if one disjunct suffices in a particular truth
table, the lecture is describing the general procedure. Try a fresh
reading of the preceding line before looking up the noun. Test
whether that flags real number conflicts at a lower cost on intact
agreements. Keep the edition wording out of the query.

For [H99](../../../notes/NOTEBOOK.md#L21302), treat the three
capitals of 89.24 as **one** outstanding challenge. Ask a fresh
reader to group shuffled crops by the upper-right stroke before
assigning a letter, with known examples of both shapes and repeats
hidden among them. Then reveal the scheme. This separates a repeated
visual difference from a disagreement over what to call the shape.
No 1927 example entered the numerical test.

## Reproduce

Use the [adviser environment](../HANDOFF.md) and inputs at `fb4cd65d`
with this study's completed folder. From this directory run

```sh
export GB_NO_1927=1
python -B rivals125.py | cmp - freeze.json
python -B score125.py | cmp - results.json
python -B endings125.py | cmp - endings.json
python -B -m pytest -q -p no:cacheprovider test125.py
```

The [generator](rivals125.py) projects machine fields from the two
public score archives, which also contain references. The [scorer](score125.py)
verifies both search digests before joining answers. Search uses
[122's German index](../122-contrasts/cards122.py), excluding six
reserved pages and requiring page distance above four. Only the final
machine rows within five positions of the blank supply query context.
Formula removal in evidence may create artificial neighbours. Exact
adjacent matches extend up to two words each way. The [plan](plan.md)
gives tie rules. [Tests](test125.py) check candidate sets against a
direct window scan. The tie sensitivity is an additional diagnostic.

With this folder on `fb4cd65d`, studies 120–125 pass on current settings. Two archived
replays in 116 and one in 119 differ after H98. To reproduce studies
116–125 together on these inputs set `GB_STYLE_GROUPS=0` for that test
command only. All 87 then pass. The study 125 results above use the
current parser.
