# The script of one capital letter

You are looking at photographs of a handwritten notebook of mathematical logic (German, 1927).  In formulas the
writer uses letters of two scripts: Latin letters and German letters (the German handwriting forms).  Every
numbered item is one formula on its row, and in that formula stands the capital letter **S**, sometimes alone,
sometimes as the first letter of a short name.  The only question is: **in which script is that capital written?**
Nothing is typed out for you, and nothing else about the formula matters.

## What is in your folder

* `itemNN_1.png` (and for a long formula `itemNN_2.png`): at the top the whole row, reduced, with two red ticks that
  mark the stretch of the formula; below it that stretch enlarged, with rulers.  The capital **S** you are asked
  about stands inside the marked stretch.
* `items.md`: for every item one line that says where in the marked formula the capital **S** stands (the first
  letter of a three-letter name, or the first letter of the formula).  It says nothing about the script.
* `examples.md` with four pictures: two capitals **S** known to be Latin and two known to be German.
  **Do not open `examples.md` or the example pictures before step 2.**

## Work in this order

1. **Sort by shape, without the examples.**  Look at every item.  Describe the capital in a few words: where the
   stroke begins, what the top and the upper right of the letter do, loops, whether it goes below the line.  Put
   the items into groups by the shape of the capital alone and call the groups `g1`, `g2`, ...  (two groups, or
   more if you see more shapes).  Write `groups.tsv`, one line an item:
   `item <tab> group <tab> the shape in a few words`.
2. **Then open `examples.md` and its pictures.**  Decide which of your groups has the shape of the Latin examples and
   which the shape of the German ones.  Go back to any item you are unsure of.  Write `answers.tsv`, one line an
   item: `item <tab> latin | german | cannot tell <tab> certainty 0-100 <tab> group <tab> a few words on what you saw`.
3. Write `done.txt` with one line.

## Rules

* Judge the ink of the capital, not what a formula of this kind usually has.  The same name or letter can be written
  in either script; that is the question.
* Answer for the letter that `items.md` points at.  If you cannot find it in the marked stretch, answer
  `cannot tell` and say so.
* `cannot tell` is a full answer.  A wrong `latin` or `german` costs far more than a `cannot tell`.
* Every item gets a line in both files.
