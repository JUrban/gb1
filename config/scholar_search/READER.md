
## A search over the whole manuscript (new in this round)

`tools/search.py` finds rows on other pages of the manuscript.  Its file, `tools/lecture_rows.bin`, holds every
page that is in any unit, row by row, as read: the same text as `whole.md`, with the names of the rows.  It is
packed: read it through the tool, not directly.

    /project/rocm-venv/bin/python -I -B tools/search.py row 97 r20          rows like this row (its words, its formula shapes)
    /project/rocm-venv/bin/python -I -B tools/search.py words 'Bindung Negation' --from 79
    /project/rocm-venv/bin/python -I -B tools/search.py formula '(Ex) A(x) \vee (Ex) B(x)' --from 97
    /project/rocm-venv/bin/python -I -B tools/search.py open 74 r20 r34     the rows of a page as read

Every answer is two lists: rows NEAR the page you ask from (up to four pages away) and rows ELSEWHERE.  A formula
is compared by its shape: quantifiers, connectives and brackets; among rows of the same shape, those whose
letters repeat in the same pattern as yours stand first.

Use it where your argument needs something the page does not give: where the rule is stated that a step uses,
where a word is used again, where a formula of this shape stands.  A row it returns is a lead and no more.  Open
the page, read the rows around it, and cite it only for what it says, always with its rows: in `steps.tsv`,
`from the lecture (p074 r26)`.  You have photographs only of the pages of your units: a row from elsewhere is a
reading you cannot check against the ink.  Say so where a step hangs on it.

**Before your first search write `first.md`** (the tool does not run without it; do not change it afterwards):
the claim as you read it; where the page's argument stops or what it leaves out; the alternatives you see, which
you think right and why; and what you expect the rest of the lecture to hold.  At least 300 characters.

In `answer.md`, add a section `## What the search changed`: for each thing you looked for, whether you found it
and where, and whether it changed the view of `first.md`.  Give there one prediction about the ink that someone
can check (a token of your pages that must read so and so if you are right), and the strongest objection to
your own answer.  These two belong to the 1,400 words.
