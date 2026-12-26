
## A search over the whole notebook

`tools/search.py` finds rows on other pages.  Its file, `tools/lecture_rows.bin`, holds every page that is in
any unit, row by row, as read.  It is packed: read it through the tool, not directly.

    /project/rocm-venv/bin/python -I -B tools/search.py row 97 r20          rows like this row (its words, its formula shapes)
    /project/rocm-venv/bin/python -I -B tools/search.py words 'Bindung Negation' --from 79
    /project/rocm-venv/bin/python -I -B tools/search.py formula '(Ex) A(x) \vee (Ex) B(x)' --from 97
    /project/rocm-venv/bin/python -I -B tools/search.py open 74 r20 r34     the rows of a page as read

Every answer is two lists: rows NEAR the page you ask from (up to four pages away) and rows ELSEWHERE.  The
tool does not run before `first.md` is written (at least 300 characters).

Use it for step 3.2: to find another place where the notebook makes the argument of a marked step, and there
the condition the step lacks.  If the condition itself may be illegible where you look for it, do not search
for its words: search from the last row before it that reads cleanly (`row PAGE rNN`), open the best hit and
read a few rows on either side.  A row the tool returns is a lead and no more: cite it only for what it says,
always with page and row, and remember that you cannot check it against the ink.
