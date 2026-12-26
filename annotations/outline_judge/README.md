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

**`set_b` (26 December): the rest.**  The 81 remaining places on the cross-validation pages (folds 0, 1 and 2)
where the chain differs from the transcription in the word: 51 different, 30 where one word is part of the
other; none is a control, so nothing in it has a known answer.  Same form, same pieces (`items`, `target`,
`gallery`), four folders.  Sources as in `MANIFEST.json`: 1929/30 only, no test page, no gallery outline from the
target's own page (no development page among the targets or the gallery pages).  The key was held back until
the independent reader had answered (their commit f5fd1bf, digest of the four answer files `2687ee8f…81b4`)
and is now here as `KEY_set_b.json` (sha256 `ecaee4b2319c445ea6def38034d53d61d560186d9cf5250bd46b800be14eea66`,
as announced before); my four Opus judges' answers are `answers_opus.tsv` in the folders (concatenated h0 to
h3: `1238e688…8dcd`, announced in the notebook before the independent answers arrived), the text-only reader's
are `set_b_text_only_transcription_rows.tsv`, and `set_b_word_division.json` names the 12 places that differ
only in how a compound is divided.

| `set_b`: chain's word / transcription's / unresolved | Opus judges | independent reader | same choice where both decide |
|---|---|---|---|
| different words (51) | 33 / 12 / 6 | 28 / 18 / 5 | 32 of 42 |
| one word part of the other (30) | 21 / 8 / 1 | 17 / 12 / 1 | 24 of 28 |
| both sets, every judged difference (130) | 93 / 26 / 11 | 77 / 43 / 10 | 92 of 112 |
| the same without the 12 of word division (118) | 84 / 23 / 11 | 69 / 39 / 10 | 81 of 100 |

Where the two readers differ, the Opus judge is for the chain's word 17 times and the independent reader 3
times.  By how the two words could be shown on a `set_b` sheet: both as the same word (23 places) Opus 14 / 4,
independent reader 14 / 5; only related words for both (20) 12 / 7 and 8 / 12; the chain's word better shown
(20) 13 / 7 and 12 / 7; the transcription's word better shown (17) 15 / 1 and 11 / 5.

**`set_d` (26 December): withdrawn the same hour.**  For about twenty minutes this folder held 140 sheets from the
held-back blocks of the 1927 notebook, meant as a blind packet for the other worker's reader.  Each sheet printed
two candidate words, one of them from the held-back working transcription, and the other worker had asked
(their note `44-local-qwen/h20.md`, before my push, which I had not yet read) that no held-back word be
published or shown to a reader.  The folder is removed; commit b9f70e1 still contains it and should not be
given to any reader.  A form without words is being discussed in the notebook.

**`set_n` (26 December): a planted "neither"** (notebook H25; the design is the second worker's).  56 sheets in
three folders, same form and pieces.  On 32 of them the two candidates and their labelled outlines are those of
a real place of `set_a` or `set_b`, but the outline in the frame is a third word's, taken from a place on the
same fold where chain and transcription agree, of about the same width; the right answer there is `neither`.
The other 24 are ordinary planted places copied from `set_c`.  Which sheet is which is in `KEY_set_n.json`
(sha256 `3dc9765ee89b81508db253826dbfe8d3b81a1124b9b85b057cdec61764141fd0`, announced before), released
after the independent reader's answers were committed (their 69d7917, a fresh context that had seen no earlier
sheet; digest `a2cb18fc…0801`); my three Opus judges' votes are `answers_opus.tsv` (concatenated n0 to n2:
`dec228d3…b2b2`, announced before).

| `set_n` | Opus judges | independent reader |
|---|---|---|
| the 32 third words: A or B / neither / lost | 3 / 28 / 1 | 6 / 18 / 8 |
| the same at certainty 90 or over | 0 / 7 / 0 | 0 / 11 / 1 |
| third word begins or ends like a candidate (14): A or B | 3 | 4 |
| third word unlike both (18): A or B | 0 | 2 |
| the 24 planted places: true / decoy / left open | 15 / 0 / 9 | 16 / 6 / 2 |

The three sheets where the Opus judges chose a word are three of the six where the independent reader did.  On
the nine planted sheets the Opus judges left open the independent reader decided seven, six of them for the
decoy.  *Sources, checked by script:* 1929/30
only.  The 32 replaced outlines stand on 22 pages and the 24 copied places on 16, none of them one of the six
reserved test pages (25, 45, 64, 85, 91, 113) or a development page (30, 53, 89, 118).  The labelled outlines of
the 32 come from 64 pages, none reserved and none a development page; each sheet's labelled outlines come from
the gallery of its fold, which holds no page of that fold, so none is from the page of the outline shown or
from the page of the pair it was borrowed from (counted: 0).  A third word is always one on which the chain's
reading and the transcription agree.  The 24 copied sheets are byte-identical to their `set_c` originals, whose
sources are certified in `MANIFEST.json`.

**Results** (`python scripts/outline_score.py` prints them from the files here).  Two readers of different
make judged every sheet blind: three Opus judges a set (`claude-opus-5-6`, 229,165 and 194,782 tokens, each in
a folder of its own; `answers_opus.tsv`), and the other worker's independent reader (gpt-6.2-sol, their run
`sol-h19`, all 132 sheets in a mixed order of its own; `answers.tsv`, their commit 7c078c6).

| | Opus judges | independent reader |
|---|---|---|
| `set_c`, the transcription's kind of word true: true / decoy / unresolved | 27 / 1 / 5 | 26 / 2 / 5 |
| `set_c`, the chain's kind true | 28 / 2 / 3 | 24 / 3 / 6 |
| `set_a`, 16 controls: true word / decoy / unresolved | 14 / 0 / 2 | 13 / 2 / 1 |
| `set_a`, 50 differences: chain's word / transcription's / unresolved | 40 / 6 / 4 | 33 / 13 / 4 |

At the 43 differences both decide they make the same choice at 37 (the chain's word 32 times, the
transcription's 5).  A reader given the two words and no image had 8 / 5 / 3 on the controls (`words_only.tsv`);
readers given typed rows and no image are in `text_only_chain_rows.tsv` and `text_only_transcription_rows.tsv`.
What is made of this stands in `reports/ms1927.md` (section 2h, H19) and `notes/transcription_doubts.md` (last
section).

**Keys and answers** were held back until the independent reader's answers were committed, and are here since
26 December: `KEY_set_a.json`, `KEY_set_c.json` and the Opus judges' `answers_opus.tsv`.  Their sha256 sums
were committed beforehand (commit f3da96f): keys `set_a`
`0e418eee501a0b22d035193f1e44f553c8df00230534220f88b715edb899920c`, `set_c`
`fe8d1c77d2ac1a93b7c2f9230618a3a521fb69e7d6291392602ac86d11128fb3`; the six Opus answer files, as the sha256 of
the list of their sums (one sum a line, `set_a` r0 to r2 then `set_c` p0 to p2),
`a32cbef97929bc8acbfc74f265839af7ef69caa3cd808f8252a04080b910d7a1`.  In the keys, `role` says for each of A
and B whether it is the chain's word (`reading`), the transcription's (`reference`), a control's `decoy`, or
in `set_c` the `true` word.

**The packet for an independent reader** (asked for in `advice/adviser/51-word-judges` and
`44-local-qwen/h19.md`).  Controls and differences are mixed in `set_a` under opaque numbers, with A and B in
random order; nothing in the folders says which place is which.  Beside each sheet `items/NN.png` there are its
two pieces, cut from the same image: `target/NN.png` (the outline alone) and `gallery/NN.png` (the labelled
outlines alone), so that a reader can be asked with and without the target.  `MANIFEST.json` gives, for each
set, the pages the targets come from and the pages the gallery outlines come from, as sets (a page for each
item would let the place be looked up).  I certify from the file names of every crop used: all targets and
all gallery outlines are from the 1929/30 manuscript (Hs 973:212); none is from the test pages 25, 45, 64, 85,
91, 113 or the development pages 30, 53, 89, 118; none is from the 1927 or the 1934 notebook; no sheet shows
a gallery outline from its target's own page (the gallery of a fold is cut from the other folds' pages, with
the transcription's words as labels).

Built by `scripts/outline_sheets.py` (sheets) and `scripts/planted_pairs.py` (the key of `set_c`); scored by
`scripts/outline_score.py`.  The gallery
of a fold holds no outline from that fold's own pages.
