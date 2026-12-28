# What must stand at the 28 unread formula marks of the 1927 notebook, from the argument alone (H91)

**Applied: 3 marks are printed as doubtful formulas and 2 are taken out in `edition/ms1927`; 23 stay.**

[H90](../unread_marks_h90/README.md) put the 28 marks before two readers who had the photograph of the row and
no argument.  This round asked the other half apart from it: one reader (`claude-opus-5-6`) got the 20 pages
as the edition prints them, **no photograph and none of the earlier answers**, with 64 numbered places, and
said for each what the sentence and the argument fix there: a formula, `not determined`, or `nothing`.
Program `scripts/ms1927/marks_argument.py`, notebook entries "H91".

| file | what |
|---|---|
| `places.tsv` | the 64 places: the 28 marks, 28 typed formulas taken out, 8 places set between two plain words |
| `pages.md`, `TASK.md` | all the reader had |
| `opus/answers.tsv` | the answers as handed in, with the reader's reason |
| `outcome.json` | for each mark the three answers and what follows; the controls of both halves |
| `check.json` | the formula score over the blocks with a held-back transcription, before and after, in sums |
| `PROVENANCE.json` | model, cost, chain, hashes |

**Controls.**  Of the 28 formulas taken out the reader named a formula at 24 and it was the one that stood
there, sign for sign, at 20 (83 per cent); it never answered `nothing` where a formula stood.  At the 8 places
between words it answered `nothing` every time.  The three misses on pages outside the held-back blocks
all name a function letter without its argument (`$P$` where `$P(x)$` stood, twice; `$\varphi$` where
`$\varphi(n)$` stood); the fourth lies on a page of a held-back block.

**The rule, fixed beforehand.**  A mark is printed as a doubtful formula only where both readers of the ink
typed the same at the same place and this reader named that formula; taken out only where all three found
nothing; otherwise it stays.

| the two readers of the ink | the reader of the argument | marks | what follows |
|---|---|---|---|
| typed the same | named that formula | 3 | printed as `[$…$?]` |
| typed the same | named another formula | 3 | stays |
| typed the same | `not determined` | 4 | stays |
| typed the same | `nothing` | 1 | stays |
| both `nothing` | `nothing` | 2 | taken out |
| differed | named what one of them typed | 1 | stays; a candidate |
| differed | named another formula | 1 | stays |
| differed | `not determined` | 6 | stays |
| differed | `nothing` | 7 | stays |

So agreement of two readers of one kind was not enough: at 3 of the 11 places where they agreed, the argument
as this reader followed it asks for another formula.  Which side is right there is not known; the marks stay.
The formula score against the held-back transcription is the same before and after (it does not see the two
changed places on its pages), so the support for the three printed formulas is the agreement of two channels
that did not see each other, each with its hidden controls, and nothing else.  No person has checked one.
