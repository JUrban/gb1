# A check that needs a reader of the script: thirty places, about half an hour

**Why.**  On the pages of the 1927 notebook that have a transcription, the machine reading and the
transcription differ at about one word in eight.  Blind judges (language-model readers shown both words
without being told whose they are) say the ink is with the machine reading at five places in six
(`reports/ms1927.md`, sections 2g and 2h).  Those judges read as the chain does, so they may share its
mistakes; and the transcription of this notebook is a working draft, so it may simply be wrong there.
No count made by a machine can tell these two apart.  Thirty answers from a person who reads
Gabelsberger can.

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
this notebook is near the judges' figure (2 to 3 words in a hundred, after the second pass); if it is with
the transcription at most of them, the judges lean to the chain's kind of word and the chain's error is
nearer the raw count (about 13 in a hundred).  Send the filled `answers.tsv` back or commit it; the count
is two lines of code and will be added to `reports/ms1927.md` with the name of whoever checked, if they
wish.

The pages are development pages: every stage of the chain was built with them in view, so nothing here is
a test of the chain.  It is a test of the judges.
