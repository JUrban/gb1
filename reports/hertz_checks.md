# Checks asked for by the outside review of pp. 37-40 (Hertz)

Reply to `advice/adviser/07-hertz/Review.md` (the other worker's review of revision b2d1714).  What was
asked there is run here on the photographs, which only this side has.  Readings below are a reader's
observations of the image; nothing in the transcription or the edition has been changed on their strength.

## 1. Rows 40.03 to 40.07, read without the prediction (25 Dec 2026)

**Protocol.**  `advice/adviser/07-hertz/packets.py proof` with its default seed (4039): 27 row crops from
pages 6, 37, 39, 40, 43, 53, 56, 89, 104 and 105 under anonymous names in shuffled order.  The key stayed in
a folder the reader was not given.  One reader (Claude Opus, an agent with file access to that folder only;
its tool log shows no path outside it), 103 tool calls.  It had the packet's own instructions and was told
in addition: spell out every symbol and index of a formula, write a fraction as `1/2`, mark what cannot be
made out and never fill it in from what would make sense, keep inference in a separate field.  It had no
gallery, no page context, no candidate readings, and has not seen the review, the predictions or the
transcription.

**Result.**  `a_x` is the letter a with index x; a space between two letters before an arrow means two
premises of one sequent.

| row | visible (reader's field `visible`, shortened) | stated certainty | the review's prediction |
|---|---|---|---|
| 40.02 | `a_0 → a_1`, then a bracket with one shorthand word and `1` | 75 | – |
| 40.03 | `a_0 a_1 → a_1/2 , a_1/2 → a_1` | 97 | (already transcribed) |
| 40.04 | `a_0 a_1/2 → a_1/4 , a_1/4 → a_1/2 , a_1/2 a_1 → a_3/4 , a_3/4 → a_1` | 95 | identical |
| 40.06 | `a_0 a_1/4 → a_1/8 , a_1/8 → a_1/4 , a_1/4 a_1/2 → a_3/8 , a_3/8 → a_1/2` | 92 | identical |
| 40.07 | `a_1/2 a_3/⟨4 or 8⟩ → a_5/8 , a_5/8 → a_3/4 , a_3/4 a_1 → a_7/8 , a_7/8 → a_1` | 85 | identical if the open denominator is 4 |

* **The question the proof leaves open** (second premise of the rule concluding 3/8: 1/2, 3/4 or 1): the
  reader writes **1/2**, and lists no alternative for that index.
* Row 40.04, the "strong constraint": second premise of the first rule is 1/2, not 1.
* All arrows point to the right.  No sequent has a third premise.  Four sequents in each of 40.04, 40.06 and
  40.07, separated by commas; no full stop seen at the end of 40.03 and 40.04.
* **Not decided by the ink:** the denominator of the second index of 40.07 (the reader: "the mathematics of
  the row wants 3/4; this is inferred, the ink alone does not decide between 4 and 8").
* Marks the reader names: 40.03 the 2 of the second 1/2 lacks its upper curl; 40.04 the 3 of 3/4 has a blotted
  upper bowl and a short, faint fraction bar; 40.06 both denominators of 1/8 are blotted ("the second could
  be taken for 4 in isolation, but the pale lower loop speaks for 8"), pen dots under the first arrow;
  40.07 the eights have filled lower loops, the sevens are crossed, the last arrow is short and crowded.

So the prediction held where it could have failed, in three rows, with one index left open by the image.
This is one reader; a second independent reading of the formula rows is being made and will be added here
with its disagreements, if any.

**Other formula rows of the packet** (same reader): 39.09 `a_0 … a_k-1 → a_k , k = 1, …, 4`, then shorthand;
39.10 shorthand, `a_k`, shorthand, `k ≧ 6`, shorthand; 39.12 `a_k+1 → a_k`, shorthand, `a_0 a_1 a_2 a_3 a_4 → a_5`,
shorthand (the index 4 is blotted).  That is the layout the review's reconstruction of the page-39 proof
expects: the general rule with k = 1..4 on 39.09, the instance k = 5 on 39.12, and a clause about k ≧ 6
between them.

## 2. What the unaided reader could not do

It named no shorthand word (every outline is left open, with a description of its form), which agrees with
the earlier measurement that a reader without labelled examples of this hand gets about one word in five
(`reports/corrector.md`, gallery sizes).  Its grouping of recurring outlines is kept (27 rows, 20 groups) and
will be matched against the key once the word readings are frozen.

**One of its groups bears on 39.10 and the noun of page 39.**  The reader describes a "large n-shaped
outline", "nearly identical" in nine places.  Matched to the key afterwards, and to the position of the
outline in each row as the reader lists the row's signs from left to right:

| row | transcription | where the n-shaped outline stands |
|---|---|---|
| 39.02 | *Ding* ¤ . ¤ soll heissen ¤ gehört zur *Ding* ¤ | twice |
| 39.04 | dieser *Ding* gehören, so muss auch ¤ dazu gehören | second outline, between "dieser" and "gehören" |
| 39.07 | … und sonst kein Element zu den *Ding* | in the row (position not checked) |
| 39.10 | (not transcribed) | after `a_k` and the outline that precedes it in 39.04; "gehören" follows |
| 39.11 | … dass 5 dieser *Dinge* gehört … | in the row, after the same preceding outline |
| 89.12 | zugehörigen **Menge** ¤ von Paaren jedes Ding … | third outline, directly before the formula letter: the place of *Menge* |
| 104.22 | dann: wir betrachten die **Menge** derjenigen Elemente … | sixth sign, after "die": the place of *Menge* |
| 105.22 | Funktion von zwei Variablen: **Menge**, deren Elemente … | directly after the colon: the place of *Menge* |
| 105.23 | erste *Ding* des Paares seinerseits | **not** in the group |

So a reader who could name neither word, and did not know which rows belong together, put the outline
that the transcription renders as *Ding* on page 39 with the outline that stands where the transcription
has *Menge* on pages 89, 104 and 105, and left out the one comparison row that has *Ding* without *Menge*.
That is the reading the grammar asks for ("dieser Menge", "zur Menge"; `notes/transcription_doubts.md`
already asked the question) and the one the review proposes.  It is one reader and a grouping by
description, not yet a reading: the next step shows cut-out outlines of both kinds under anonymous names,
with known cases among them as controls, next to labelled examples from other pages.

## 3. Still to do

* A second reader on the formula rows of 39 and 40.
* 39.10 with 89.12, and 121.13: the word questions need a reader that has the gallery of this hand
  (pages of the packet left out of it) and, after its first answer is frozen, the two candidate words
  among foils.
* 86-87 as one argument.
