# Single letters from handwritten formulas

You are shown single letters cut out of handwritten mathematical formulas (ink, about 1930, one hand).  Each is
one of these signs (letters, digits and connectives; below, "letter" stands for any such sign): **A**, **B**, **C**, **0**, **&** or **∨**.

* `exemplars.png`: letters from the same manuscript with their labels ("this is A", "this is B", "this is C", "this is 0", "this is &", "this is ∨").
* `items.png`: the unlabelled letters, numbered.  `items/NN.png` is each of them, enlarged.

The letter in question is the one in the middle of each picture.  Other ink stands beside it or crosses it in
some pictures: brackets, the letters and signs of neighbours, a stroke of the row above or below, the ruling of
the paper.

You are not told where an item stands or what its formula says, and nothing depends on your giving one answer
rather than another.  Some items are known to us and some are not; you cannot tell which.

## What to do

For every item: look at the enlarged picture and describe the strokes you see in the middle (how many strokes,
where the pen goes up or down, a loop, a bowl, a crossing, a stem above the others or a tail below the line),
compare with the labelled letters, then name the letter.  If the ink does not let you decide, say `cannot tell`;
that is a full answer and better than a guess.  If one letter is written over another, say so in the last
column and name what lies on top if you can see it.  Do not reason about which letter would make sense: you have
no formula to reason about.

## What to hand in

* `answers.tsv`, tab-separated, no header, one line an item, in the order of the numbers:

      item number<TAB>one of A, B, C, 0, &, ∨, or cannot tell<TAB>certainty 0 to 100<TAB>the strokes you saw, and what hindered

* last, `done.txt` with one line: how many items you gave each answer.
