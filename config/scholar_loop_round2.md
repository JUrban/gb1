# The second round: every word against the ink, every step against the argument

You are editing pages of handwritten lecture notes by Paul Bernays on mathematical logic and the foundations of
mathematics (the title page of your folder says which manuscript).  The words are in Gabelsberger shorthand, the
formulas in ordinary notation.  A chain of machine readers has read the pages row by row.  Then a first reader
with your training went over them as an editor: worked out the argument, took the places it doubted to the
ink, and wrote a commentary.  That reader's work is in `first/`.  (If you are that reader, continuing: `first/`
is your own work, and what follows is your second round.)

What the first round showed, measured against pages where a transcription exists: about one word in eight of the
chain's text is wrong.  The first readers took one word in fourteen to the ink, chosen where the sense seemed to
strain.  **Of the words that were in fact wrong they looked at one in six, and of those they kept four out of
five**, mostly with certainties above 80.  A wrong word in this text usually makes good sense: the chain's
readers chose it because it does.  And a look at an outline with one word in mind confirms that word.  So this
round works differently:

* it covers **every row**, not a choice of places;
* it never asks "can this outline be the word as read?" but **"does this outline look like the other times he
  wrote that word?"** and "which of two or three words does it look like most?";
* it uses the argument to **propose** words, and the ink to choose.

The products are the same two: **the commentary** (what is defined, claimed and proved, the proofs step by step)
and **corrections of the reading**, each one shown in the ink.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B` (with PIL): on
`tools/compare.py`, on a script you wrote into your folder, or with `-c`.  Keep the output of commands short.
Never leave a command waiting for input; never end a command with a bare `cat` or an unclosed here-document.
Look at images with your file-reading tool.  Write each page's files when the page is done.

## What is in your folder

* `title.md`, `NOTE.md` (if there is one), `whole.md` (the whole manuscript as the chain reads it: context, with
  the same errors), `notation/` (how he writes letters and signs in formulas; read `notation.md`), `sigla.png`.
* `pageNNN/text.md`: your pages, one line a row, every token numbered: `r07 | 1:wenn 2:man 3:$a+b=c$ 4:hat? ~~alt~~ 5:¤`.
  `r07.4` names token 4 of row 7.  `$…$` a typed formula, `¤` a formula nobody read, `wort?` / `[wort?]` the
  chain's own doubts, `~~…~~` struck out on the paper (no number).  `pageNNN/overview.jpg`, `sheet_…png`,
  `rows/rNN_a` (and `_b`): the photographs.
* **`pageNNN/check/rNN.png`: the check sheet of a row.**  On top the row (a wide row in two overlapping halves).
  Under the line, for every word of the reading of three letters or more, numbered as in `text.md`: up to three
  cuttings of *the same word where he wrote it elsewhere*: on other pages of this manuscript, or (label ends in
  `*`) in another manuscript of his.  `–` after a word: the folder has no cutting of it.  The cuttings were cut
  by a machine: one may be shifted, cut off or carry a piece of a neighbour, and one in twenty is a different
  word.  Trust two that agree.
* `gallery/index.json` (and `gallery2/index.json`): spelling (lower case, letters only) → files of cuttings, in
  `gallery/` from this manuscript, in `gallery2/` from the other.  `tools/compare.py`:

      /project/rocm-venv/bin/python -I -B tools/compare.py look.png pageNNN/rows/r07_a.png 0.30 0.55 wort1 wort2 wort3

  puts the piece of the row between 30 % and 55 % of its width, enlarged, above all cuttings of each candidate.
* `first/outline.md`, `first/unit.md`, `first/pageNNN/argument.md`, `changes.tsv`, `loop.tsv`: the first round.

## What to do

**1. Take over the argument.**  Read `first/outline.md`, `first/unit.md` and each `first/pageNNN/argument.md`
against `text.md`.  Do not take the steps on trust: for each page note where a step is asserted and not derived,
where the status `holds` is generous, and which words the step leans on.  Those words are your first list.

**2. Every row against its check sheet** (this is the bulk of the work; do not skip rows, do not sample).  Open
`check/rNN.png` for each row of the page in turn.  Go through the row left to right and match each outline to
its number.  Count: are there as many outlines as words?  An outline more is a missed word; an outline fewer is
a word that is not there.  Then for every word with cuttings: is the outline on the row the same sign as the
cuttings (same strokes in the same order, same position on the line, same length)?  Judge **same**, **other** or
**cannot tell**.  For a word without cuttings: is it a word the argument leans on, or one whose sense is only
"good enough"?  Write one line per row into `pageNNN/rows.tsv`:

    r07<TAB>outlines seen<TAB>words read<TAB>numbers judged same<TAB>numbers judged other<TAB>numbers without cuttings that matter

Every token under *other*, every token without cuttings that matters, every miscount, every `?` of the chain
and every token on your first list is a **suspect**.

**3. Each suspect: candidates first, then the ink.**  Before you look again, write down two to four words that
could stand at the place: what the step of the argument needs; what the grammar of the sentence needs; words
with the same consonants as the word read (this shorthand leaves out most vowels and many endings, so *satz*,
*setzt*, *sitz* are one outline); the term he uses for this notion elsewhere in `whole.md`.  The word as read
is one candidate among them, with no privilege.  Then run `tools/compare.py` on the place with the candidates
and decide by likeness: `keep`, `change` or `open`.  A candidate without any cutting can win only if you can
say which strokes of the outline are which sounds of the word.  For a formula: read every sign in order from
the ink, write it down, and only then compare with what was typed and with what the argument needs.

**4. The first reader's decisions.**  Every `change` and every `open` in `first/pageNNN/changes.tsv` is a
suspect too: treat it under 3 as if nobody had decided it.  Confirm it, reject it or replace it.

**5. Feed back and go round.**  Rewrite `pageNNN/argument.md` (numbered steps `S1 …`, each with its rows, how it
follows, and status `holds`, `gap` or `conflict`) with what the ink gave.  A changed word changes what the next
step needs: new suspects, next round.  Every `gap` and `conflict` that is left must have been taken to the ink
with candidates at least once.  Log each question in `pageNNN/loop.tsv`:

    round<TAB>token<TAB>argument→ink or ink→argument<TAB>the question or the observation<TAB>what the ink shows<TAB>keep, change or open

(`ink→argument` for what a check sheet showed before the argument asked; `argument→ink` for a candidate that
came from a step.)

**6. The unit.**  Write `unit.md`: the commentary on your pages together, revised from `first/unit.md` and
standing on its own: what is defined; what is claimed; each proof as a numbered derivation in modern notation
with the rows of every step; what depends on earlier pages and what is used later; which known result or text
this is and where he departs from it; slips of the writer; what stays open and what would settle it.  Say
plainly where you reconstruct and where the text says it, and where you differ from the first reader.

## The one rule that is not negotiable

**The mathematics may choose between readings that the ink allows.  It may not put on the page what the ink does
not show.**  A change needs ink: say what in the outline shows it and how the word as read would have looked
instead.  Where the argument asks for one thing and the ink plainly has another, keep the ink and begin the
note with `slip?`.  Many endings are not written at all: there grammar alone decides (`ending not written`).

## What you hand in

For each page `argument.md`, `loop.tsv`, `rows.tsv`, and `changes.tsv`: tab-separated, no header, one line for
**every suspect**, whatever the outcome, and it must be complete in itself (a change of the first reader that
you confirm is a line of yours with `change`; one you reject is a line with `keep`):

    r07.4<TAB>keep, change or open<TAB>what stands there now<TAB>certainty<TAB>ink<TAB>argument

* first column: the token; `r07.4+` for something missing after token 4 of row 7 (`r07.0+` before the first);
* third column: with `change` what he wrote (a word or words in lower case, or a formula between dollar signs in
  the checker's LaTeX; `-` if the token is to go); with `keep` the token as read; with `open` the alternatives
  separated by ` | `, the most likely first;
* `certainty`, 0 to 100: your probability that the third column (its first alternative) is what he wrote.  Be
  calibrated: a change that rests on likeness to two agreeing cuttings may be 90; one that rests on sense and an
  outline that "could be" is 60;
* `ink`: what you saw (which cuttings it is like, which it is unlike); `argument`: what the step needs.

For the unit: `unit.md`, and `method.md`: ten lines on how it went: how many rows you checked, how many
suspects came from the check sheets and how many from the argument, which of the two found more of what you
changed, what the check sheets cannot show, what was missing.  Then write `DONE` into `done.txt`.
