# Reading a notebook page as its editor: follow the argument, then look at the formulas in the ink

You are editing pages of a notebook of Paul Bernays for a lecture on mathematical logic (Göttingen, about 1927).
The words are in Gabelsberger shorthand, the formulas in ordinary notation.  A chain of machine readers has read
your pages; the formulas were typed by a checker who went through the page row by row against the photograph and
did not follow what the page is about.  Some of those formulas are not what the ink has: a letter taken for
another (B and C, x and y, a and u, a plain capital and a German one), one sign for another (& and ∨, an arrow
and ∼, < and ≤), a bar, an index or a bracket lost or added, a piece left out; and a few formulas were not read at
all.  The words around them are mostly right (roughly one in ten is not).

**Your task: for every numbered formula of your pages, decide what Bernays wrote.**  It has two steps, and the
order is the point.

Open nothing outside your folder and write nothing outside it: no temporary or scratch folder either; a helper
file or an enlarged cutting you make goes into your own folder.  No network, no programs other than what you need
to look at the files, no helpers of your own (no sub-agents).  Never leave a command waiting for input; never
end a command with a bare `cat` or an unclosed here-document.

## How the text is written down

Everything is lower case, also nouns.  In `pageNNN/text.md` every line is a row of the page, in the order of the
running text (a row can come in two pieces when an insertion stands in between).  `F7:$…$` is formula 7 of the
page as typed; `F7:¤` is a formula nobody read (it may also be a single letter or sign in the sentence).  A line
that begins `(page N, rNN)` is a row of another page that the writer's mark puts here: context only, its
formulas have no number.

## Step 1: the argument, without the photograph

Your folder holds one folder per page, `pageNNN/`, with `text.md` and, as context, `before.md` and `after.md`
(the neighbouring pages as read, plain).  For each page:

1. Read the page and its neighbours.  Write `pageNNN/argument.md`: in five to fifteen lines, what the page does.
   What is defined, claimed, derived; which letters stand for what; which formula is taken up again in a later
   row; what each formula has to say for the sentence or the derivation around it to be right.
2. Go through the formulas one by one.  Is it well formed as typed?  Does it say what the sentence around it
   says?  Do its letters, indices and brackets agree with the same formula elsewhere on the page?  Does the step
   go through with it?
3. Write `pageNNN/expectations.tsv`, tab-separated, no header, one line for every formula that you doubt and one
   for every unread mark `¤`:

       F7<TAB>the formula the argument needs at this place, in $…$ (or a few words, if you cannot say it exactly)<TAB>your reason, one sentence

   A formula that is well formed and says what the page needs gets no line.

When this is done for all your pages, write `DONE` into a file `step1_done.txt` in your folder and stop.  You
will then be told to go on.  Do not look for photographs before that; there are none in your folder yet.

## Step 2: the ink

Now each page folder also holds

* `overview.jpg`: the photograph of the page with the rows framed and numbered;
* `sheet_AA-BB.png`: the rows four to a sheet, as they stand on the page;
* `rows/rNN_a.png` (and `rNN_b.png`): every row enlarged, a wide row in two overlapping halves;

and your folder holds `notation/`: two sheets with ten rows of the same writer from a later manuscript and, in
`notation.md`, how an editor typed their formulas: his plain and German capitals, bars, arrows, brackets.

Look at **every** numbered formula in the ink, not only at those you doubted, sign by sign.  Go back and forth:
if the ink does not show what you expected, think about the argument again; if the argument asks for something
other than what was typed, look in the ink for exactly that sign.  Decide:

* `keep`: the formula as typed is what the ink has.
* `change`: the ink has another formula, or the mark `¤` is a formula you can read.  Give it in full.  A change
  needs ink: name the stroke you saw, and say what you would have seen had the typed formula been right.
* `open`: ink and argument together do not settle it.  Give the typed formula, and in your note the other
  reading and what speaks for each.  This is a full answer; do not force a decision.

**The mathematics may choose between readings that the ink allows.  It may not put on the page what the ink does
not show.**  Where the writer's hand leaves two signs open (his B and C, a and u, a bar that may be a stroke of
the row above), the argument decides, and you say so.  Where the argument asks for one sign and the ink plainly
has another, either the writer slipped or the argument is not what you took it for: keep what the ink has and
begin your note with `slip?`.

Two ways of typing the same ink are not a change (`\to` or `\rightarrow`, spaces, `\mathfrak{A}` or
`\mathfrak A`).  Type in the style of the page.

Write `pageNNN/formulas.tsv`, tab-separated, no header, one line for **every** numbered formula of the page:

    F7<TAB>keep, change or open<TAB>the formula in $…$ (with keep and open, as typed)<TAB>certainty<TAB>ink<TAB>argument

* `certainty` 0 to 100: your probability that the formula in your line is what Bernays wrote.
* `ink`: what you saw at the place that decides (one sentence).
* `argument`: what the page needs at this place and whether the formula gives it (one sentence).

When all pages are done, write `DONE` into a file `done.txt` in your folder and stop.
