# H61: which order does the ink show? (26 Dec 2026)

A collator's list can put two pieces of text at one word without saying which stands first, or insert text at a
word that it also moves without saying whether the text goes along.  `scripts/ms1927/joins.py places` finds such
places by rule; here two readers were asked, at 19 of them, which of the possible orders the photograph shows.
Design, expectation and decision rule: notebook, "H61 registered", written and pushed before the readers ran.

| | |
|---|---|
| places | 19 on 13 pages: 1927 15 (4 *meet*, 11 *edge*), 1929/30 rehearsal 3, 1929/30 rows without transcription 1 |
| readers | claude-opus-5-6 and claude-sonnet-5-6, each alone; they saw the page pictures, the first reading and the orders under shuffled letters |
| known places (10) | Opus 9 right, 0 wrong, 1 undecided; Sonnet 10 right, 0 wrong.  Both qualify by the registered rule |
| agreement | the same order at all 18 places both decided; both at certainty 70 or more at 14 |
| open places (9) | 5 settled as the list has them, 1 ruling (`stay`, rehearsal p. 119), 3 left open (the same order from both, one reader below 70) |
| what the answers name | all 38 answer lines name a mark or a position on the paper (a word search, not a judgement of mine) |

1927 has eleven places where an insertion stands at the edge of moved words.  At ten both readers decided, and
both chose the order of the list: the insertion goes with the words.  At the eleventh one reader chose the same
and the other left it undecided.  The option `stay` would have been wrong at all of them; it is right at the
two places of the two-column rehearsal page 119.

Files: `n79.json`, `n20.json`, `reh.json`, `g1.json` (the places with their orders; order 0 is the list's),
`key.json` (which letter was which order), `known.tsv` (the ten known places and where the knowledge comes
from), `answers_opus.tsv`, `answers_sonnet.tsv`, `score.txt`, `rulings_h61.tsv` (the one ruling, also in
`../collation_rulings.tsv`), `PROVENANCE.json`.  For the five pages that lie inside held-back blocks of 1927
the readers' notes are kept back (letters and certainties are given): whoever measures on those blocks should
not read notes about them, and I measure.  The 1934 manuscript has nine such places; they were run the same way afterwards, privately (below).

## The 1934 manuscript (counts only; places, answers and packets are private)

Nine places on nine pages (6 meet, 3 edge), five with an order known from the collator's own note (four the
list's, one `own`).  Registered in the notebook before the run; the same brief and models, each reader alone.

| | Opus | Sonnet |
|---|---|---|
| known places (5): right / wrong / undecided | 5 / 0 / 0 | 4 / 0 / 1 |
| places decided (of 9) | 9 | 7 |
| qualifies (4 of 5 decided, at most one wrong, none wrong at 80 or more) | yes | yes |

The same order at all 7 places both decided; both at 70 or more at 6.  Open places (4): one ruling (`stay`, an
edge place, both above 90), one settled as the list has it, two left open (at one both chose `own` but one
reader at 60; at one Opus chose `stay` and Sonnet left it undecided).  The ruling is in a private table; the
frozen reading of 1934 is not rebuilt.  Unlike 1927, where no edge insertion stays behind, here one of three
does by both readers and a second by one: which of the two it is depends on the page, not on a general rule.

## Afterwards: a third kind of place, and an answer the brief lacked

* *Inverted*: words a line moves that an earlier step had put out of the order of their numbers
  (`joins.py places` now finds them; the adviser's screen in note `72-moves`).  One in 1927 (p. 101, placed by
  the ruling `numbered` on the adviser's check of the photograph), one in 1934 (not yet put to a reader), none
  in the 1929/30 lists.
* At three places (one of 1927, two of 1934) a reader wrote that neither printed order is what the paper shows.
  The brief had only `?` for that.  `config/joins.md` now has the answer `N`, and the scorer lists such places:
  there the list itself needs a second look, which no ruling can give.

The adviser reviewed the scorer as it stood at registration (`advice/adviser/73-joins`): it then wrote a ruling for
every joint choice, known places included, and did not test whether the readers qualify.  Both are in the code now
(`joins.py score --need 8`), and their independent check of the registered rule, run on these files, gives the same
counts: both readers qualified, 5 places settled as the list has them, 1 ruling, 3 open.
