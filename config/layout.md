# Layout of a page of shorthand notes: what is struck out, and what belongs where

The pages are handwritten lecture notes, in German, in Gabelsberger shorthand, by one writer. Each page has
already been cut into rows by a program, and the rows have been read by others. **You do not have to read the
shorthand.** Your task is to look at the page as a writer's working sheet and to record three things that a
row-by-row reading cannot see:

1. what the writer **struck out**;
2. which rows are **not running text at the place where they stand**: an insertion written in the margin or
   between the lines that belongs at a mark elsewhere, a note set apart by a frame or bracket, a heading;
3. the **order** in which the rows are meant to be read, where it is not top to bottom.

You change no word. Your record is used to show struck text as struck and to put insertions where the writer
wanted them.

## What you may use
Only the files in this folder. Do not open, list or search anything else on this machine, and use no web
search or other outside source. You may run `/project/rocm-venv/bin/python` (with PIL) only to crop or enlarge
images of this folder and to write or check your answer files; what you make stays in this folder.

## What is in the folder
- `pages/pNNN.jpg`: the whole page, reduced. Every row has a thin frame and its number at the left end of
  the frame. The colours only tell neighbouring frames apart. Frames are cut generously and overlap.
- `pages/pNNN_top.jpg`, `pages/pNNN_bottom.jpg`: the upper and the lower half of the same picture, enlarged
  (they overlap in the middle of the page).
- `pages/pNNN_plain.jpg`: the page without frames.
- `pages/pNNN.txt`: the rows with their numbers and the current reading, every word with its position in the
  row: `row 07 | 1:wenn 2:man 3:die ...`. `¤` stands for a formula or symbol. The reading can be wrong, and it
  can have more or fewer words than the ink; it follows the row from left to right.
- `rows/pNNN/rRR.jpg`: each row as a strip at full resolution. A strip is cut generously, so ink of the row
  above or below can show at its edges; the row meant runs through the middle.

## What counts

**Struck out.** A pen line drawn *through* the writing along its length (straight, wavy or repeated), short
strokes crossing a word, or a passage crossed by a large X or by diagonal lines. Whole rows, parts of rows
and single words all occur.

Not struck out: a line *under* the writing (emphasis); a frame, bracket or brace around text that is not also
crossed; a fraction bar, a bar over a formula, an arrow; the long horizontal stroke that is part of some
shorthand outlines (it is short, belongs to one outline and looks the same in neighbouring words); ink of the
next row touching from above or below. If a word was written over another without a cancelling stroke, it is
not struck.

**Insertion.** Text that was added later and belongs somewhere else: usually smaller, in the margin, between
two lines or in a free corner, and tied to its place by a sign that occurs twice (asterisk, circled cross,
caret, a line or arrow leading into the text). Find both ends. If rows form one insertion, they are read in
their own order and inserted together. If text written above struck words replaces them, record both: the
struck words, and the insertion at that place.

**Piece.** The program that cut the rows sometimes frames part of a line on its own: the right end of a line,
a word in the left margin before it, an underlined stretch in its middle. Such a frame is not the writer's
insertion, but it has to be read at its place in the other row: record it as a piece of that row.

**Another page.** A block can belong to another page ("zu S. 12" at its head, an arrow or line running over the
fold, a sign with a page number). Record it as an insertion whose target is that page, by the number the
writer gave the page. The other end looks like a reference in the text ("Einschaltung s. S. 15", a sign with a
number): record such a place as a mark. If the running text of the page does not go on at the top of the next
page, say where it goes on.

**Set apart.** A heading, a page or section number alone on a row, a framed or bracketed note without a place
in the running text, a list or scheme beside the text. These stay where they are; record the role. A frame
that holds no writing of its own (a rule, an underline, the edge of the sheet, a reference sign alone) is also
set apart.

No entry is needed for an insertion that the reading already has at its place inside a row, nor for a blotted
letter or sign for which the reading has no word.

**Order.** Only where rows are to be read in another order than their numbers for a reason other than an
insertion: two columns, a block written sideways, frames numbered against the order of writing.

Most rows are ordinary text. A page without any of this gets an empty list. Do not report a doubt as a
finding: every entry carries how sure you are, and only what you call sure or probable is used.

## How to work
Look at the whole page first, then at the halves. Open a row strip when you need to see whether a line goes
through the writing or under it, and where a struck stretch begins and ends. For a partly struck row, give
the positions of the words of the current reading that lie under the stroke, judged by where along the row
the stroke runs (the reading follows the row left to right; count the outlines if it helps). If the reading
clearly has no word for the struck ink, give an empty list and say so.

## What to write
One file per page, `answers/pNNN.json`:

```json
{"page": 9, "page_number": "9",
 "rows": [
  {"row": 2, "struck": "all", "sure": "sure", "seen": "one line through the whole row"},
  {"row": 19, "struck": [6, 7, 8, 9], "sure": "probable", "seen": "second half crossed by a long stroke"},
  {"row": 10, "role": "insertion", "target": {"row": 4, "after_word": 5}, "continues": [11, 12],
   "sure": "probable", "seen": "circled cross before row 10 and after the fifth outline of row 4"},
  {"row": 6, "words": [3, 4], "role": "insertion", "target": {"row": 5, "after_word": 6},
   "sure": "probable", "seen": "only these two words are small and below the line, under a caret after the sixth outline of row 5"},
  {"row": 23, "role": "piece", "target": {"row": 24, "after_word": 1}, "sure": "sure",
   "seen": "underlined stretch of the line of row 24, framed on its own"},
  {"row": 1, "role": "insertion", "target": {"page": "12"}, "continues": [2, 3, 4], "sure": "probable",
   "seen": "block behind a bracket, headed 'zu S. 12'"},
  {"row": 0, "role": "heading", "sure": "sure", "seen": "centred, underlined"},
  {"row": 16, "role": "apart", "sure": "sure", "seen": "bracketed note in the left margin, no mark"}
 ],
 "marks": [{"row": 13, "after_word": 7, "from_page": "15", "sure": "probable",
            "seen": "words 8-10 are a reference 'Einschaltung s. 15'"}],
 "continues_at": null,
 "order": null,
 "remarks": "anything about the page that the entries do not say"}
```

- `page_number`: the number the writer put on the page (usually in a top corner, in ordinary figures), as a
  string; `null` if there is none.
- `row`: the number in the frame. A row can have several entries. `struck`: `"all"` or a list of word
  positions from `pNNN.txt`; an empty list if the reading has no word for the struck ink.
- `role`: `"insertion"`, `"piece"`, `"heading"` or `"apart"`. An insertion or a piece has a `target`: on the
  same page `{"row": R, "after_word": K}` (the word position after which it is to be read, 0 for before the
  first word); on another page `{"page": "N"}` with the writer's page number. `continues`: further rows of
  the same insertion, in reading order. `words`: give it when only some words of the row are meant; without
  it the whole row is meant.
- `marks`: places on this page where text from another page is called for: the row, the word position after
  which that text is to be read, and `from_page`, the page it comes from, if the mark says so.
- `continues_at`: `null`, or `{"page": "N", "row": R}` if the running text goes on somewhere else than at
  the top of the next page (R is only known if you have that page).
- `sure`: `"sure"`, `"probable"` or `"unsure"`. `seen`: what on the page made you decide, in a few words.
- `order`: `null`, or the row numbers of the page in reading order (all of them). Do not use it for what an
  insertion or a piece says already; a row that is one half of a line with another row is a piece.
- Rows without an entry are ordinary text in place.

When all pages are done, end with one line per page: how many rows struck wholly, partly, inserted, set apart.
