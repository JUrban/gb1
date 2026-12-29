# The 1927 notebook: pages read by the chain

Ninety-two pages of Bernays's notebook of 1927 (`photos/PB-Vorl1927`), read on 25 December 2026 by the
chain of `reports/pipeline.md`: everything from the page the writer numbered 17 to the end of the notebook
(page 108), except pages 20 and 21.  **These are machine readings.  Nobody has checked them against the
manuscript.**  They are here so that they can be read, checked and corrected.

**To read the text through:** [`text.md`](text.md) has the running text of all 92 pages in the writer's
order in one file (`scripts/ms1927/running_text.py`; the same text as at the end of each page file).

**In English:** [`en/`](en/README.md) has every page in English, one file a page; [`en/text.md`](en/text.md)
has the 92 pages in one file and [`notebook_en.md`](notebook_en.md) the whole notebook.  It is a machine
translation of this machine reading, made on 27 December 2026 (`scripts/ms1927/english.py`, model
`claude-sonnet-5-6`): word by word where English allows, the unread places, doubtful readings and struck
passages marked as in the German, nothing supplied and nothing mended.  A program accepted each page (formulas
character for character, the same marks).  On pages of the 1929/30 lecture hidden among the work the
translators supplied none of 20 technical terms that had been taken out.  A second reader compared twenty
pages with the German, ten of them with a fault planted by program: it found all ten and none of its own that
changes the meaning ([`english_review.md`](english_review.md); its three doubtful findings are listed there,
not applied).  The pages were translated in batches, in reading order: a sentence that runs over a page
break is translated as one sentence, so a word can stand on the other side of the break than in the German
(one of the three findings is such a verb).  Every error of the reading is in the English too.

None of these pages has a full transcription.  Ten of them carry a transcribed passage (marked in the
table); those passages were kept away from everything that reads the photographs and were used once, after
the run, to measure it.  The writer's pages 1 to 16, 20 and 21 have a transcription and were read earlier
as development and test pages; they are not among the 92.  Their readings, as they stand in those runs, are in
[`earlier_pages/`](earlier_pages/README.md) (eighteen pages, kept apart: not one frozen run; the second reading of the formulas on six of them), so the whole notebook, 110 pages, can be read here: [`notebook.md`](notebook.md) has the running
text of all of them in the writer's order (`scripts/ms1927/whole_notebook.py` joins the two files, no word changed).

## How far to trust them

Measured on fifteen blocks of the transcription that the chain was not built on (`reports/ms1927.md`,
sections 2e and 2f), the running text at the end of each page file had **about one word in six wrong**:

| blocks | words | wrong, long stretches without a counterpart left out: block cut once | cut up to twice | wrong, every word inside a block counted |
|---|---|---|---|---|
| six on the writer's pages 12 to 21 (read earlier, not in this folder) | 1,110 | 206 = 18.6 % | 197 = 17.7 % | 238 = 21.4 % |
| nine on the writer's pages 73 to 105 (pages of this folder) | 711 | 85 = 12.0 % | 84 = 11.8 % | 246 = 34.6 % |
| together | 1,821 | 291 = 16.0 % | 281 = 15.4 % | 484 = 26.6 % |

The columns differ in what they do with words of the reading for which the transcription has nothing.
A block of the transcription is not always one unbroken passage: on the later pages the editors
transcribed the prose and left out the rows of formulas between two passages (once three whole pages), and
everywhere they left out struck-out passages and notes in the margin.  The right-hand column takes each
block for one passage and counts every word of the reading inside it; that is how an earlier version of
this page counted, and on the later pages it mostly counts passages that the reading has, at another
place than one unbroken window allows (five of the nine blocks are two passages; the four that are one
passage have 6 to 19 % in either column).
The columns to the left let a block fall into two or three pieces and do not count a stretch of fifteen
or more words of the reading between two pieces.  Shorter stretches (a struck word, an insertion) are
counted in all.  That the five blocks are two passages does not rest on the reading alone: each of the
five cuts falls exactly on a line break of the transcription.  But the same allowance would also forgive
a stretch of fifteen invented words inside a passage (the second worker showed this on pages where the
truth is known), so the left-hand figures are a lower bound and the right-hand one an upper bound of what
was misread.  None of them is the error of a transcription made from these readings: words that are right
but stand at the wrong place count as wrong, and what the editors left out is not measured at all.

The nine later blocks are the cleaner test: nothing of the reader stages, the layout step or the way the
results are put together was developed on them, and the run was frozen before they were scored.  They are
prose passages on pages with many formulas.  For the pages of this folder that are prose throughout (the
writer's 17 to 72) the first row is the nearer guide, for the later ones the second.

The confidence marks in the page files (plain, `[Wort?]`, `⟨Wort?⟩`) were calibrated on the 1929/30
manuscript.  On the same fifteen blocks (1,792 words of the reading, struck text kept, long stretches
without a counterpart left out):

| | share of the words | mean mark | right |
|---|---|---|---|
| printed plain, high confidence (H) | 60 % | 0.95 | 92.9 % |
| printed plain, medium confidence (M) | 38 % | 0.79 | 83.7 % |
| printed as `[Wort?]` | 2 % | 0.58 | 13 of 30 |
| all | | 0.885 | 88.6 % |

So the marks are honest about reading: they promised 88.5 % and 88.6 % were right.  What no mark on a word
shows: 4 % of the words of the transcription were missing from the reading (80 of 1,821); 3 % of the words
of the reading inside the passages stood where the transcription has no word (51 of 1,792: struck text
that was kept, words written apart, insertions at the wrong place); and the long stretches that are not
counted above.  The section "The page as written" in each page file shows what the layout reader took as
struck or moved; look there first when a sentence does not run.

**Where to read.**  Each page file ends with the running German text in the writer's order: insertions
at their place, text that belongs to another page on that page, struck-out text as ~~struck~~.  The list of
rows above it is for checking a word against the photograph.

On pages not yet collated (see the next section) formulas are not read; `¤` stands where one is, and on the later pages that is much of the page.  Symbols
between words are a known weakness: Greek letters in a line of text were often read as short words by
the recogniser ("durch", "wieder", "der"), and the image readers corrected many but surely not all.
Endings are mostly not written in this shorthand and were decided by grammar.

## Second pass: collated against the photograph

After the chain, two more readers go over a page (`scripts/ms1927/collate.py`; notebook entries of 25
December 2026, "plan H" to "packet v2").  An *editor* reads the text alone and lists the places that cannot
be right as they stand.  A *collator* then goes through every row with the enlarged photograph, the reading
with its words numbered, the record of the layout step, the editor's doubts, a sheet of the writer's signs
for seventy frequent words and two sheets that show how the writer's formulas look and how an editor typed
them, and writes down what the paper shows otherwise: writing passed over, additions put in the wrong row,
struck words taken as valid and valid words taken as struck, and the formulas, which until then were only
marked.  Every change carries a certainty and what the collator saw; changes below certainty 60 are listed
as doubts and not applied.  A collated page file has the section "Collated against the photograph" with
that list, and its running text at the end is the collated one.

What it is worth, on the same fifteen blocks (seventeen pages, counts only, nothing of those pages seen by
the person who built the pass): words that differ from the transcription 281 → 235 of 1,821 (15.4 % →
12.9 %); single changes that repaired a word 47, that broke one 4.  The gain is on pages with additions
and struck passages (the writer's 12 to 21: 197 → 151); on pages of formulas the words stay as they were
(84 → 84).  Formulas: of 151 on the collated pages of those blocks 121 were typed symbol for symbol as the
transcription has them (80 %), 20 differ in a sign, 10 were not read (four of the seventeen pages collated a
second time, with the sheets of the writer's notation, which the other thirteen did not have; without the
sheets it was 92, and 30 more that differed only in the alphabet of a capital).  Two collations of the same four pages agreed on
what they removed, struck, moved and read differently (43 of 49 such changes) and on the word count (113
and 113), but only half of what one of them added was added by the other (8 of 17 insertions): an added
small word is the least certain kind of change.

**What the remaining difference is made of: not settled.**  After the second pass 228 of the 1,812 words
of those blocks differ from the transcription (cancelled words left out): 142 places where the two have
different words, 29 words only this reading has, 57 only the transcription has.  The transcription is a
working draft: it leaves many endings as the shorthand has them (at 31 of the 43 places that differ in the
ending alone only this reading's form is possible German), and 32 of the 57 words that only it has are in
this reading, at the place or elsewhere on the page.  That accounts for part of the difference.

For the rest there is **no error rate**.  The 142 places were put to readers of the chain's own kind, who
had the photograph, the row as this reading has it and both words unnamed; they chose this reading's word
at 103 and the transcription's at 18.  A control on 25 December showed what that is worth: readers given
the same typed rows and **no photograph** chose this reading's word at 126.  The sentence decides, with
or without the ink, so an earlier statement here ("by those verdicts 2 to 3 % of the words are errors of
this reading") is withdrawn.  What can be said: the 19 places where a judge with the photograph went
against this reading are a floor (1 % of the words), the 12.6 % counted against the draft is the ceiling.

**A judge without a sentence (night of 25 December).**  One judge form has since passed its tests: the
judge sees a single outline cut out of its row and labelled outlines of the two candidate words from the
other manuscript, and nothing typed.  At places with a known answer it was right at 63 of 66 on this
notebook and at 55 of 58 on the 1929/30 manuscript, whichever kind of word was the true one.  At the 100
places of the held-back blocks where this reading and the draft have two different words (endings apart)
it chose this reading's word at 76 and the draft's at 13, and could not decide 11.  Assuming that one of
the two words is right and that its rates at the planted places hold at real differences too, that makes
this reading's word the right one at about 87 % of the decided places (79 to 100 %).  On 26 December the
same test on the 1929/30 pages was repeated by a reader of another make: it also preferred the machine reading,
but 14 points less often than these judges (64 % against 78 % of decisions over 130 places), so the 76 of 89 is one make's
observed preference, and the 87 % follows from it only under the assumptions named.  On the 1929/30 pages the two
makes never disagreed where both were sure, and they parted only in uncertain decisions; read the same way, the
firm part here is the 38 places where the judge was sure (certainty 90 or over, where it had 41 of 41 planted
places and 12 of 13 controls of this notebook right): this reading's word 35 times, the draft's 3 times.
Its controls of a harder kind (the true word against the recogniser's own first word) were at 82 %, under
the bar set beforehand, and both figures are given in `reports/ms1927.md` (section 2h, H19).  The judge
is of the same make as this reading's own image stage, so a mistake tied to one outline could be shared;
on the 1929/30 sheets a reader of another make, working blind, made the same choice at 37 of 43 places.  The endings and the words that only one
side has are outside this test, so there is still no single error rate; but the word-for-word differences
from the draft are for the most part the draft's.

Only a witness of another kind can say more: a person who reads the script (a sheet for thirty places is
in `reports/human_check/`), or a second, independently built reader.  Since 25 December a word that the
image reader looked at and called unsure is printed as doubtful whatever its class.

**Endings.**  The shorthand often does not write the ending of a word.  This edition prints the ending
that the sentence asks for; the working transcription mostly leaves the word as the outline has it.  43 of
the 142 places where the two have different words differ in the ending only, and a judge of the grammar
who saw no image found this reading's form the only possible one at 31 of them, the transcription's at 4
(`reports/ms1927.md`, section 2h).  A printed ending is therefore the editor's, not the writer's ink.

**Against a finished transcription.**  The 1929/30 manuscript has one.  On four of its pages that no stage of
the chain had seen, the chain as used here differs at 18 of 361 words (5 %); looked at one by one, 4 are
misread or missing words, 6 are endings, 8 are word division or typing.  Of 38 formulas 30 are right, 3
have a wrong letter, 5 differ in a bracket or an argument.  That is the hand the recogniser was trained
on, so this notebook will be worse; how much worse is what the check sheet in `reports/human_check/`
is for (`reports/ms1927.md`, section 2i).

**The formulas, read twice.**  On the 54 pages that hold a formula of eleven or more symbols, a second
reader (another model, which had the photograph and not this reading) typed every formula again.  Where
the two readings of a formula of four or more symbols are the same symbol for symbol, the formula is
printed plain; where they differ, or the second reader typed none, it is printed `[$…$?]` and both
readings stand in the page's section "The formulas, read a second time".  The two agree at 504 of 652
such formulas (224 of 314 of eleven or more symbols).  A formula is compared with the second reading at
its own formula mark; only formulas without a mark are paired by likeness.  The commonest difference is which German capital
a letter is (𝔎, 𝔏, ℭ and 𝔅 are close in this hand), then where a formula ends.  What agreement is worth:
on eight pages of the 1929/30 manuscript 54 of 57 agreed formulas were right as written, against 1 of 14
where the readers differed; on the held-back blocks of this notebook 19 of 26 agreed formulas stand as
the draft transcription has them, 2 differ in the coding of one sign, and at the other 5 a judge shown
the ink found this reading's form at 4 and the draft's at 1 (`reports/ms1927.md`, section 2j).  So a
plain long formula on those 54 pages is right about nine times in ten; a marked one is more likely
wrong than right in at least one symbol.  The 38 other pages have short formulas only and no second
reading.

**A third look at single letters.**  Many of the marked formulas are one question asked again and again:
on a page the first reader types one letter and the second another at every place (60 of the 148 marked
formulas hold such a pair).  For each pair with three or more places on a page a third reader was shown
the photographs of the rows and **nothing typed about them**, the two candidates in an order drawn at
random and not whose they are, and rows of other pages on which both readers typed each candidate.  Only
rows were asked in which neither letter stands anywhere else: ten questions on eight pages, 43 rows.
Every row was decided, every question with one voice: nine for the first reader's letter and one for the
second's (page 95: 𝔏 where the first reader typed 𝔅).  The 45 formulas that differed in nothing but the
letter are printed plain, 4 of them with the letter changed; **103 of the 652 stay marked**.  Both earlier
readings and the verdict stand in the page's table.

The judges were tested first on rows of the 1929/30 manuscript with the key's letter among the two
candidates: 44 of 44 scored rows right, where a reader without the photograph has an even chance.  (An
earlier form of this stage also showed the judge the row as typed, with the letter blanked.  A control
showed that such a question can be answered from the typed row alone, 65 of 66, so that form was dropped;
its verdicts on these pages were the same at every row asked in both forms.  `reports/ms1927.md`, section
2k.)  A verdict is still a reading by a model of the same kind as the first reader; it is recorded as
such, and no person has checked one.

**The formula marks left.**  After these stages 28 places stood as `¤`: a formula on the paper that nobody had typed.
They went before two channels that did not see each other (28 Dec 2026).  Two readers got the row, its neighbours
and the photograph of the row, and no argument; 14 hidden controls lay among their 42 rows (a typed formula taken
out, a mark set between two words), and each reader had all 14 right.  They typed the same at the same place at
11 of the 28 marks.  A third reader got the typed pages of the 20 pages concerned and **no photograph**, and was
asked what the sentence and the argument fix at each of 64 numbered places, or that they fix nothing: among
them 28 typed formulas taken out (named at 24, the one that stood there at 20) and 8 places between words (no
formula named at any).  **A mark is printed as a doubtful formula `[$…$?]` only where both readers of the ink
typed the same and the reader of the argument, alone, named that formula: 3 marks.  It is taken out only where
all three found nothing: 2 marks.  23 stay `¤`**, and what the readers typed there is listed in the page's
table as candidates, not as text.  The held-back transcription cannot check these five places: three lie on
pages it does not cover, and at the other two its formula score is the same before and after.  Folders [`unread_marks_h90`](../../annotations/ms1927/unread_marks_h90/README.md) and
[`unread_marks_h91`](../../annotations/ms1927/unread_marks_h91/README.md); programs `scripts/ms1927/marks.py`,
`scripts/ms1927/marks_argument.py`.  The English of three of the four pages was changed at the mark by program
and that of page 84 translated anew.

**What the marked formulas differ in (28 December 2026).**  Sorting the places where the two readings of a
formula differ showed that most are not about a sign: the two readers type the same signs and one of them
more at an end, or the same signs in another alphabet (`formulas.differ_in`; each page's table now says
which).  Three things were done with that.  (1) At ten places the two had typed the same signs in the same
order and only divided them into formulas differently; these count as one reading
(`formula_check.py`; found first by the second worker, `advice/adviser/112-boundaries`).  (2) A reader
who saw neither typing typed 35 long formulas a third time; the ten it typed as the first reader had, sign
for sign, are printed plain ([`annotations/ms1927/third_h94`](../../annotations/ms1927/third_h94/README.md)).
(3) On the fifteen blocks of this notebook that have a draft transcription, held back from all development,
the draft has the first reader's formula at 25 of the 31 places where the second reader typed another, the
second reader's at none, and the first reader's letter at 34 of 35 letters typed in two alphabets
([`annotations/ms1927/keyed_h95`](../../annotations/ms1927/keyed_h95/README.md)).  By a rule fixed
beforehand, a second reading that differs only in the alphabet of letters no longer marks a formula.
**54 long formulas are now printed as doubtful after two readings** (43 where the two differ and
nothing settled it: 19 in where the formula ends, 17 in a sign, 6 in the alphabet of one name, 1 in both
ends and alphabet; 11 where the second reader typed none).  Until the evening of 28 Dec 2026 they were 68.  (First the six rows of one
name: one reader types it as a group of German letters, the other in Latin letters, and the comparison had
taken the group apart wrongly and counted a sign difference; found by the other worker,
`advice/adviser/117-signs`.)  Then the 23 places that differ in a sign and those six rows went before **a
reader who had both typings in an order drawn at random, the typed pages and enlarged photographs of each
place**, and who works from the argument to the ink and back: where exactly do the two differ, which stroke
would tell them apart, is it there
([`annotations/ms1927/arbiter_ink_h99`](../../annotations/ms1927/arbiter_ink_h99/README.md); notebook H99).
The reader passed its hidden controls (the true formula at 16 of 16 chosen among 17, the true alphabet at 4
of 4, a wrong formula taken at 1 of 3 where both were wrong).  By the rule fixed beforehand: **where it
found the first reading in the ink with certainty 80 or more the formula is printed plain (12, six of
them the name, which is in German letters); where it found the second, the second is printed, as doubtful
(6); 11 stay as they were.**  At a sign the second reader's formula was the one in the ink at 6 of 16
places decided, so the mark at a sign dispute was no formality.  The same stage then took the 28 places that differ only in **where the formula ends**
([`annotations/ms1927/arbiter_ink_h100`](../../annotations/ms1927/arbiter_ink_h100/README.md); notebook
H100), each sitting gated by its own controls (20 of 20 answered as built, among them five runs that are not
in the ink, all refused, and five runs cut off, all restored): 9 more formulas are printed plain, 8 print
the second, longer reading as doubtful, 11 stay.  **Where the two readers differ at an end, the longer
typing was the one in the ink at 23 of 25 places decided**: these readers leave ink off, they seldom add
any; eight of the fifteen runs the first reader had left off stand at the edge of a row.  Two longer
readings were not printed because their extra run already stands in the text as the next formula.  No key
reaches these places (the draft pairs with one, and agrees with the reader there), the reader is of the
first reader's make.  **A reader of the other make (`claude-sonnet-5-6`) then looked at the 35 places
the two rounds had decided**, in the same way, with controls of its own and without any trace of the first
answers ([`annotations/ms1927/arbiter_ink_h103`](../../annotations/ms1927/arbiter_ink_h103/README.md);
notebook H103): it confirmed 26, left 2 undecided and chose the other typing at 7, and those seven are
doubtful again.  At a sign and at an end the two makes agree at 26 of the 27 places both decided.  At the
alphabet of the one name on six rows they differ on every row, each seeing the letter its own make had
typed: that letter is open, and the pages say so.  **Two readers who typed the same signs and divided them differently are one reading, also
where a comma, a list label or a formula of the reader's own stands between or beside the pieces** (29 Dec 2026, notebook H107, after the other
worker's note `advice/adviser/126-borders`): at six places the chain had counted such a pair as two readings; at two of them (page 80 row 15,
page 89 row 11) H100 had printed the longer typing beside the ink it repeats, so that an implication and a list label stood in the text twice.
Those places are now printed once, in the collator's division, without a doubt mark, and the tables of the pages say that the round's
outcome is not applied there.  The alphabet of the one name has since been asked of both makes without any typing in front of them
([`script_groups_h105`](../../annotations/ms1927/script_groups_h105/README.md), [`script_groups_h106`](../../annotations/ms1927/script_groups_h106/README.md)):
both set the same four capitals apart as neither plain shape, and name different scripts there; it stays open.  The sentence above, that a marked formula is more likely wrong than right, was measured on the
1929/30 manuscript; on the keyed blocks of this notebook the draft has the marked long formula at 9 of 12
and the unmarked one at 37 of 48, so the mark told little apart here.  For the places that
differ in a sign there is no key.

**Which chain made this.**  [`PROVENANCE.json`](PROVENANCE.json) names the chain (gb1 chain v3: v2, which read the pages, and one stage added, the third look at letters), the
commit of the code, every stage with its model, the number of readers and their tokens for each of the
two runs, and for each page the stages it went through.  Every page file names the chain in its
statement on top.  Results made later with another chain or model carry the same kind of record, so that
they can be set side by side.

**Struck-out text.**  The running text at the end of each page file has the passages that are struck out
on the paper at their place, as ~~struck~~: about 1,560 words and formulas in 162 passages on 66 pages.
The readers went over them once and with less care than over the rest: of 21 cancelled words that the
transcription types, 14 came out right.  `text.md` leaves them out.

Where the writer's mark sends a passage to another page, the chain reads it there (the table below says
so in the remark); the collator's changes for such rows are listed on the page where the rows are written
and show in the running text of the page that took them.

<!-- collated pages: written by scripts/ms1927/collate.py edition -->
92 of the 92 pages are collated so far: 1940 changes applied, 1366 of them formulas read; 23 formula marks left unread; 244 doubts listed and not applied.

| page | no. | changes applied | of them formulas read | formula marks left | doubts listed, not applied |
|---|---|---|---|---|---|
| [17](p017.md) | 17 | 23 | 16 | 3 | 5 |
| [18](p018.md) | 18 | 31 | 28 | 1 | 2 |
| [19](p019.md) | 19 | 39 | 27 | 0 | 1 |
| [22](p022.md) | 22 | 7 | 2 | 0 | 1 |
| [23](p023.md) | 23 | 10 | 2 | 0 | 0 |
| [24](p024.md) | 24 | 12 | 0 | 0 | 3 |
| [25](p025.md) | 25 | 11 | 0 | 0 | 6 |
| [26](p026.md) | 26 | 10 | 3 | 1 | 3 |
| [27](p027.md) | 27 | 15 | 10 | 0 | 7 |
| [28](p028.md) | 28 | 30 | 0 | 0 | 4 |
| [31](p031.md) | 29 | 13 | 9 | 0 | 4 |
| [32](p032.md) | 30 | 21 | 14 | 0 | 4 |
| [33](p033.md) | 31 | 10 | 6 | 0 | 4 |
| [34](p034.md) | 32 | 30 | 24 | 0 | 2 |
| [35](p035.md) | 33 | 9 | 5 | 0 | 3 |
| [36](p036.md) | 34 | 37 | 30 | 0 | 0 |
| [37](p037.md) | 35 | 34 | 30 | 0 | 5 |
| [38](p038.md) | 36 | 8 | 6 | 0 | 3 |
| [39](p039.md) | 37 | 22 | 15 | 0 | 4 |
| [40](p040.md) | 38 | 16 | 13 | 0 | 1 |
| [41](p041.md) | 39 | 14 | 2 | 0 | 5 |
| [42](p042.md) | 40 | 14 | 10 | 1 | 3 |
| [43](p043.md) | 41 | 6 | 5 | 0 | 1 |
| [44](p044.md) | 42 | 8 | 3 | 0 | 2 |
| [45](p045.md) | 43 | 17 | 13 | 0 | 2 |
| [46](p046.md) | 44 | 20 | 14 | 0 | 3 |
| [47](p047.md) | 45 | 22 | 16 | 1 | 7 |
| [50](p050.md) | 46 | 19 | 14 | 0 | 6 |
| [51](p051.md) | 47 | 15 | 10 | 0 | 3 |
| [52](p052.md) | 48 | 9 | 6 | 0 | 2 |
| [53](p053.md) | 49 | 34 | 22 | 0 | 1 |
| [54](p054.md) | 50 | 16 | 11 | 0 | 5 |
| [55](p055.md) | 51 | 25 | 18 | 0 | 2 |
| [108](p108.md) | 52 | 13 | 6 | 0 | 1 |
| [56](p056.md) | 53 | 8 | 5 | 1 | 2 |
| [57](p057.md) | 54 | 23 | 18 | 0 | 3 |
| [58](p058.md) | 55 | 43 | 30 | 0 | 1 |
| [59](p059.md) | 56 | 52 | 33 | 0 | 5 |
| [109](p109.md) | 57 | 18 | 12 | 0 | 0 |
| [60](p060.md) | 58 | 27 | 20 | 0 | 0 |
| [61](p061.md) | 59 | 7 | 0 | 0 | 1 |
| [110](p110.md) | 60 | 14 | 3 | 0 | 2 |
| [62](p062.md) | 61 | 23 | 13 | 0 | 2 |
| [63](p063.md) | 62 | 18 | 10 | 2 | 7 |
| [64](p064.md) | 63 | 7 | 6 | 0 | 1 |
| [65](p065.md) | 64 | 14 | 6 | 0 | 6 |
| [66](p066.md) | 65 | 8 | 7 | 0 | 9 |
| [67](p067.md) | 66 | 0 | 0 | 0 | 0 |
| [68](p068.md) | 67 | 8 | 6 | 0 | 0 |
| [69](p069.md) | 68 | 2 | 1 | 0 | 0 |
| [70](p070.md) | 69 | 11 | 10 | 0 | 0 |
| [71](p071.md) | 70 | 3 | 0 | 0 | 0 |
| [72](p072.md) | 71 | 2 | 0 | 0 | 1 |
| [73](p073.md) | 72 | 4 | 0 | 0 | 0 |
| [111](p111.md) | 73 | 7 | 4 | 0 | 0 |
| [74](p074.md) | 74 | 7 | 7 | 0 | 2 |
| [75](p075.md) | 75 | 38 | 30 | 0 | 2 |
| [112](p112.md) | 76 | 24 | 20 | 0 | 3 |
| [76](p076.md) | 77 | 37 | 22 | 0 | 1 |
| [77](p077.md) | 78 | 25 | 19 | 0 | 3 |
| [78](p078.md) | 79 | 26 | 24 | 0 | 1 |
| [79](p079.md) | 80 | 26 | 19 | 0 | 0 |
| [113](p113.md) | 81 | 17 | 14 | 1 | 4 |
| [80](p080.md) | 82 | 42 | 28 | 0 | 1 |
| [81](p081.md) | 83 | 40 | 33 | 1 | 3 |
| [114](p114.md) | 84 | 20 | 19 | 0 | 0 |
| [82](p082.md) | 85 | 25 | 17 | 1 | 1 |
| [83](p083.md) | 86 | 17 | 14 | 2 | 3 |
| [84](p084.md) | 87 | 29 | 20 | 2 | 6 |
| [85](p085.md) | 88 | 27 | 21 | 0 | 1 |
| [86](p086.md) | 89 | 23 | 16 | 0 | 2 |
| [87](p087.md) | 90 | 18 | 7 | 1 | 6 |
| [88](p088.md) | 91 | 13 | 10 | 0 | 1 |
| [115](p115.md) | 92 | 33 | 25 | 1 | 3 |
| [89](p089.md) | 93 | 27 | 16 | 0 | 6 |
| [90](p090.md) | 94 | 37 | 28 | 0 | 3 |
| [91](p091.md) | 95 | 26 | 19 | 0 | 3 |
| [92](p092.md) | 96 | 23 | 16 | 2 | 6 |
| [93](p093.md) | 97 | 40 | 35 | 0 | 2 |
| [94](p094.md) | 98 | 32 | 28 | 0 | 3 |
| [95](p095.md) | 99 | 36 | 30 | 1 | 1 |
| [96](p096.md) | 100 | 35 | 31 | 0 | 1 |
| [116](p116.md) | 101 | 32 | 27 | 0 | 3 |
| [97](p097.md) | 102 | 25 | 24 | 0 | 2 |
| [98](p098.md) | 103 | 36 | 28 | 0 | 0 |
| [99](p099.md) | 104 | 35 | 30 | 0 | 4 |
| [117](p117.md) | 105 | 24 | 20 | 1 | 2 |
| [100](p100.md) | 106 | 32 | 27 | 0 | 1 |
| [101](p101.md) | 107 | 25 | 20 | 0 | 2 |
| [102](p102.md) | 108 | 27 | 24 | 0 | 0 |
| [29](p029.md) |  | 18 | 8 | 0 | 12 |
| [30](p030.md) |  | 24 | 16 | 0 | 5 |
<!-- /collated pages -->

## The pages

"Page" is the position among the page images of the photographs (the left and right side of a photograph
count separately), and it is the name of the file; "no." is the number the writer put on the page
(`annotations/ms1927/mapping.json`, made by eye before any reading; the layout readers read the same
number on every one of the 72 pages of the second run).  The pages are listed in the writer's order.
Pages 108 to 117 are ten loose leaves that lie beside another leaf in their photograph; the page finder
missed them at first, they were found in a second pass and stand in the list where the writer's number
puts them.  Not read: pages 48 and 49 and pages 103 to 107, which are second photographs of pages that
are here (the writer's 44, 45 and 1, 5, 77, 78, 79).
Confidence: share of the words in the classes H / M / L+U, in per cent.

| page | photograph | no. | rows | words | confidence | remark (from the layout step) |
|---|---|---|---|---|---|---|
| [17](p017.md) | IMG_1098.jpeg, right | 17 | 22 | 222 | 56 / 39 / 5 |  |
| [18](p018.md) | IMG_1099.jpeg, left | 18 | 22 | 216 | 65 / 35 / 0 |  |
| [19](p019.md) | IMG_1099.jpeg, right | 19 | 22 | 200 | 62 / 38 / 0 |  |
| [22](p022.md) | IMG_1101.jpeg, left | 22 | 21 | 194 | 56 / 39 / 5 |  |
| [23](p023.md) | IMG_1101.jpeg, right | 23 | 20 | 247 | 63 / 36 / 1 |  |
| [24](p024.md) | IMG_1102.jpeg, left | 24 | 26 | 217 | 50 / 45 / 5 | text goes on at row 3 of page 25 |
| [25](p025.md) | IMG_1102.jpeg, right | 25 | 19 | 202 | 55 / 41 / 4 | takes rows 11-20 of page 32 at its mark |
| [26](p026.md) | IMG_1103.jpeg, left | 26 | 21 | 198 | 53 / 45 / 3 |  |
| [27](p027.md) | IMG_1103.jpeg, right | 27 | 24 | 228 | 53 / 46 / 2 |  |
| [28](p028.md) | IMG_1104.jpeg, left | 28 | 24 | 220 | 52 / 42 / 6 | words of another sheet show beside the page |
| [29](p029.md) | IMG_1104.jpeg, right | 33 | 24 | 195 | 43 / 46 / 11 | cancelled page (crossed number, read as 33) |
| [30](p030.md) | IMG_1105.jpeg, left | - | 24 | 199 | 48 / 46 / 6 | cancelled page, crossed out as a whole |
| [31](p031.md) | IMG_1105.jpeg, right | 29 | 23 | 225 | 51 / 45 / 4 | headed "zu S. 21": an insertion for page 21, left in place here |
| [32](p032.md) | IMG_1106.jpeg, left | 30 | 25 | 225 | 52 / 43 / 5 | rows 11-20 are read on page 25 ("zu S. 25"), rows 22-26 on page 28 ("zu S. 28") |
| [33](p033.md) | IMG_1106.jpeg, right | 31 | 24 | 215 | 59 / 37 / 4 | rows 1-3 continue the insertion for page 28 |
| [34](p034.md) | IMG_1107.jpeg, left | 32 | 22 | 216 | 55 / 44 / 1 |  |
| [35](p035.md) | IMG_1107.jpeg, right | 33 | 24 | 279 | 64 / 35 / 0 |  |
| [36](p036.md) | IMG_1108.jpeg, left | 34 | 25 | 216 | 52 / 46 / 1 |  |
| [37](p037.md) | IMG_1108.jpeg, right | 35 | 26 | 234 | 52 / 43 / 5 |  |
| [38](p038.md) | IMG_1109.jpeg, left | 36 | 20 | 249 | 55 / 43 / 2 |  |
| [39](p039.md) | IMG_1109.jpeg, right | 37 | 21 | 240 | 62 / 36 / 2 |  |
| [40](p040.md) | IMG_1110.jpeg, left | 38 | 19 | 224 | 67 / 33 / 0 |  |
| [41](p041.md) | IMG_1110.jpeg, right | 39 | 27 | 297 | 55 / 39 / 6 |  |
| [42](p042.md) | IMG_1111.jpeg, left | 40 | 21 | 218 | 59 / 40 / 0 |  |
| [43](p043.md) | IMG_1111.jpeg, right | 41 | 21 | 238 | 66 / 34 / 0 |  |
| [44](p044.md) | IMG_1112.jpeg, left | 42 | 20 | 195 | 63 / 37 / 0 |  |
| [45](p045.md) | IMG_1112.jpeg, right | 43 | 21 | 194 | 64 / 35 / 1 |  |
| [46](p046.md) | IMG_1113.jpeg, left | 44 | 19 | 176 | 51 / 42 / 7 |  |
| [47](p047.md) | IMG_1113.jpeg, right | 45 | 20 | 178 | 51 / 45 / 4 | takes rows 17-21 of page 51 and rows 2-7 of page 52; cancelled passage (rows 13-22) |
| [50](p050.md) | IMG_1115.jpeg, left | 46 | 17 | 137 | 56 / 42 / 1 | takes rows 28-32 of page 55 and rows 0, 1, 3, 4 of page 108 |
| [51](p051.md) | IMG_1115.jpeg, right | 47 | 18 | 181 | 58 / 39 / 3 | rows 17-21 belong to page 47 ("zu S. 45"); text goes on at row 8 of page 52 |
| [52](p052.md) | IMG_1116.jpeg, left | 48 | 19 | 176 | 53 / 43 / 5 | rows 2-7 belong to page 47 ("zu S. 45") |
| [53](p053.md) | IMG_1116.jpeg, right | 49 | 25 | 245 | 65 / 31 / 4 |  |
| [54](p054.md) | IMG_1117.jpeg, left | 50 | 25 | 208 | 58 / 41 / 1 |  |
| [55](p055.md) | IMG_1117.jpeg, right | 51 | 28 | 179 | 54 / 42 / 3 | rows 28-32 belong to page 50 ("zu S. 46"); text goes on at row 6 of page 108 |
| [108](p108.md) | IMG_1118.jpeg, left | 52 | 22 | 240 | 67 / 32 / 1 | loose leaf; rows 0, 1, 3, 4 belong to page 50 ("zu S. 46") |
| [56](p056.md) | IMG_1118.jpeg, single leaf | 53 | 20 | 237 | 65 / 35 / 0 |  |
| [57](p057.md) | IMG_1119.jpeg, left | 54 | 19 | 152 | 55 / 43 / 2 | takes rows 11, 13-24, 27 of page 58 |
| [58](p058.md) | IMG_1119.jpeg, right | 55 | 25 | 226 | 65 / 35 / 0 | rows 11, 13-24, 27 belong to page 57 ("zu S. 54") |
| [59](p059.md) | IMG_1120.jpeg, single leaf | 56 | 28 | 293 | 59 / 40 / 1 |  |
| [109](p109.md) | IMG_1120.jpeg, right | 57 | 22 | 204 | 65 / 34 / 1 | loose leaf |
| [60](p060.md) | IMG_1121.jpeg, left | 58 | 18 | 122 | 53 / 46 / 1 |  |
| [61](p061.md) | IMG_1121.jpeg, right | 59 | 24 | 256 | 59 / 39 / 2 | takes rows 15, 18 of page 110 |
| [110](p110.md) | IMG_1122.jpeg, left | 60 | 26 | 239 | 44 / 50 / 6 | loose leaf; rows 15, 18 belong to page 61 ("zu S. 59"); cancelled passage (rows 19-26) |
| [62](p062.md) | IMG_1122.jpeg, single leaf | 61 | 19 | 213 | 58 / 37 / 5 |  |
| [63](p063.md) | IMG_1123.jpeg, left | 62 | 23 | 142 | 51 / 44 / 5 |  |
| [64](p064.md) | IMG_1123.jpeg, right | 63 | 20 | 200 | 60 / 40 / 1 |  |
| [65](p065.md) | IMG_1124.jpeg, left | 64 | 20 | 181 | 51 / 45 / 4 | text goes on at row 13 of page 66 |
| [66](p066.md) | IMG_1124.jpeg, right | 65 | 25 | 236 | 50 / 47 / 3 | cancelled passage (rows 1-12) |
| [67](p067.md) | IMG_1125.jpeg, left | 66 | 19 | 220 | 61 / 38 / 1 |  |
| [68](p068.md) | IMG_1125.jpeg, right | 67 | 22 | 216 | 66 / 34 / 0 |  |
| [69](p069.md) | IMG_1126.jpeg, left | 68 | 20 | 216 | 62 / 38 / 0 |  |
| [70](p070.md) | IMG_1126.jpeg, right | 69 | 17 | 160 | 66 / 32 / 1 |  |
| [71](p071.md) | IMG_1127.jpeg, left | 70 | 21 | 196 | 68 / 32 / 0 |  |
| [72](p072.md) | IMG_1127.jpeg, right | 71 | 26 | 242 | 56 / 43 / 1 |  |
| [73](p073.md) | IMG_1128.jpeg, single leaf | 72 | 19 | 223 | 60 / 39 / 1 | text goes on at row 2 of page 111 |
| [111](p111.md) | IMG_1128.jpeg, right | 73 | 16 | 153 | 64 / 36 / 0 | loose leaf; part of the page has a transcription (block 73, first passage): used as a test |
| [74](p074.md) | IMG_1129.jpeg, left | 74 | 16 | 134 | 56 / 44 / 0 |  |
| [75](p075.md) | IMG_1129.jpeg, right | 75 | 23 | 177 | 58 / 41 / 1 |  |
| [112](p112.md) | IMG_1130.jpeg, left | 76 | 18 | 126 | 59 / 39 / 2 | loose leaf |
| [76](p076.md) | IMG_1130.jpeg, single leaf | 77 | 23 | 129 | 50 / 50 / 0 | part of the page has a transcription (block 73, second passage): used as a test |
| [77](p077.md) | IMG_1131.jpeg, left | 78 | 17 | 90 | 59 / 39 / 2 | part of the page has a transcription (block 78): used as a test |
| [78](p078.md) | IMG_1131.jpeg, right | 79 | 13 | 49 | 39 / 61 / 0 |  |
| [79](p079.md) | IMG_1132.jpeg, single leaf | 80 | 13 | 51 | 37 / 63 / 0 | text goes on at row 1 of page 113 |
| [113](p113.md) | IMG_1132.jpeg, right | 81 | 15 | 96 | 48 / 49 / 3 | loose leaf; part of the page has a transcription (block 81): used as a test |
| [80](p080.md) | IMG_1133.jpeg, left | 82 | 13 | 39 | 38 / 62 / 0 |  |
| [81](p081.md) | IMG_1133.jpeg, right | 83 | 24 | 185 | 59 / 41 / 1 |  |
| [114](p114.md) | IMG_1134.jpeg, left | 84 | 19 | 148 | 65 / 34 / 1 | loose leaf; part of the page has a transcription (block 84): used as a test |
| [82](p082.md) | IMG_1134.jpeg, single leaf | 85 | 16 | 111 | 51 / 48 / 1 |  |
| [83](p083.md) | IMG_1135.jpeg, left | 86 | 17 | 120 | 57 / 42 / 1 |  |
| [84](p084.md) | IMG_1135.jpeg, right | 87 | 14 | 80 | 58 / 40 / 2 |  |
| [85](p085.md) | IMG_1136.jpeg, left | 88 | 19 | 141 | 65 / 30 / 4 |  |
| [86](p086.md) | IMG_1136.jpeg, right | 89 | 25 | 207 | 53 / 44 / 3 |  |
| [87](p087.md) | IMG_1137.jpeg, left | 90 | 19 | 163 | 54 / 40 / 6 | part of the page has a transcription (block 90): used as a test |
| [88](p088.md) | IMG_1137.jpeg, right | 91 | 17 | 182 | 59 / 39 / 2 | part of the page has a transcription (block 91): used as a test |
| [115](p115.md) | IMG_1138.jpeg, left | 92 | 20 | 167 | 60 / 40 / 0 | loose leaf |
| [89](p089.md) | IMG_1138.jpeg, single leaf | 93 | 21 | 194 | 51 / 47 / 2 |  |
| [90](p090.md) | IMG_1139.jpeg, left | 94 | 19 | 151 | 60 / 38 / 2 | cancelled passage (rows 7-21); text goes on at row 11 of page 91 |
| [91](p091.md) | IMG_1139.jpeg, right | 95 | 22 | 216 | 55 / 44 / 1 | cancelled passage (rows 1-9) |
| [92](p092.md) | IMG_1140.jpeg, left | 96 | 21 | 176 | 45 / 51 / 5 |  |
| [93](p093.md) | IMG_1140.jpeg, right | 97 | 23 | 148 | 54 / 44 / 2 |  |
| [94](p094.md) | IMG_1141.jpeg, left | 98 | 16 | 102 | 48 / 52 / 0 |  |
| [95](p095.md) | IMG_1141.jpeg, right | 99 | 11 | 55 | 55 / 45 / 0 |  |
| [96](p096.md) | IMG_1142.jpeg, single leaf | 100 | 16 | 74 | 46 / 47 / 7 | text goes on at row 2 of page 116 |
| [116](p116.md) | IMG_1142.jpeg, right | 101 | 16 | 75 | 55 / 44 / 1 | loose leaf; part of the page has a transcription (block 101): used as a test |
| [97](p097.md) | IMG_1143.jpeg, left | 102 | 13 | 47 | 47 / 51 / 2 |  |
| [98](p098.md) | IMG_1143.jpeg, right | 103 | 15 | 46 | 35 / 61 / 4 |  |
| [99](p099.md) | IMG_1144.jpeg, single leaf | 104 | 19 | 183 | 59 / 39 / 2 | part of the page has a transcription (block 104): used as a test |
| [117](p117.md) | IMG_1144.jpeg, right | 105 | 20 | 163 | 55 / 45 / 1 | loose leaf; part of the page has a transcription (block 105): used as a test |
| [100](p100.md) | IMG_1145.jpeg, left | 106 | 14 | 84 | 43 / 50 / 7 |  |
| [101](p101.md) | IMG_1145.jpeg, right | 107 | 18 | 91 | 62 / 36 / 2 |  |
| [102](p102.md) | IMG_1146.jpeg, single leaf | 108 | 12 | 56 | 54 / 46 / 0 |  |

Pages 20 and 21 lie between 19 and 22; they have a transcription and were read earlier as test pages.
Pages 29 and 30 are cancelled leaves.  Where the remark says that rows belong to another page, the layout
reader found the writer's own reference ("zu S. 45"); the second part of the page files shows such a block
on the page where the writer wants it read when both pages were in one run.  Links between the two runs
(page 31, an insertion for page 21) are not carried out.

Each page file has three parts: the reading row by row with the recogniser's raw letters and the
alternatives; **the page as written**, where the layout step has put insertions and pieces of lines at
their place and marked struck text ~~so~~; and the running German text.

## What the text is about

Going by the readings (a reader's summary of machine readings, not a finding about the manuscript):

* no. 17 to 36: the construction of the real numbers and of the upper bound (normal sets, binary
  fractions), remarks on continuum, intuition and evidence, then the number concept: finite number,
  renumbering and independence of the order of counting, equinumerosity, the definitions of Dedekind
  (chain), Cantor and Frege;
* no. 37 to 53: the set of all subsets and the paradoxes ("ein unbeschränktes Operieren mit Gesamtheiten
  und Mengen" is not admissible), from predicates to sets, predicates as formulas with one free variable,
  recursion in the formalism, axioms for the formation of sets, a logical axiom of choice, the theory of
  the real numbers;
* no. 54 to 66: numerals, intuitive ("anschauliche") induction and the commutative law of addition, the
  finite and the transfinite way of inferring, what existential and general judgements mean from the
  finite standpoint (with a comparison to findings in physics);
* no. 67 to 72: proofs of consistency: by exhibiting a system of things that satisfies the axioms, and
  consistency "in einem rein negativen Sinne", proofs as figures and rules of inference as rules of a game;
* no. 73 to 89: the logical calculus: propositional logic and its decision problem, replaceability,
  rules for the signs for "all" and "there is", individuals and identity, the logical axiom of choice that
  makes "all" and "there is" dispensable, recursion and the number axioms;
* no. 90 to 108: a proof of consistency by resolving a proof into threads and removing the variables
  ("Wegschaffung"), the induction schema, axioms for the choice function, well-ordering and the numbers of
  the second number class.

## How it was made

`pipeline.py read` (recogniser A1c, which has seen no page of this notebook), then `passes layout`,
`passes text`, `passes look`, `passes apply`, with the settings and reader briefs of `config/`.  Two runs
on the same day with the same frozen chain: twenty pages (fourteen reader sessions of Claude Opus, 2.2
million tokens, 111,000 a page) and seventy-two pages (49 sessions, 7.3 million tokens, 101,000 a page).
Every reader worked in a prepared folder and its tool log was checked.  The local recogniser ran on the
CPU.  The files are written by `scripts/ms1927/publish_pages.py` from the run folders; `pages.json` holds
the runs' own figures per page (`scripts/ms1927/indicators.py`) and the writer's page number.
