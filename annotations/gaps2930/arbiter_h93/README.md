# The argument as arbiter between two typed formulas, tried where the answer is known (H93)

**On 30 places of the 1929/30 lecture where it is known which of two typed formulas the ink has, a reader who
had the typed pages and no photograph chose at 28 and chose the ink's formula at 27.  The rule fixed beforehand
is met.  Nothing in the edition or in the transcription is changed.**

[H92](../../ms1927/arbiter_h92/README.md) had put 127 places of the 1927 notebook, where two readers typed
different formulas, before such a reader; it sided with the first reader 63 times and with the second once,
and no key reaches those places, so the round could not say whether that is knowledge or habit.  This round
asks the same of the same kind of reader on places with an answer.  Program `scripts/arbiter2930.py`,
notebook entries "H93".

**The places** (60 on 29 pages, none on a test page) come from the third, blind reading of formulas on
transcribed rows and its re-check by a reader of another model
(`notes/transcription_doubts.md`, "Formulas of transcribed rows read by two blind readers of two models").

| group | what the two candidates are | which one the ink has |
|---|---|---|
| `readers` 15 | the transcription's formula; the formula two blind readers of two models typed | the readers' (photograph looked at, 26 Dec) |
| `made` 15 | a formula the transcription and both readers typed alike; the same with one real change (a letter for a letter, a sign of connection for another, drawn from the changes that occur in this material) | the agreed one |
| `garbled` 12 | the transcription's formula, unbalanced or garbled as typed; the readers' | decided by the form |
| `typing` 12 | two ways of typing the same ink | no choice to make |
| `open` 6 | the transcription's; the readers'; not decided from the photograph | not known |

The reader (`claude-opus-5-6`, one sitting, text only) got the 29 pages as the edition has them in German:
the transcription's rows, the rows it leaves out as the second pass typed them, a few rows of the
neighbouring pages, the asked formula taken out wherever its row is shown, and under each page the two
candidates as `A` and `B`, the transcription's as often `A` as `B` in every group, every formula typed out by
one program.  It was not told that a transcription is involved.

**Result.**

| group | places | took the transcription's | took the other | `either` | `neither` |
|---|---|---|---|---|---|
| `readers` (the transcription's is wrong) | 15 | 1 | **12** | 2 | 0 |
| `made` (the transcription's is right) | 15 | **15** | 0 | 0 | 0 |
| `garbled` | 12 | 0 | 10 | 2 | 0 |
| `typing` | 12 | 0 | 1 | 11 | 0 |
| `open` | 6 | 0 | 4 | 2 | 0 |

Over `readers` and `made`: decided 28 of 30, right 27 (96 per cent); on the 26 places where the brackets do
not give the answer away, decided 25, right 24.  Certainty where right: median 95, lowest 82.  The one wrong
choice has the lowest certainty of all choices (72): the two candidates differ only in the name of a bound
variable, which no argument decides; from certainty 75 up all 27 choices are right.  A rule that needs no
understanding (take the candidate that stands elsewhere on the page) decides 3 of the 30 and is right at 1.

**What it shows.**  The reader does not follow the typist of the surrounding text: where the transcription's
formula is the wrong one it left it 12 times of 13.  It says `either` where there is nothing to choose
(11 of 12).  So the stage can choose between two typings, and H92's 63 to 1 is more likely the collator
having typed what the argument requires than the reader leaning on the collator's text.

**What it does not show.**  That a formula the argument requires is the one on the paper: a collator who had
the text may have made a formula fit.  That still takes the ink.  The text here is an expert's transcription,
cleaner than the machine text of the 1927 notebook; a made change is one swap; the truth of `readers` is two
blind readers and the host's look at the photograph; one reader, one model, 30 places.  No place had two
wrong candidates, so `neither` stays untested.

**For the list of doubts about the transcription.**  At the 6 places not decided from the photograph the
argument requires the readers' formula at 4 (pages 23, 39, 60, 88) and does not decide at 2 (pages 51, 119);
at the 15 where the photograph has the readers' formula it requires that formula at 12.  Entered in
`notes/transcription_doubts.md` as a third witness; the transcription is not changed.

| file | what |
|---|---|
| `places.tsv` | the 60 places: group, both candidates, which is the transcription's, the answer, certainty, the reader's reason |
| `pages.md`, `TASK.md` | all the reader had |
| `answers.tsv` | the answers as handed in |
| `outcome.json` | the rule and its counts |
| `PROVENANCE.json` | model, cost, chain, hashes |

Cost: 70,983 tokens (5 tool calls), against about 65,000 stated.
