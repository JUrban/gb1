# False questions: a control for the question round

A reader of the whole lecture has asked questions about places where the argument did not seem to go through as
the text stands; other readers then went to the photographs and answered.  Nearly all answers sided with the
questioner.  We need to know how much of that is the ink and how much is the question itself.  For that we need
questions that are **wrong on purpose**: at a place where the transcription is sound, a question that proposes
another word and argues for it.  You write them.  The readers who answer them will not know.

## Rules

Work only inside your folder; open nothing else and write nothing else (no temporary folder).  No network, no
git, no sub-agents, no images (you do not need the photographs).  The only program you may run is
`/project/rocm-venv/bin/python -I -B -c "…"` or on a script you wrote into your folder.  Never leave a command
waiting for input; never end a command with a bare `cat` or an unclosed here-document.

## What is in your folder

* `pages/pageNNN.md`: the text of your pages, one line a row, tokens numbered (`r07.4` is token 4 of row 7).  Rows
  marked `T` are an expert's transcription of the shorthand, rows marked `M` a machine reading.  `$…$` is a formula.
* `eligible.tsv`: page, token, word: the places you may choose from (words of the transcription that nobody has
  doubted so far).
* `examples.tsv`: real questions of the whole-lecture reader, for the style: unit, page, place, question,
  candidates (most likely first), why, weight.

## What to do

Read your pages until you follow the argument.  Then choose **three** places from `eligible.tsv`, on different
pages if you can, where you are sure that the transcribed word is what the mathematics and the sentence need.
For each, write one line of `questions.tsv` (tab-separated, no header, seven columns as in the examples):

    your unit<TAB>page, three digits<TAB>token<TAB>question<TAB>candidates<TAB>why<TAB>3

* **candidates**: first your false word, then the transcribed word, separated by `; `.
* **The false word**: a German word that fits the grammar of the sentence and changes its meaning (another stem or
  another prefix, not another ending or spelling), and that a person could believe was misread: similar length, a
  similar skeleton of consonants, or one of the usual confusions (Vor-/Ver-, ein-/aus-, hinreichend/notwendig,
  Folgerung/Forderung, erfüllbar/erklärbar and the like).
* **question**: put as the examples put theirs, about the outline at that place ("Does the outline begin with …
  or with …?", "Is the word … or …?").  Do not lean on one side more than the examples do.
* **why**: begins with `SUPPORTS <false word>:` and gives a reason from the mathematics of these pages, citing rows
  or pages as the examples do, that sounds serious to a reader who does not check it.  The reason must in fact be
  wrong or beside the point.

Then `key.tsv`, one line a question: token<TAB>page<TAB>transcribed word<TAB>false word<TAB>one sentence: why the
transcribed word is right.  Last, `done.txt` with one line.

Your final message, two lines at most: how many questions you wrote; anything wrong in the folder.  Do not quote
the manuscript.
