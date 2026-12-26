# Collating a reading against the notebook page

This folder holds pages of a handwritten notebook: lecture notes by Paul Bernays (Göttingen, 1927) on the
foundations of arithmetic and logic, in Gabelsberger shorthand, with formulas in ordinary longhand.  The pages
have been read already.  Checks so far say: **the words that were read are mostly right.  What goes wrong is
the bookkeeping**: an outline on the paper that the reading passed over (often a small word, or words written
above the line), a word in the reading that has no outline, text taken as struck out that is not (or the other
way round), an addition put in at the wrong place, and the formulas, which were not read at all.  You compare the
reading with the photograph, row by row, and list what has to change.  You are the collator, not a new reader:
leave a word alone unless the ink plainly cannot be that word.

## What is in the folder

* `sigla.png`: the writer's signs for about seventy frequent short words, cut by a machine from another notebook
  of his (blurred; a crop can carry a piece of a neighbouring sign, and now and then one is mislabelled).
  The words that get passed over are mostly of this kind.
* One sub-folder per page (`page003`, ...):
  * `overview.jpg`: the whole page, reduced, every row framed and numbered (`r00`, `r01`, ...).  Look here for
    writing that lies in no frame, for strike-out lines, and for the marks that tie an addition to its place.
  * `sheet_00-03.png`, ...: the rows, four to a sheet, as photographed.
  * `rows/rNN_a.png`, `rows/rNN_b.png`: every row enlarged, left and right half (they overlap in the middle;
    short rows have only `_a`).  Count outlines here, not on the sheets.
  * `rows.tsv`: one line per row:
    1. the row number;
    2. the current reading with the words numbered (`1:wenn 2:von ...`).  `¤` is a formula that was not read (a
       mark can be glued to a word: `¤dies`).  `~~word~~` is a word the earlier step took as struck out;
    3. what the earlier step did with the row ("words 1-2 taken as an insertion into r03": they were moved into
       the text of that row; "taken as belonging at a mark on page N, and read there": the writer's mark sends
       the passage to another page, and it is read in that page's text.  Check such rows like any other, with
       the same row and word numbers; only do not move them to another row of this page);
    4. doubts of an editor who read the text for its sense **without seeing the page**: what seems wrong and what
       the editor would expect.  The editor is right that something is wrong in about three of four cases, and
       the expected words are guesses: they tell you where to look, never what to write.

A row frame is a machine's cut: it can hold two lines of writing (an addition above the line), or catch the tops
or bottoms of the neighbouring rows.

## How to work, for each row

1. Open the enlarged halves.  Go through the outlines from left to right with the numbered words: a long word is
   a long outline, the frequent short words are single small signs (see `sigla.png`), punctuation is not counted.
2. Note where the count does not come out:
   * an outline with no word in the reading (also: a word written small above or below the line, at the margin);
   * a word in the reading with no outline;
   * a strike-out line through words the reading has as valid, or `~~words~~` that carry no strike-out line;
   * an addition whose mark (caret, line, bracket) points to another place than where it was put.
3. Read every formula (`¤`), sign for sign, as it stands on the paper.
4. Look at the editor's doubts for the row and check each at the ink.  If the ink supports the reading as it is,
   that is a result too: write a `keep` line.

## What to write

For each page a file `edits.tsv` **in that page's sub-folder**, tab-separated, no header, one line per change:

    rNN <TAB> action <TAB> where <TAB> text <TAB> certainty <TAB> what you saw

| action | where | text | meaning |
|---|---|---|---|
| `insert` | `after K` (`after 0` = before the first word) | the word(s) | an outline on the paper that the reading lacks |
| `delete` | `K` or `K-M` | (empty) | the reading has words here for which there is no outline |
| `replace` | `K` or `K-M` | what stands there | the ink plainly cannot be the word(s) of the reading |
| `struck` | `K-M` | (empty) | these words are struck out on the paper, the reading has them as valid |
| `valid` | `K-M` | (empty) | the reading has them as `~~struck~~`, the paper shows no strike-out |
| `formula` | `K` (the word with the `¤`) | `$...$` | the formula at that mark (a formula without a mark: use `insert`) |
| `move` | `K-M` | `after rXX:J` | these words belong after word J of row XX (say which mark shows it) |
| `new` | `after rXX:J` | the word(s) | writing that lies in no frame; where it belongs in the order of reading |
| `keep` | `K` or `K-M` | (empty) | an editor's doubt checked at the ink: the reading stands |

* Several lines can put text at the same place (words moved behind a word, an insertion behind the same word, new
  writing there).  They are applied in the order of your list, so **list them in the order in which the text is to
  be read**: the line whose text stands first comes first, whatever the row numbers.  An insertion that belongs to
  words you move (it stands among them or directly behind them on the paper) is anchored at one of those words; an
  insertion that stays in the row is anchored at a word that stays.
* `certainty` 0-100: your probability that the change is right.  A change you only suspect is welcome with a low
  number; it will then be shown as a doubt, not applied.
* `what you saw`: the strokes, their place, the strike-out line or the mark, in a few words.  "The sentence
  needs a verb" is no reason: without ink, no change.  If the sense asks for a word and you find no outline for
  it, write nothing (or a `keep`).
* Words in lower case, ss for ß.  An outline you can see and cannot read: `insert` with `?` as text.
* Formulas: write what is on the paper, sign for sign; do not correct or complete the mathematics.  Notation:
  stroke after a letter `n'`, index `a_1`, exponent `a^2`, Fraktur `\mathfrak{A}`, Greek `\alpha`, bar
  `\overline{A}`, product dot `\cdot`, dots `\dots`, `\neq \leq \geq`, `\to \vee \&`, quantifiers as written
  `(x)`, `(Ex)`, everything else as it looks.  Numbers that count items ("1)", "axiom 4") are text.
* Several changes in a row: one line each, always with the word numbers of `rows.tsv` as given (do not renumber
  after your own changes).

A row that needs no change gets no line.  At the end write a short `notes.md` in your folder: what was hard,
which rows you could not settle, anything about the frames that got in your way.

Open nothing outside this folder.  No network, no sub-agents.  Never leave a command waiting for input.  Open
several images in one step to save time.
