# A check for a reader of Gabelsberger shorthand: 39 places of the 1929/30 manuscript

**Why.**  Where the machine reading of this manuscript and its finished transcription have different words,
two machine judges were asked which word the outline shows.  Each saw only the outline, cut out of its row,
and labelled outlines of both words from other pages; neither saw the sentence or the other's answer.  One is
of the make of the reading chain (Claude Opus), the other is not (gpt-6.2-sol, run by the second worker on this
repository).  Over 118 places both prefer the machine reading's word, but not equally: 79 % and 64 % of their
decisions, and where they disagree the first is for the machine reading 16 times and the second 3 times
(`reports/ms1927.md`, section 2h; `annotations/outline_judge/`).  Tests with a known answer cannot say which
of the two reads the ink better, because both pass them.  A person who reads the script can.

**What is here.**  All 19 places where the two judges decided differently, and a seeded draw of ten places
where both chose the machine reading's word and ten where both chose the transcription's, in shuffled order
(`scripts/human_check_2930.py`).

* `places.md`: page, row, the outline's number in the row, and the two candidates A and B (which is whose is
  not said and changes from place to place);
* `sheets/NN.jpg`: the row with the rows above and below it, cut from the photograph and cleaned, and under
  them the sheet the judges saw: the outline, and outlines of this hand labelled from other pages for each
  candidate (the word itself where it occurs there, otherwise words that begin or end alike, otherwise none);
* `answers.tsv`: to fill in: `A`, `B`, `neither` (with your own reading) or `cannot tell`;
* `key.tsv`: which candidate is whose and what each judge chose.  **Open it after answering.**

The pages are those of the photographs in `photos/PB-Lect2930` (the page number is the manuscript page of the
transcription).  "Outline no. 5 of 7" counts the outlines of the row from the left as the machine reading has
them and can be off by one where outlines were split or joined.  The labelled outlines take their labels from
the transcription of other pages, so a label can carry that transcription's own slips.

**What the answers decide.**  At the 19 places of disagreement: which judge is nearer to a human reader, and
with that whether the share of differences that are the transcription's is nearer 64 % or 79 %.  At the 20
places of agreement: whether two machine judges agreeing can be taken as a finding (the lists in
`notes/transcription_doubts.md` rest on that).  The same answer would carry to the 1927 notebook, where only
the first judge has been asked.  Send the filled `answers.tsv` back or commit it.

None of these pages is a test page of the recogniser; the machine reading of each was made by a recogniser
that had not seen the page.
