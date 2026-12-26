# Two answers to one question: do they say the same?

Two readers were sent, independently, to the same places in handwritten lecture notes by Paul Bernays
(Gabelsberger shorthand, formulas in ordinary notation), each with a question about what the ink shows there.
You compare their answers.  You do not look at the manuscript and you do not decide who is right.

## Rules

Open nothing outside your folder and write nothing outside it.  No network, no git, no sub-agents.  You need no
program; if you use one, only `/project/rocm-venv/bin/python -I -B -c "..."`, with short output.  Never leave a
command waiting for input.

## What is in your folder

`items.md`: for each question its number, the place, the question, the readings the questioner had thought of
(in the questioner's order), and then the two answers under `reader 1` and `reader 2`: the answer in one
sentence, the reading given, the reader's certainty (0 to 100) and what the reader saw in the ink.  Which reader
is `1` and which `2` was drawn by coin for every question separately.

## What to do

For every question, in order, decide three things.

1. **Do the two answers say the same about what is written at the place?**
   `same`: the same reading, or the same finding (for example both: nothing is added there).  Differences of
   certainty, of wording, or of a grammatical ending that the question did not ask about do not count.
   `partly`: they agree on the point of the question but differ on something else the question asked, or one
   answers only part.  `different`: they give different readings or findings on the point of the question.
2. **What kind of answer is reader 1's, and what kind is reader 2's?**
   `first`: the reading the questioner named first.  `other`: another of the readings the questioner named.
   `new`: a reading or finding the questioner did not name.  `open`: the reader could not read the place or
   leaves it undecided between readings.
   Where the questioner named no readings, or the question is a yes/no question, take the first-named
   expectation in the question's own wording as `first` and its denial as `other`.
3. One short note where you were unsure.

## What you hand in

`verdicts.tsv`: tab-separated, no header, one line for every question of `items.md`, in its order:

    Q12<TAB>same, partly or different<TAB>kind of reader 1's answer<TAB>kind of reader 2's answer<TAB>note

Then `DONE` in `done.txt`.  Your final message: the three counts of the second column, nothing else; quote no
words of the manuscript.
