# In which order did the writer mean these words to be read?

You get folders `q001`, `q002`, …, one per manuscript page (German lecture notes in shorthand with longhand
formulas).  In each:

* `overview.jpg`: the photograph of the page with numbered row frames (`r00`, `r01`, …);
* `rows/`: each row enlarged; some folders also have sheets with several rows;
* `rows.tsv`: a first reading of each row, its words numbered (it has errors; you need it only to find things);
* `joins.md`: one or more **places**.  At each place the same words are printed in two or three orders, under
  the letters A, B (C).  Where there are two, the piece that changes its place stands in ⟦ ⟧.  The letters were
  drawn at random; no order is the "old" one;
* `answers.tsv`: one line per place, for you to fill in.

A piece of text often stands outside the line it belongs to: above it, in the margin, in a box, in a second
column, with a caret, a loop, a brace or a line leading to where it belongs.  An earlier reader told a program
where such a piece goes, and at these places the instruction left the order open.

**Your task at each place:** find the pieces on the photograph and decide in which of the given orders the
writer meant them to be read.

1. Find the piece (or pieces) that change their place: which row frame, where in it (left, right, above the
   line, margin, box, column).
2. Look for what shows where it belongs: a caret or insertion mark, a loop, brace or line and where it points,
   a stroke that separates columns, a ditto mark that needs the line above it, indentation, the reading order
   of a table.
3. The sense of the text may help you choose, but it does not decide alone: an answer needs the position on the
   paper.  If the paper does not show the order, answer `?`.
4. If the paper does show an order and it is none of the orders printed (a piece belongs somewhere else
   altogether, or a printed order cuts through something that stands together on the paper), answer `N` and say
   in the last column where the piece stands and behind which row and position it belongs.

Do **not** judge whether the words are read correctly, and do not change them.  Only the order is asked.

**`answers.tsv`**, tab-separated, one line per place:

| column | content |
|---|---|
| place | as given (`q006.1`) |
| order | one letter, or `?` (the paper does not show it), or `N` (the paper shows another order than those printed) |
| certainty | 0-100: your probability that this is the order the writer meant |
| what shows it | where each piece lies (row numbers, position) and the mark or position that shows the order, in a few words.  Refer to rows and positions, not to the words: do not quote words or formulas of the manuscript |

Work through the folders in order.  Open the overview first, then only the rows you need.

<!-- Point 4 and the answer `N` were added on 26 Dec 2026 after the run H61, whose readers had this brief without
them (commit 08bc5213): at three places a reader wrote that neither printed order is what the paper shows and
could only answer `?` or choose the nearer order. -->
