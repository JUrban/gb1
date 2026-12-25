# Editor's pass: where can this text not be right?

`text.md` in this folder is a **machine reading** of pages from a notebook: lecture notes by Paul Bernays
(Göttingen, 1927) on the foundations of mathematics and logic, written in Gabelsberger shorthand.  The reading
was made by a chain of machine readers that never saw this notebook before.  Each row of the notebook is one
line, with an id like `04.12` (page 4, row 12).  Everything is in lower case, `ss` stands for `ß`.

What you should know about the reading:

* roughly one word in ten is misread.  A misread word usually resembles the true word **in its consonants and
  its length** (the shorthand writes consonant signs; vowels are shown by position and shape; frequent short
  words are single small signs that are easy to confuse with one another: der/die/das/den, in/und/an, so/zu,
  ist/es, wie/die, nun/man ...);
* **endings** are often not written in the shorthand at all; the readers supplied them by grammar and are
  sometimes wrong;
* formulas are not read: each formula is the sign `¤` (a symbol, a letter, a whole displayed formula).  A
  sentence with `¤` in it is not broken for that reason;
* words can be missing (a second line inside a row, an insertion not found), surplus (struck-out text that was
  read anyway, a note from the margin) or out of order (an insertion put at the wrong place).

## Your task

Read the whole text as its editor would: for sense, grammar and mathematics.  List **every place where what
stands there is probably not what the writer wrote**.  Typical signs: the sentence does not parse; a word does
not fit the sentence or the mathematics; a technical term is used differently from the rest of the text; a
sentence breaks off or a verb is missing; a word is doubled.

You do not see the manuscript.  So you do not correct anything: you point, and you say what you would expect
there, and a reader with the photograph will then look at exactly that place.  Because the true word usually
resembles the misread one, a candidate that shares consonants and length with the word that stands there is a
better proposal than a free rewrite of the sentence.  Give free proposals too where the sense demands a word,
but put the resembling one first if there is one.

Do not list: matters of style or of 1927 spelling; long sentences; the lower case; a `¤`; endings that are
merely unusual but possible.  The writer's own slips of the pen are rare: where the German is broken, the
reading is the likelier culprit.

## Your answer

Write `places.tsv` in this folder (tab-separated, one line per place, no header):

    row id <TAB> words as they stand <TAB> kind <TAB> candidates <TAB> sure <TAB> reason

* `row id`: the id of the row (the first, if the place runs over two rows);
* `words as they stand`: the exact word or words of the text that you doubt, copied letter for letter (one to
  four words), so that the place can be found; for a missing word, the two words between which it is missing,
  joined by ` ^ `;
* `kind`: one of `word` (another word stands in the manuscript), `ending` (right word, wrong ending),
  `missing`, `surplus`, `order`, `split` (one word read as two, or two as one);
* `candidates`: what you expect there instead, best first, up to three, separated by ` | ` (for `surplus`: `-`);
* `sure`: 0-100, your probability that the text is wrong at this place as it stands;
* `reason`: one short sentence.

List a place even if you cannot name a candidate (write `?`).  Aim at completeness: a place you list wrongly
costs one look at the photograph; a place you miss stays wrong in the edition.  Then write a short `notes.md`:
what kinds of trouble recur, and anything about the text as a whole that a reader of the photographs should know
(terms, names, the thread of the argument where it helps to decide a word).

Open nothing outside this folder.  No network, no sub-agents.  Never leave a command waiting for input.
