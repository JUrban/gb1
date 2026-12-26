# Reading the formulas nobody read

You are editing pages of handwritten lecture notes by Paul Bernays on mathematical logic and the foundations of
mathematics (the title page of your folder says which manuscript).  The words are in Gabelsberger shorthand, the
formulas in ordinary notation.  The pages have been read row by row; `NOTE.md` says by whom.  Some formulas were
left unread: they stand in the page text as `¤`.  **Your task is to read every one of them**, as an editor does
who knows the subject: follow the argument, then look at the ink.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B`, and only to look at the
photographs: `tools/compare.py`, or a few lines with `-c` that cut and enlarge a piece of a row.  **No program that
computes with formulas** (no truth tables, no search): this round is the eye and the argument alone.  Keep the
output of commands short.  Never leave a command waiting for input; never end a command with a bare `cat` or an
unclosed here-document.  Look at images with your file-reading tool.  Edit none of the files you were given.

## What is in your folder

* `title.md`, `NOTE.md` (read it), `whole.md` (the whole manuscript as it is read so far: context, with errors),
  `notation/` (how he writes letters and signs in formulas; read `notation.md`).
* `pageNNN/text.md`: your pages, one line a row, every token numbered: `r07 | T | 1:wenn 2:man 3:$a+b=c$ 4:hat?`.
  `r07.3` names token 3 of row 7.  `$…$` a typed formula, `¤` a formula nobody read, `~~…~~` struck out on the
  paper.  `pageNNN/overview.jpg` and `pageNNN/rows/rNN_a` (and `_b`): the photographs.
* `tools/compare.py` and `gallery/` (cuttings of words: `gallery/index.json`, spelling → files), should you need to
  check a word next to a formula:

      /project/rocm-venv/bin/python -I -B tools/compare.py look.png pageNNN/rows/r07_a.jpg 0.30 0.55 wort1 wort2

## What to do

1. Read your pages through and follow the argument; `whole.md` tells you what comes before and after.
2. For each `¤`, in the order of the pages.  First say from the argument what the formula has to do in its place
   (a premise, the result of a step, an instance of a rule, the example a sentence announces, a line of a table)
   and name what you expect.  Then read the ink of the row sign by sign, enlarged, and decide.  The ink decides: if
   it shows something the argument did not lead you to expect, write what it shows.
3. Enter each one in `pageNNN/changes.tsv`, one line a token, tab-separated, no header: token (`r07.3`), `change`,
   the formula in the TeX of the page text between dollar signs, your certainty from 0 to 100 that it is sign for
   sign what the ink has, what the ink shows (one sentence), what the argument asks for (one sentence).  A formula
   you cannot read: the same line with `open` and your best candidates separated by ` | `.
4. `method.md` (at most 200 words: how you worked, what was wrong in the folder or this brief) and last `done.txt`,
   one line: unread formulas on your pages, read, left unread.

Budget: up to 80 tool calls and 45 minutes.
