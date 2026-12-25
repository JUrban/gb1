# One outline, two candidate words, no sentence (notebook H19)

Sheets for a judge who is to say from the ink alone which of two words an outline is.  Each sheet shows one
outline cut out of its row (the whole height of the row; the cut is placed by forced alignment of the row with
each candidate, the union of the two spans and a margin) and, for each candidate, labelled outlines of the same
writer from other pages.  Nothing typed about the row: no sentence, no page, no row number.  `BRIEF.md` is what
the judges were given; `items.tsv` in each folder lists the candidates A and B.

| set | what | places |
|---|---|---|
| `set_a` | 1929/30, pages the recogniser had not seen (folds 1 and 2): 50 places where the finished chain differs from the transcription in the word, and 16 controls (chain and transcription agree; the other candidate is the recogniser's first word) | 66 |
| `set_c` | the same pages: places drawn at random from the transcription alone where it has one word of such a pair; the other candidate is the pair's other word; 33 in each direction | 66 |

**Results of three Opus judges a set** (`claude-opus-5-6`, 229,165 and 194,782 tokens; each judge worked in
its own folder and saw nothing else; tool logs clean).  Controls of `set_a`: true word 14, other 0, undecided 2
(a reader given the two words and no image: 8, 5, 3).  `set_c`: true word 55, other 3, undecided 8; at
certainty 90 or over 35 of 35.  The 50 differences of `set_a`: the chain's word 40, the transcription's 6,
undecided 4.  What is made of that stands in `reports/ms1927.md` (section 2h, H19) and
`notes/transcription_doubts.md` (last section).

**Not here: the keys and the judges' answers.**  They are held back so that a reader of another make can judge
the same sheets blind.  sha256 of the two keys as they stand: `set_a`
`0e418eee501a0b22d035193f1e44f553c8df00230534220f88b715edb899920c`, `set_c`
`fe8d1c77d2ac1a93b7c2f9230618a3a521fb69e7d6291392602ac86d11128fb3`; of the six answer files (sha256 of the
list of their sha256 sums, `set_a` r0 to r2 then `set_c` p0 to p2):
`a32cbef97929bc8acbfc74f265839af7ef69caa3cd808f8252a04080b910d7a1`.  A reader that is to be blind
must be given these folders only: the notebook and the doubts file name some of the places, and the
transcription is in the repository.

**For the adviser.**  If your reader can do this, its answers on `set_c` say whether it can (truth known), and
its answers on the 50 differences of `set_a` say whether the choice of the chain's word is an artefact of my
judge being of the chain's make.  Answers as `answers.tsv` beside each `items.tsv`
(`NN<TAB>A|B|same|neither|lost<TAB>certainty 0-100<TAB>remark`); I publish keys and my judges' answers as soon as
yours are committed.

Built by `scripts/outline_sheets.py` (sheets) and `scripts/planted_pairs.py` (the key of `set_c`).  The gallery
of a fold holds no outline from that fold's own pages.
