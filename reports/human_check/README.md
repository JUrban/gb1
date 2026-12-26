# A check that needs a reader of the script: thirty places, about half an hour

**Why.**  On the pages of the 1927 notebook that have a transcription, the machine reading and the
transcription differ at about one word in eight.  Whether the machine reading or the transcription (a
working draft) is right at those places, no machine of ours can say; three kinds were tried (25 December,
`reports/ms1927.md`, section 2h):

* language-model judges shown the photograph, the typed row and both words chose the machine's word at five
  places in six; but readers given the typed row and **no photograph** chose it even more often, so those
  judges follow the sentence;
* the recogniser the chain is built on prefers the chain's word by construction;
* a recogniser that never saw this hand prefers whatever the outline looks like sign for sign, right or
  wrong.

So the chain's word error on this notebook is known only to lie between 1 and 13 words in a hundred.
Thirty answers from a person who reads Gabelsberger would say where.

Since the night of 25 December one machine witness has passed its controls: a judge shown a single outline
and labelled outlines of both words, with no sentence (`reports/ms1927.md`, 2h, H19).  It puts the chain's
word in the right at about 87 % of the word-for-word differences.  It is of the chain's own make, and on the
1929/30 pages a reader of another make preferred the chain's word 14 points less often than it did (26 Dec,
130 places), so the thirty answers are still what would settle it: they would now say which of the two makes
of judge reads the ink better.

**What is here.**  Thirty places from the development pages of the notebook (the writer's pages 1 to 10),
drawn by a fixed seed from the places where the two readings have different words: twenty of the 71 where
the blind judge sided with the machine reading, ten of the 13 where it sided with the transcription, in
shuffled order.

* `places.md`: the list, with the words around each place and the two candidates A and B (which of them is
  the machine's is not said, and it changes from place to place);
* `sheets/NN.jpg`: for each place the row with the rows above and below it, and for each candidate a few
  outlines of this hand from the 1929/30 manuscript with their transcribed words (words that begin or end
  alike, where the word itself does not occur there);
* `answers.tsv`: to fill in: `A`, `B`, `neither` (with your own reading) or `cannot tell`;
* `key.tsv`: which candidate is whose and what the blind judge chose.  **Open it after answering.**

"Outline no. 6 of 7" counts the outlines of the row from the left as the machine reading has them; where
the machine split or joined outlines the count can be off by one, and at a few places the alignment paired
words of neighbouring rows: answer `neither` there and say so.

**What the answers decide.**  With the twenty and the ten weighted by 71 and 13: if the ink is with the
machine reading at most of the twenty, the draft transcription is what differs and the chain's error on
this notebook is near the low end (2 to 3 words in a hundred, after the second pass); if it is with the
transcription at most of them, the chain's error is nearer the raw count (about 13 in a hundred) and its
later passes are smoothing the text rather than reading it.  Send the filled `answers.tsv` back or commit
it; the count is two lines of code and will be added to `reports/ms1927.md` with the name of whoever
checked, if they wish.

The pages are development pages: every stage of the chain was built with them in view, so nothing here is
a test of the chain.  It is a test of whose word the ink has.
