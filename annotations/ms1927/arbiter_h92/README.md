# Two typed formulas at one place of the 1927 notebook, and the argument as arbiter (H92)

**Not applied: by the rule fixed beforehand the reader does not count, and `edition/ms1927` is unchanged.  The
gate that failed was broken by the host's own controls (below), so its failure says nothing about the reader;
had the reader counted, one formula would have changed.**

Where the collator and the second formula reader typed different formulas at one place, each formula has one
reader of the ink behind it, and the edition prints the collator's (marked as doubtful from four signs on).
This round put the 127 such places of the notebook (87 of four or more signs, 40 shorter; 37 pages) before
one reader (`claude-opus-5-6`, two sittings one after the other) who had the typed pages and **no photograph**,
with the two formulas as `A` and `B` in an order drawn at random and both typed out by a program in one
uniform typing.  Answers: `A`, `B`, `either` (the argument does not decide, or the two differ only in the way
of writing) or `neither`.  Program `scripts/ms1927/arbiter.py`, notebook entries "H92".

| file | what |
|---|---|
| `places.tsv` | the 167 places: the 127 asked and 40 hidden controls, with both candidates and, for controls, the true one |
| `opus_1/pages.md`, `opus_2/pages.md`, `TASK.md` | all the reader had (22 and 15 pages) |
| `opus_1/answers.tsv`, `opus_2/answers.tsv` | the answers as handed in, with the reader's reason |
| `outcome.json` | for each place the two readings, the answer and what follows; the controls |
| `check.json` | the formula score over the blocks with a held-back transcription, before and after, in sums (nothing changed) |
| `PROVENANCE.json` | model, cost, chain, hashes |

**What the reader chose at the 127 places.**

| the two readings differ in | places | first reading (the collator's) | second reading | `either` |
|---|---|---|---|---|
| only the script of letters (German or Latin, underlined) | 30 | 26 | 0 | 4 |
| a run of signs that one has more at an end | 34 | 16 | 1 | 17 |
| one sign replaced | 9 | 5 | 0 | 4 |
| only brackets, commas, dots | 17 | 0 | 0 | 17 |
| otherwise | 37 | 16 | 0 | 21 |
| **all** | **127** | **63** | **1** | **63** |

No `neither`.  Of the 87 long formulas (printed as doubtful): first 34, second 1, `either` 52; of the 40
short ones (printed plain): first 29, `either` 11.  Certainty where the first reading is chosen: median 82
(9 of 63 below 80); where `either`: median 50.

**Read with care.**  Where the argument decides at all, it sides with the collator: 63 to 1.  The collator
typed its formulas with the page's text before it, the second reader typed blind from the rows; a reader of
the argument will find that the formula of the one who used the argument fits the argument.  That is
agreement with the collator's understanding, not a second witness of the ink.  Whether the collator's formula
is the ink's at these places is not known: the third look at single letters went with the collator (nine
questions to one), but on eight pages of 1929/30 with a key the first reader was right at 1 of 14 formulas on
which the two readers differed, and the third, blind reading there sided with each of the two equally often.
(An earlier version of this file said the reader's choices were "in line with" the letters stage and left the
other two counts out; corrected 28 Dec 2026, notebook "H93 registered".)  No doubt mark is lifted by it.

**Added 28 Dec 2026, from the other worker's audit** (`advice/adviser/111-arbiter/README.md`): at the 30 places
where the two typings differ in the style of letters alone, the German letter is always the collator's and the
Latin one the second reader's; the reader of the argument chose the German one 26 times and the Latin one
never.  A reader could therefore tell whose formula it was from the style, whatever the order shown.  Without
those places the count is 37 for the collator and 1 for the second reader.  The same audit: a rule that takes
the candidate nearest to another formula on the page agrees with the reader at 26 of the 64 decided places
and disagrees at 21, and on the eight controls whose wrong candidate was a formula of the same page that rule
took the wrong one seven times and the reader never.  Where the answer is known (H93, 1929/30) the same kind
of reader chose the ink's formula at 27 of 28 places.

**Hidden controls (40).**  Formulas the collator and the second reader typed alike, shown beside a wrong one
cut from real differences between the two readers.

| kind | controls | chose one | the true one | `either` | `neither` |
|---|---|---|---|---|---|
| one or two real changes put into the true formula | 12 | 9 | 9 | 3 | 0 |
| a run at one end more or less | 8 | 8 | 8 | 0 | 0 |
| another formula of the page | 8 | 8 | 8 | 0 | 0 |
| real pairs a third look at the ink settled (counted apart) | 6 | 6 | 6 | 0 | 0 |
| both candidates wrong | 6 | 4 | - | 1 | 1 |

**The rule, fixed beforehand, and why it failed.**  The reader counts if it chose at 15 or more of the 28
made controls (it chose at 25), chose the true formula at 90 per cent or more of those (25 of 25) and took one
of two wrong formulas at no more than 2 of the 6 controls where both are wrong (it took one at 4).  The third
condition is not met, so the round is a list.  Looking at the controls afterwards: **5 of those 6 controls
hold a candidate that is no formula** (a `\mathfrak` without its letter, which the builder had put in as a
"real change" because it counted the command and its letter as two signs).  At all 4 the reader took the
candidate that is the true formula with that stray command in it; the one sound control of the kind it
answered `neither`.  Four of the 28 made controls have the same fault (3 answered `either`, 1 right); on the
24 sound ones the reader chose the true formula 24 times.  So the condition measured the builder.  The rule
is not rewritten after the fact: nothing is applied.  The builder is corrected (a German letter is one sign;
a command without its letter is refused; the builder now prints how many such candidates a packet has), so
the packet of this folder cannot be rebuilt from the present code; it was built at commit `69ba610c`.

**What the round cannot show.**  That a chosen formula is what the ink has: the held-back transcription
reaches none of the 37 long places on its pages (counted before the round), and the controls' true formula is
two readers' agreement.  Whether the reader says `neither` when both readings are wrong: one sound control.
One reader, one model.

Cost: 135,529 tokens (75,100 and 60,429; 10 tool calls), against about 130,000 stated.

**Added 28 Dec 2026, from the keyed check H95** (`annotations/ms1927/keyed_h95`, sums only).  Nine places of
this round lie in blocks that have the notebook's draft transcription.  The reader of the argument required
the first reading at all nine; the draft has it sign for sign at eight and is nearer to it at the ninth.  All
nine differ in the style of letters or in where the formula ends; none differs in a sign, so the list is
still not applied.  The later blind typing (H94), which seemed to speak against this list, was of the second
reader's make, and at keyed places that make never has the draft's formula against the first reader's.
