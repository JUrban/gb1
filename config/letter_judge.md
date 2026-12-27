# Single letters from a handwritten formula

You are shown single letters cut out of a handwritten mathematical formula (ink, about 1930; parts of the page are
struck through).  Each stands in brackets as the argument of a sign and is one of two letters: **x** or **y**.

* `exemplars.png`: letters from the same page with their labels ("this is x", "this is y").
* `items.png`: the unlabelled letters, numbered.  `items/NN.png` is each of them, enlarged.

The letter in question is the one in the middle of each picture, between the brackets.  Other ink crosses some
pictures: cancelling strokes, the brackets and letters of neighbours, the edge of the page.

You are not told where on the page an item stands or what the formula says, and nothing depends on your giving
one answer rather than the other.  Some items are known to us and some are not; you cannot tell which.

## What to do

For every item: look at the enlarged picture, describe the strokes you see in the middle (a cross of two short
strokes? a stroke that goes below the line, a loop, a tail?), compare with the labelled letters, then name the
letter.  If the ink does not let you decide, say `cannot tell`; that is a full answer and better than a guess.
Do not reason about which letter would make sense: you have no formula to reason about.

## What to hand in

* `answers.tsv`, tab-separated, no header, one line an item, in the order of the numbers:

      item number<TAB>x, y or cannot tell<TAB>certainty 0 to 100<TAB>the strokes you saw, and what hindered

* last, `done.txt` with one line: how many items you answered x, y and cannot tell.
