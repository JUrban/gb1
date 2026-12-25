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
This is one reader; the second independent reading follows in section 1a.

**Other formula rows of the packet** (same reader): 39.09 `a_0 … a_k-1 → a_k , k = 1, …, 4`, then shorthand;
39.10 shorthand, `a_k`, shorthand, `k ≧ 6`, shorthand; 39.12 `a_k+1 → a_k`, shorthand, `a_0 a_1 a_2 a_3 a_4 → a_5`,
shorthand (the index 4 is blotted).  That is the layout the review's reconstruction of the page-39 proof
expects: the general rule with k = 1..4 on 39.09, the instance k = 5 on 39.12, and a clause about k ≧ 6
between them.

## 1a. Second reader on the formula rows (25 Dec 2026)

A second reader (Claude Opus, a new agent; 42 tool calls, log clean) got only formula rows: the seven of
pages 39 and 40 and five of pages 38 and 41, under new anonymous names in another order.  It was asked for
the formulas only, each index looked at twice, undecided symbols written as `⟨4|8⟩`.  It has seen neither
the first reader's answers nor the review.

| row | second reader | against the first |
|---|---|---|
| 40.02 | `a_0 → a_1 ([words] 1)` (93) | same |
| 40.03 | `a_0 a_1 → a_1/2 , a_1/2 → a_1` (96) | same; both note that the 2 of the second 1/2 is faint at the top |
| 40.04 | `a_0 a_1/2 → a_1/4 , a_1/4 → a_1/2 , a_1/2 a_1 → a_3/4 , a_3/4 → a_1` (93) | same |
| 40.06 | `a_0 a_1/4 → a_1/8 , a_1/8 → a_1/4 , a_1/4 a_1/2 → a_3/8 , a_3/8 → a_1/2` (90) | same; again **1/2** before the arrow into 3/8; both find the denominator of the second 1/8 pale |
| 40.07 | `a_1/2 a_3/⟨4\|8⟩ → a_5/8 , a_5/8 → a_3/⟨4\|8⟩ , a_3/4 a_1 → a_7/8 , a_7/8 → a_1` (68) | the same open denominator in the second premise ("3/4 slightly favoured by the tapering foot"); **a second one**: the conclusion of the second sequent ("3/8 slightly favoured by the rounded foot; only the mathematics suggests 4") |
| 39.09 | `a_0 ... a_k-1 → a_k , k = 1, ..., 4`, words (90) | same |
| 39.12 | `a_k+1 → a_k`, words, `a_0 a_1 a_2 a_3 a_4 → a_5`, words (82) | same; both find the index 4 blotted |
| 38.02 | `a_0 → a_k : a_k+1 → a_k` (95) | (not in the first packet) |
| 38.07 | `1) a_k+⟨n\|1⟩ → a_k` (60): "closest to the visible outline: n" | (not in the first packet); the review asks about the successor index on page 38: here it is n rather than 1, as the line notes of `annotations/align/p038.txt` also have it |
| 38.19 | `a_0 → a_1` (98) | |
| 41.17 | `x → x = f → x = w` (85); the f is written over another sign | |
| 41.20 | `w & x = x ∨ f = x & x = x ∨ x = x` (86); the f again over a blot | |

Two readers agree on every symbol of 40.03, 40.04 and 40.06.  On 40.07 the ink leaves two denominators
between 4 and 8; both readers say so and neither decides them by the mathematics.  The review's reply
(`advice/adviser/10-hertz-reply`) shows that with the other slots as read only 3/4 fits the first of them;
for the edition that is a reconstruction, to be printed as one.  Isolated crops of the denominators of rows
4, 6 and 7 (the proposed next test) have not been made.

## 1b. The denominators of rows 40.04, 40.06 and 40.07 as isolated digits (25 Dec 2026)

The test the review proposed.  Two agents, so that the judge never sees a formula: the first (Opus, 27 tool
calls, log clean) got the three row images and cut out the denominator digit of every fraction, without
numerator, bar or neighbours, all enlarged by the same factor, shuffled, with a key of positions that it
kept and no reading written down anywhere; it found 7, 9 and 8 fractions, the counts both full-row readers
had given.  The second (Opus, 9 tool calls, log clean) got only the 24 cuts and was asked which digit the
ink shows, with every alternative the ink allows.

| | cuts | isolated digit = the two full-row readers |
|---|---|---|
| denominators on which both full-row readers agree | 22 | **22 of 22** (six 2, seven 4, nine 8); nine of them with the other of 4/8 named as possible |
| 40.07, second premise of the rule concluding 5/8 (`a_3/?`) | 1 | "8, or 4", sure 62: pale top, a foot widening like a filled lower loop, "faint ink left of the crossing could be the corner of a 4" |
| 40.07, conclusion of the second sequent (`a_5/8 → a_3/?`) | 1 | "8, or 4", sure 62: filled in, broad foot, no sharp left corner, no loop visible |

Without knowing where any cut came from, the reader named three cuts as "really open": exactly these two
and the pale 8 of the first 5/8 of the same row.  The third 3/4 of row 40.07 (first premise of the third
sequent) is read 4 (sure 78).

So the two places stay open in the ink, and in isolation they lean to 8, not to 4.  The proof needs 3/4 at
both (section 1 and the review's search: with the other slots as read, only 3/4 fits the first).  In the
edition (`annotations/formulas/p040.tsv`, shown on `edition/pages/p040.md`) rows 40.02 to 40.07 now stand as
the two readers read them, and **3/4 is printed as a reconstruction `[4]` at both places, with the note
that the digit is blotted and that by its shape alone it would rather be taken for an 8.**  A reader who sees the whole formula reads the
pattern; a reader who sees the digit alone reads the blot.  Both are recorded.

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

## 2a. The noun of page 39, matched against labelled outlines (25 Dec 2026)

**Material** (`match39.py` in the scratch folder; the key outside the reader's folder).  Word crops from the
project's word bank (cut by forced alignment from the normalised line images).  Seventeen targets under
anonymous names in random order: the five places of page 39 that the transcription renders as *Ding* or
*Dinge* (39.02 twice, 39.04, 39.07, 39.11); eight known cases from other pages as controls (*Ding* 105.23;
*Dinge* 46.02, 46.03, 88.11; *Menge* 104.22, 105.22; *Mengen* 92.09, 120.18); four other words (*dass*,
*durch*, *eine*, *nicht*).  Labelled examples of eleven words from pages that supply no target: *Menge* 3,
*Mengen* 2, *Ding* 1, *Dinge* 5, and five each of seven frequent words.  The reader (Claude Opus, a new
agent, 11 tool calls, log clean) was told that a target may be a word outside the list, an inflected form,
or not decidable, and that the targets need not be balanced.

**Result.**

| targets | label in the transcription | reader's answer (stated certainty) |
|---|---|---|
| 104.22, 105.22 | Menge | menge, menge (92, 85) |
| 92.09, 120.18 | Mengen | mengen, mengen (93, 85) |
| 46.02, 46.03, 88.11 | Dinge | dinge, dinge, dinge (90, 90, 87) |
| 105.23 | Ding | dinge, second choice ding (90): the stem is right, the one labelled example of *Ding* did not separate the two forms |
| the four other words | dass, durch, eine, nicht | all four right |
| **39.02 (two places), 39.04, 39.07, 39.11** | **Ding, Ding, Ding, Ding, Dinge** | **menge in all five** (87, 84, 76, 85, 88); second choice *mengen* four times, *dinge* once (39.04, where "the hook is reduced") |

What decides it, in the reader's words: *Menge* begins with "an open hook (short stroke from the left, sharp
turn, no closed loop)", *Ding(e)* with "a closed or filled loop"; the rest of the two outlines is alike
("long rise, thick -ng- downstroke, short upturned end").  Every control with a known label came out with
the right stem, and no control was called *menge* that is not.

**So the five places of page 39 read *Menge*, and 39.10 with them** ("… a_k dieser Menge [an]gehören …").
Two independent observations now say so: a reader without labels grouped these outlines with the *Menge*
places of pp. 89, 104 and 105 (section 2), and a reader with labels and controls named them.  The
transcription is not changed here; the finding is recorded in `notes/transcription_doubts.md` for the
editors.  Consequences on this side: the four page-39 crops were among the examples of *Ding* that the
image readers of the edition run could look up, which is how the reader of 39.10 came to write "same
outline as in the known rows (there read ding); taken alone it looks like menge of the gallery" (pointed
out in `advice/adviser/08-edition`).  Crops whose label is disputed are now kept out of the gallery
(`config/label_doubts.json`), and 39.10 will be read again without that anchor.

Not done of what the reply asks: both positions of 89.12 separately (89.12 has no crop in the word bank),
the *Dinge – Mengen – Dinge* row 108.12 as a control, and swapping the labelled *Menge* example.

## 2b. The control on row 108.12 (25 Dec 2026)

The second worker proposed row 108.12 as a fresh control: it holds *Dinge - Mengen - Dinge* within one line
(outlines w04, w06, w09).  One reader got 16 anonymous outlines and a gallery from which pages 108 and 39
were kept out: 3 *Menge*, 1 *Mengen*, 1 *Ding*, 2 *Dinge* and five examples each of seven other words.
(`match108.py` in the scratch folder; key outside the reader's folder; 50,000 tokens, log clean.)

| target | transcription | reader | second choice |
|---|---|---|---|
| 108.12 w04 | Dinge | Dinge | Ding |
| 108.12 w06 | Mengen | Mengen | Menge |
| 108.12 w09 | Dinge | Dinge | Ding |
| 108.13 w08 | Dinge | Dinge | Ding |
| 108.13 w13 | Dinge | none of these ("probably Dingen") | Dinge |
| controls from pages 46, 88, 92, 105, 112, 120 (7) | 3 Ding(e), 4 Menge(n) | all seven the same noun; 105.23 *Ding* called *Dinge* | |
| other words (4) | nicht, eine, dass, durch | three right; *durch* (cut at the right) "none of these" | durch |

All three outlines of 108.12 are told apart correctly, and no *Ding* is called *Menge* or the reverse in
any of the twelve targets with one of the two nouns.  The reader's rule: *Dinge* begins with a closed or
filled loop, *Menge* with an open hook; a small wave at the end marks the form in -n.  With seven labelled
examples from other pages the two nouns are separable by the ink, which is what the finding on page 39
(section 2a) rests on.  Singular and plural of *Ding* are not separable this way (one example of the
singular).  Row 89.12 cannot be used the same way: page 89 is a development page and has no cut outlines.

## 2c. Row 40.25: one C or "C v C"? (25 Dec 2026)

The review asked (`advice/adviser/10-hertz-reply`, "One extra disjunction on 40.25?") whether the working
line really has a repeated C in the innermost hypothesis and an unmatched bracket, as the transcription
prints it: `B v C -> {(B -> A) -> ((C v C -> A) -> A))}`.  Two readers (Claude Opus, separate agents, logs
clean, 70,000 and 75,000 tokens) each got the same ten formula rows as anonymous crops in a different order
(40.20, 40.24, 40.25, 41.04 to 41.07, and 27.05, 27.10, 38.07 as rows read before), with the instruction to
write what the ink has and to repair nothing: no balancing of brackets, no removing of a doubled letter.

| row | transcription | first reader | second reader |
|---|---|---|---|
| 40.24 | `(B -> A) -> ((C -> A) -> (B v C -> A))` | the same (96) | the same (95) |
| **40.25** | `B v C -> {(B -> A) -> ((C v C -> A) -> A))}` | `B v C -> {(B -> A) -> ((C -> A) -> A))}` (80) | the same as the first reader (85) |
| 40.20, 41.04 to 41.07 (eight formulas) | | every symbol as transcribed | every symbol as transcribed |
| 27.05, 38.07 | | as the earlier readers had them (`A -> (A -> B) -> (A -> -B)`; index `k+n`, the second reader `k+<n or 1>`) | |

Both readers, independently: **a single C** in the innermost hypothesis, and **four opening against five
closing brackets**: after the last A two round closing brackets and then the curly one; the opening `{` and
the `(` before B are written over each other.  So the reconstruction of the review,
`(B v C) -> ((B -> A) -> ((C -> A) -> A))`, is what the ink has, up to one surplus closing bracket that is
the writer's.  The "C v" of the transcription is not on the paper.  Entered in
`notes/transcription_doubts.md`; the transcription itself is not changed.

The same packet answers part of the question on 41.09: rows 41.04 to 41.06 are read as the rule with a pair
of shared antecedents, `A -> (A' -> B)`, `A -> (A' -> C)` / `A -> (A' -> B & C)` in Fraktur, as transcribed.
Which schema "das obige Schema" of 41.09 points to is a question about the argument, not about the ink.

## 2d. Page 39 read as a whole, with nothing of page 39 in the gallery (25 Dec 2026)

The reviewer's request (`advice/adviser/08-edition`): the chain's proposal for the untranscribed row 39.10,
"zur [Ding?] gehören", was made by a reader who had rows 2, 4 and 11 of the same page before it with
*Ding* and cited them; read it again without that.

**Material.**  One Opus reader, the image-only reading of `config/eye.md`: the 22 row images of page 39,
no reading of any kind, and a gallery built without page 39 and without the six test pages (1,158 spellings;
*Ding* from 68.02 and 105.23, *Dinge* from 46.02, 88.11, 108.13, *Menge* from 92.12, 104.22, 105.22, 112.17).
No candidate word was named to the reader; it was asked to compare every recurring noun with the gallery
and to say where two gallery words fit equally.  103,000 tokens; its log shows no file outside its folder.

**Result.**  The reader wrote *Menge* in all five places the transcription has as *Ding* / *Dinge* (rows 2
twice, 4, 7, 11) and in row 10, and reported no noun that fitted two gallery words equally:

| row | transcription | blind reading |
|---|---|---|
| 2 | Ding ¤ . ¤ soll heissen ¤ gehört zur Ding ¤ | menge a . ¤ soll heissen k gehört zur menge a |
| 4 | dieser Ding gehören, so muss auch ¤ dazu gehören. | zur menge gehören , so muss auch ¤ dazu gehören . |
| 7 | … und sonst kein Element zu den Ding | … und sonst keine elemente zu der menge |
| 10 | (not transcribed; chain: betreffenden ¤ zur [Ding?] gehören und die für ¤ sind auch erfüllt, weil) | betreffende ¤ zur menge gehört und die für ¤ sind auch erfüllt , weil |
| 11 | … für den Fall, dass 5 dieser Dinge gehört. | … für den fall , dass 5 zur menge gehört . |

On the transcribed rows the reading differs from the transcription in 21 of 98 words: 5 are the noun
itself, 4 the article or preposition before it, 4 are single letters where the transcription has a formula
mark, 5 are inflection endings (which the script often leaves out) and 3 are other words.  With 2a (matching against labelled examples, with controls) and
2b (the same method tells *Dinge* from *Mengen* on row 108.12) this is the third independent test and the
first in which nobody proposed the word.  Row 10 is entered among the checked doubts and is shown on the
edition's page 39; the chain's proposal stays as the chain made it.

**Two other places of the page, not settled.**  Row 8: the transcription ends "die ersten Axiome wahr?"
with the transcriber's question mark; the reader wrote "bis" (no gallery example for either reading was
used, certainty 78).  Row 19: the transcription's "Strichungsverfahren" against the reader's
"Betrachtungsverfahren" (certainty 62; *Strichung* is not in the gallery, and the transcription's word
is the one that fits the striking-out of formulas in rows 16 to 18).  Neither is entered as a doubt.

## 2e. Three open places on pages 120 to 124 (25 Dec 2026; plan in the notebook before the run)

**Material.**  Two Opus readers, each alone, the image-only reading of `config/eye.md` on eight rows around
each place (120.09-16, 121.09-16, 124.00-07): row images and a gallery without pages 120, 121, 124 and the
test pages (1,146 spellings), no reading of any kind, no word suggested.  For rows 120.13, 121.12, 121.13
and 124.03 they gave every outline with its signs and the gallery words compared.  95,000 and 106,000
tokens; logs clean.

**Result.**  The two readings are alike word for word on all 24 rows (on the 1927 pages two such readings
differ in one word of seven).

| row | transcription / chain | both blind readers |
|---|---|---|
| 120.13 | andere Darstellung: es gibt eine umkehrbare Abbildung auf einer echten Teilmenge. | andere darstellung : es gibt eine umkehrbar eindeutige abbildung auf eine echte teilmenge . |
| 121.12 | (struck out, not transcribed) | zb in der zahlentheorie existenz der summe : |
| 121.13 | Existenz der ?? in der Zahlentheorie: | existenz der summe in der zahlentheorie : |
| 124.03 | (not transcribed; chain: „¤, ¤ liefern einen Schnitt [auf?] Ordnung ¤“) | ( „ ¤ bestimmen einen schnitt *bezüglich* / *für die* ordnung ¤ “ ) |

* **120.13**: two outlines where the transcription has one word; each matches its labelled example
  (*umkehrbar* and *eindeutig*, both from row 117.05), certainties 93/92 and 96/92.  The chain had read the
  same on the folds, and the transcription itself has "umk. eind." in longhand three rows further down.
  The endings (*eine echte* against *einer echten*) are not evidence: *echte* has no example.
* **121.13**: the outline the transcriber left open is *Summe* for both (92 and 90; both labelled examples,
  from page 13, match), and both read the same word in the struck-out first wording of the heading in
  row 12.  The formula that follows states, for every x, a relation Y with Y(0, z) only for z = x.
* **124.03, the verb**: both readers *bestimmen* (85, 78), compared with *bestimmt* and *stimmt*; the
  chain's image reader had taken it for *liefern* (86).  **Two judges** then got the row and labelled
  outlines of fourteen verbs (*liefern* three times, *liefert*, *bestimmt*, *bestimmtes*, *stimmt*,
  *besteht*, *bestehen*, *bilden*, *bildet*, *ergeben*, *ergibt*, *haben*, *erhalten*, *liegen*) in different
  orders, with no reading named: both put *bestimmt* first (82, 88) and *bestehen* second; *liefern* is in
  neither's first four.  The reviewer's conjecture *bilden* is not supported either.
* **124.03, the small word before *Ordnung***: open.  Recogniser and text pass *für*, the chain's image
  reader *auf* (58), the blind readers *bezüglich* (45) and *für die* (48), the judges *für die* (68) and
  an abbreviation in *bez-* (45).

**Control, thinner than planned.**  Five of the seven transcribed rows of page 120 in the packet are
formulas; the two with words (120.09 and the first word of 120.16) were read as transcribed, six words
of six.  So the planned criterion "about 80 % on the control rows" rests on six words.  What carries the
three entries is the agreement of independent readings and, for the verb, the judges.

The three places are entered among the checked doubts and appear on the edition's pages 120, 121 and 124;
the transcription and the chain's proposal are unchanged.

## 2f. Page 41: "folgendes Schema", and which schema "das obige" is (25 Dec 2026)

The reviewer's question (`advice/adviser/10-hertz-reply`): row 41.09 says "Aber das obige Schema genügt
nicht", directly after a displayed schema has been used with success.  Which schema?

**The computation, redone.**  The valuation of rows 41.17-22 (values w, f, a, b, c; w designated; x → x =
f → x = w, otherwise x → y = y; w & x = x & x = x, f & x = f, two different of a, b, c give f; dually for ∨):

| rule | premises w, conclusion not w |
|---|---|
| p. 40, rows 9-13: from X → B and X → C infer X → B & C | 0 of 125 |
| p. 41, rows 4-6: from X → (Y → B) and X → (Y → C) infer X → (Y → B & C) | 12 of 625 |

The formula A → (B → A & B) of row 41.08 has the value f for A = a, B = b; both distributive laws fail at
6 of 125 places; modus ponens preserves w.  This is the reviewer's table, reproduced.  So the valuation
shows that the distributive laws cannot be derived with the rule of page 40, and it does not fit the rule
displayed on page 41: **"das obige Schema" is the schema of page 40**, and "dieses Schema" in row 10 the same.

**The word that points forward, row 41.03.**  The transcription has "würde genügen vorliegendes Schema".
Page 41 has been read blind five times in earlier experiments (image-only readers with the full, the
eight-page, the two-page and the diary gallery; the chain on its fold): all five have "folgendes Schema".
Two judges then got the row and 27 labelled outlines of 22 words in *folg-*, *vor-* and *lieg-* (different
orders; told that a label can be wrong): for both the outline is the one labelled *folgendes* (56.08) and
equally the one labelled *vorliegendes* (38.17), which they named as a label they would doubt: after the
stem the *folg-* words have a wide round bowl and a small hook, the *vor-* words a short straight
downstroke with a sharp angle.  42,000 tokens each; logs clean.

With "folgendes" the passage reads: for the conjunction the following schema would suffice (rows 4-6);
it yields II 3); but the above one (page 40) does not suffice, as the valuation shows.

Entered among the checked doubts: 41.03 and 38.17 (the transcription's only other "vorliegendes": "hier
vorliegendes System von unabhängige Axiome", before a displayed system), and 41.02 "gelangt" against the
five readers' "gelingt" (no labelled example, so no judge).  The translation of page 41 has the
referent as a translator's note.

**A lead, not checked.**  Both judges also doubted the label of 22.16 "Folgen [der systematischen
Anordnung]": by its shape the outline belongs to the *vor-* group.

*Checked on 25 December (after this section was written).*  The other worker searched all pages for the
nearest outlines (`advice/adviser/16-headings`) and proposed *Fragen der systematischen Anordnung*, with
*vorhanden* for the "vorhaben" of 22.20 and *distributiven* for the first "disjunktiven" of 8.25.  A
reader who was told no word sorted his three shuffled, unlabelled sheets by shape: 22.16 went with
ten *Frage*, two *Frege* and the one *Fragen* (the only other outline with the longer ending), apart
from *folgen* and from *Vorteil*; 22.20 formed a pair with the *vorhanden* of 31.16; 8.25 went with the
two *distributiven* of page 42 and 8.26 with the *disjunktiv-* outlines.  The reader read none of the
words.  The three places are entered in `notes/transcription_doubts.md`. See the
[comparison key and counts](../advice/adviser/16-headings/blind.md).

## 2g. Places proposed by the other worker: a blind reader and a judge (25 Dec 2026)

The other worker proposed readings for single places from the argument and from a search for like
outlines (`advice/adviser/32-avoidance`, `35-triples`, `36-recursion`), and wrote scripts that cut
shuffled crops for a reader who is told nothing.  I read the scripts and ran none of them: their crop
boxes and prompt texts were taken out as data, the crops cut from our page images with a seed of my own
(`from_original` in their kit reproduces those images), the keys kept in a folder the reader could not
see.  No test page among the eleven pages.

**The blind reader** (Opus; four packets, ten stages, each answered in a file before the next was
opened; 95,907 tokens, 35 tool calls; tool log clean).  It was told no word, no page and no proposal.
It said itself that folder listings showed it the file names of later stages early, and that from the
second packet on it recognised outlines met before.

| place | the other worker | the blind reader |
|---|---|---|
| 106.12 | f((y)), where my note had f(f(y)) | "two opening, y, two closing parentheses … certain"; counts 3 + 3 and 4 + 4 |
| 107.07, 107.08 | z = y + b and b · n, where my notes had a | picked the two letters out of nine shuffled ones as altered: b over an earlier a ("probable, near certain" and "probable") |
| 107.04 | a + n above a struck n + a (my note) | the same, read without the note |
| 99.17, 99.18, 99.21 | 4 bis k; 1 1 4 bis k k k; k-zählig identisch | 3, 4, k; 114, kkk; k: "certain"; the joining sign "oder (probable), alternatives und or bis"; the two word groups (*erfüllbar* with 98.13, 99.07, 100.11; *identisch* with 98.07, 100.15, 82.06; row 100.12 has both) as proposed |
| 99.12 | *Tripeln* (from the argument; nearest outline *trivialen*) | with *trivialen* 43.20 ("probable"), apart from 99.03 = 99.18 |
| 32.28, 33.14 | *Vermeidung*, where the transcription has *Vermehrung* | one word with 58.18 and an outline of 59.04 ("certain"); begins like *Vermeidbarkeit* 37.18; unlike the two *mehr*.  The word itself not read (guesses *Anwendung*, *Ableitung*), though the controls *Bemerkung* and *Beziehung* were |
| 58.18-19 and 59.04 | *Vermeidung von Kollisionen!* in the margin of 58, repeated in the untranscribed line 59.04 | the margin note ends in a reference mark with two bars and "S. 59."; the same mark stands on page 59 before the sums; the note's three signs are the last three of 59.04; the second sign of 59.04 goes with *auf die*, not with *für die* |

So the three formula readings stand, and with them the mathematics the other worker gave for them: (y)
is the successor, and the examples of 107 come out as a + n and b · n.  They had all three before
looking at the photographs; my notes of 23 December had all three wrong.

**The judge.**  For the heading word the reader's grouping is shape evidence without a name.  The
transcription's only *Vermeidung* stands in "Regel der Vermeidung von Kollisionen." (64.03), on a test
page, which is why the other worker's search and the reader did not have it.  Plan, expectation and rule
were written into the notebook before the run.  One row crop of page 64 went into a judge's folder as a
labelled example; I have not looked at it, and nothing of it reaches a recogniser, a gallery or a
reader of the chain.  The judge (Opus, not told the question; 67,774 tokens, 17 tool calls; log clean)
got eleven row crops with the transcription's words (64.03 and ten rows holding *Vereinfachung*,
*Vertauschung*, *Verbindung*, *Vereinigung*, *Unterscheidung*, *Anwendung*, *Bedeutung*,
*Vermeidbarkeit*, twice *mehr*), the four outlines without labels, and in a second stage the line 59.04
and the margin note of 58 without labels.

* All four outlines are one word, and for each the first choice is ***Vermeidung*** of 64.03: the outline
  of 59.04 "certain", that of 58.18 "close to certain", the two headings "probable to certain", after
  the second stage "nearly certain".  What decides it: after the taller slanted stroke a long, shallow,
  almost straight link to the descender.  Second choice *Verbindung*, rejected: its link is short, steep
  and bent.
* The judge's reservation: the small loop at the head of the descender is open in 64.03, filled or
  flattened in the two outlines that stand before *von Kollisionen*, and not visible in the two
  headings.  Since the loop varies among three outlines that are followed by the same two signs, it
  takes this for variation of the hand.
* In both unlabelled passages it found *von* and *Kollisionen* "certain", stroke for stroke as in 64.03,
  directly after the outline in question.
* It notes that two of the four outlines are cut from the two passages: five specimens in all.

By the rule: both headings are entered as "supported by the ink: *Vermeidung*", the transcription
unchanged.  What the check cannot give: there is no labelled *Vermehrung* in the manuscript to set
against the outline, so the judge could say "the same as *Vermeidung*" and could not say "unlike
*Vermehrung*"; the reader's finding that the outline shares nothing with *mehr* is the only evidence on
that side.  The sense agrees (the other worker's proof figures, and Hertz 1923: "Man kann nun
akzessorische Elemente ganz vermeiden"), which by our rule ranks and does not decide.

The first word of the sentence in 59.04 stays open between *Achtung* and *Richtung*; 99.12 between
*trivialen* and *Tripeln*; the joining sign of 99.17/18 between *bis* and *oder*.  All places are in
`notes/transcription_doubts.md` (last section) and at the head of block D of the edition pages 32, 33,
58, 59, 99, 106 and 107.

**A second judge for these three places (afternoon; 123,000 tokens, 30 tool calls, tool log clean).**
Plan, expectation and rule were in the notebook before the packet was built.  The judge was told no
candidate and got 24 labelled rows of the manuscript, shuffled (five *trivial-*, the only *bis*, five
*oder*, four *und*, *Richtung*, four *Betrachtung*, *Betracht*, three words in A-…-ung), four unlabelled
outlines and, after its first answer was written, the two row ends and the heading line.

| place | what I expected | what the judge found |
|---|---|---|
| 99.12 | with the labelled *trivial-* words, apart from the pair 99.03 = 99.18 (0.55) | 99.03 and the word of 99.18 are one word ("certain") and 99.12 is the same stem with the wave of an ending ("certain for the stem").  Against *trivial-*: beginning, final loop and the wave of *trivialen* 43.20 agree; but all five labelled forms run out in a sharp spur at the lower left on a bent stem, the three outlines of page 99 have a straight slant into a rounded foot, "5 of 5 against 3 of 3, with no intermediate form".  The same word as *trivial-*: "a guess, and rather unlikely" |
| the sign of 99.17 / 99.18 | *oder* (0.45), *bis* (0.25) | one sign in both rows ("certain"), and it is the *bis* of 30.01, "certain as a matter of shape": ring at the upper right closing on the up-stroke, no leg.  All six *oder* have an upright bowl, a level joining stroke and a heavy leg; not *und* |
| first word of 59.04 | beginning not that of *Richtung*, ending as in *Betrachtung* (0.5) | from the foot of the long up-stroke to the end it is *Richtung* 17.13 ("certain"); the beginning is a level stroke meeting the up-stroke above its foot, where *Richtung* and *richtiger* have a short falling stroke meeting it at the foot, and the first sign of the same line has that falling stroke.  "Probably a different word that ends exactly as Richtung" |

Two of my three expectations were wrong, and in the same direction: at all three places the judge's
finding is what the other worker's reading needs (*Tripeln* begins and ends like *trivialen* and is
another word; *bis*; a word in *-chtung* that does not begin like *Richtung*).  By the rule fixed
beforehand none of the three is entered as "supported by the ink": for 99.12 and for the sign the two
readers disagree (the blind reader had 99.12 with *trivialen* and the sign as *oder*, both "probable"),
and for 59.04 no labelled *Achtung* exists.  What has changed is the ranking: each row of the doubts
table now names the other worker's reading as the better supported one and says on what.  The limit is
the same as before: one labelled *bis*, no labelled *Tripel*, no labelled *Achtung* in the 56
transcribed pages we have rows for.

## 3. Still to do

* 124.03: the small word before *Ordnung*.
* 40.25 / 41.09 (the page turn) and 86-87 as one argument.
