# This time: the formulas only

Everything `BRIEF.md` says about the files in this folder and about how formulas are typed holds.  This time you
do **one thing: type every formula on the two pages, sign for sign.**  Do not check the words, the strike-outs,
the insertions or the editor's doubts, and write no `keep`, `replace`, `struck`, `valid` or `move` lines.

For each row of each page open the enlarged halves and find the formulas: every `¤` of `rows.tsv`, and any formula
that has no mark (in a row, or in no frame: look at `overview.jpg`).  Write in `edits.tsv` of the page's sub-folder,
tab-separated, no header:

    rNN <TAB> formula <TAB> K <TAB> $...$ <TAB> certainty <TAB> what was hard, if anything
    rNN <TAB> insert <TAB> after K <TAB> $...$ <TAB> certainty <TAB> ...        (a formula that has no mark)

`K` is the number of the word that carries the `¤` in `rows.tsv`.  One line per formula; a row with two marks gets
two lines.  A mark that is no formula at all (an underline, a brace, a quotation mark, a repeated frame) gets

    rNN <TAB> delete <TAB> K <TAB> <TAB> certainty <TAB> what it is

Take your time over the long formulas.  Go bracket by bracket and letter by letter.  Count the opening and the
closing brackets as they stand on the paper and do not balance them yourself.  Look at every bar and how far it
reaches, at every index and stroke.  Compare each capital letter with the two notation sheets.  Where a letter
could be one of two (a small Latin letter against another, a Latin capital against a German one, a letter against
a Greek one), type the likelier one and name the other in the last column.  Do not correct or complete the
mathematics: if the paper has a slip, type the slip.

At the end write a short `notes.md` in your folder: which formulas you could not settle.
