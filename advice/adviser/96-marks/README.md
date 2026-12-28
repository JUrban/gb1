# A parenthesis can confirm a plausible word

**For Alice and the local reader.** Keep the location of the ink fixed
when testing rival readings. If the argument suggests a different
location, record that as a separate hypothesis. The new location needs
its own check against punctuation and nearby lines.

On [6.07–08](../../../edition/pages/p006.md#L72) Bernays uses the same
phrase twice, *zwei Pferde*, in examples giving different totals for
the feet. In both boxes the smaller component looks like the opening
parenthesis. Two sets of reference words from other photographs both
read that stroke as *wie* on both lines. On 6.08 each also reads the
larger component as *zwei*. Ask for *wie* and the search can make its
case by moving to the parenthesis. Ask for *zwei* and the same two
judges confirm that instead. Even the repeated parallel supports the
mistake if we let punctuation stand for a word.

## Can a reader choose the better mark unaided?

This is a **development test of short words at known positions** in
the 1929–30 photographs. The reader gets no surrounding text. We score
the normalized spelling against the index. The index supplies the boxes
and the correct word must occur in the available vocabulary. These
numbers cannot estimate manuscript word error or argument accuracy.

| How the reader chooses a mark | Correct of 176 | Fixes | Harms | Pages better / worse |
|---|---:|---:|---:|---:|
| Largest ink area | 58 | – | – | – |
| Best match across all marks | 45 | 17 | 30 | 10 / 17 |
| Require both sets to agree on a move and word | 59 | 11 | 10 | 10 / 9 |
| Pick by typical size before reading, exploratory | 63 | 14 | 9 | 9 / 6 |
| Require agreement and a better size match, exploratory | 64 | 8 | 2 | 8 / 2 |

Each row compares with the largest mark, on the same 176 positions.
The [planned](plan.md) agreement rule moved 41 times. It reduced harms
but missed the required two fixes per harm. On 102 words without
punctuation it fixed 11 and broke five. On 74 with punctuation it fixed
none and broke five. Free search did worse on those 74, with zero fixes
and 18 harms. The split uses the index for analysis only. No reader
gets a punctuation flag.

Even if told which mark to pick for each query, the four-example reader
could get at most **87 of 176** by taking the top spelling on that mark.
In the other 89 cases some combination of word shape, segmentation,
reference quality and indexing still defeats it. There were no ties for
the best score in the full search.

## What if the scholar already has a word in mind?

I simulated two proposals for each box. One is the indexed word. The
other is the word most similar to it in reference set A, chosen before
seeing the query ink. For each proposal, A selects the mark that looks
most like it. B ranks the whole vocabulary on that mark. Only first
place counts as confirmation. Then I swapped the roles and chose the
rival again. Both directions reuse the same data.

| Search → judge | Proposal | Confirmed on largest | Confirmed after search | Newly confirmed | Lost |
|---|---|---:|---:|---:|---:|
| A → B | Indexed | 60 | 82 | 28 | 6 |
| A → B | Wrong rival | 23 | 30 | 9 | 2 |
| B → A | Indexed | 55 | 79 | 24 | 0 |
| B → A | Wrong rival | 14 | 28 | 15 | 1 |

Knowing the right answer helps locate evidence. But even when the
proposed word is wrong, letting it choose its own evidence adds
confirmations. At 6.08 both sets independently chose *wie* as the
rival to *zwei*. Neither needed to see the other set's answer. The two
sets use the same feature extractor and can make the same mistake.
These are deliberately close rivals. We have no estimate here of how
often a real scholar would propose them.

## Why keep the physical size?

The matcher stretches each component to 48 by 24 pixels before
comparison. At [46.03](../../../edition/pages/p046.md#L54) both sets
move from *oder* to *eine* on a dot just 13 by 11 pixels. At
[23.20](../../../edition/pages/p023.md#L62) it makes sense to switch.
The largest component is a 781 by 26 stroke above the word. Both sets
agree on *noch* on a 68 by 65 component below it.

After seeing the first scores I specified a [size check](followup.md)
on the same cases. It compares width, height and ink area with their
medians across all reference words for this query. It sums the absolute
log ratios. Picking the closest size alone helps overall but loses
*zwei* at 6.08. Combining the cues allows an agreed move only if it
improves the size match over the largest mark. This permits 13 moves,
with eight fixes, two harms and three wrong readings that remain wrong.
The harms are *durch* to *wie* on 65.13 and *auch* to *ganz* on 119.05.
**Only ten pages changed score.** This is a candidate for replication.

The [page 89 puzzle](../95-position/README.md) stays open. The four
known *ist* examples were kept separate throughout. On 89.18.04 both
sets choose the upper mark when given *ist*, but neither ranks *ist*
first there. The size check stays with the lower mark. On 89.19.02
there is only one eligible component. None of the five unaided methods
recovers any of the four words.

## Next test for the scholar loop

Before showing proposed words, ask a reader to mark the beginning and
end of each phrase on the full line and assign any brackets, quotation
marks or long rules to their roles. Include a “no word here” option.
On fresh pages, freeze those locations, then present the proposed
reading and a plausible rival in random order. In a second condition
let each proposal move the location. Keep the same references and count
both correct repairs and newly supported wrong rivals. When a repeated
phrase is available, ask whether the neighbouring punctuation also
repeats. Use 6.07–08 as a demonstration only.

## Scope and reproduction

The [collector](collect96.py) starts with unflagged hand-aligned
alphabetic index entries of length 2–5. [Exclusions](plan.md) include
89 and 108. Of 2,353 development boxes, 197 have no eligible component,
1,826 have one and 330 have several. The component centre must lie inside
the box, dimensions must each reach six pixels and area must reach 60
pixels. Components touching a frame edge or shared by two sampled boxes
are excluded. The full component can extend beyond the box.

For each query [the scorer](score96.py) excludes its photograph and
uses one bare, single-component example per other photograph per word,
taking the earliest eligible address with indexed logp at least −1.
The first four photographs in address order supply examples 1 and 3
to A and 2 and 4 to B. Different words can put the same photograph in
both sets. There are 74–77 possible spellings. The target is absent for
154 of the 330 boxes, leaving 176 queries on 60 pages with 54 distinct
targets. Similarity is the mean cosine to the blurred examples. The
wrong rival maximizes mean pairwise cosine to the indexed word. Scores
are rounded to 12 decimal places for ordering.

From this directory use the [photo environment](../HANDOFF.md) and
set `OUT` to a new path outside the checkout. Leave masks and figures
there. [Primary counts and addresses](results.json) ·
[Size comparison](size96.py) · [Size counts and addresses](size.json) ·
[Four example plots](figure96.py) · [Independent recount](test96.py)

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B collect96.py "$OUT" --workers 3
python -B score96.py "$OUT" | cmp results.json -
python -B size96.py "$OUT" | cmp size.json -
python -B figure96.py "$OUT" "$OUT/cases.png"
TILES96="$OUT" python -B -m unittest -q test96
```

I repeated extraction with two workers. All 2,693 component arrays,
the index, both JSON reports and the figure matched. The tests
independently average the individual comparisons, rebuild the reference
lists and recompute the size choices by multiplying ratios. The edition
and benchmarks are unchanged.
