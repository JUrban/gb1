# Which words did the passage reader recover?

26 December, after the [whole-row conjecture
check](conjectures.md), before tabulating these words. Use the same
12-page panel and later the three complete development folds once
the primary comparison closes. This is a diagnostic of the Opus
method. It never gives a target word to a reader.

Count German alphabetic word tokens after lowercasing and stripping
only external punctuation. Keep umlauts and turn ß into ss.
Separate the reference vocabulary at **each row** by first
availability, counting repeated occurrences separately.

1. In the optical first reading here.
2. Elsewhere among the up to eight displayed alternatives here.
3. Otherwise in the raw reading here.
4. Otherwise elsewhere on the page in those same three fields.
5. Nowhere in this page's displayed words.

For every scored row independently align the sequence of these
lexical tokens to each output with unit-cost word edits. Inside
each stratum report the minimum and maximum exact matches over all
minimum-cost paths. Count both the number of reference tokens and
the number emitted in the stratum. A match for a repeated word can
use only one copy. An extra use is charged even if its spelling was
present elsewhere. Formula markers, mixed tokens and numbers are
outside this lexical analysis. The primary word error score and
its denominator stay as published. Reconcile every page to that
score before emitting aggregate counts. No model selection or
changes to the readings.

In particular, how many words in the final group can each reader
supply in text, then after seeing ink? How many emitted words in
this group have no match? Report the same quantities on the other
four groups to distinguish an overly cautious reader from one that
makes many unsupported substitutions. A word already in the packet
may have needed genuine inference. A word absent from the packet
can still have strong letter evidence in a garbled string. These
counts measure availability, not how the answer was reached.
