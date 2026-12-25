# Correcting a recogniser's reading of shorthand lecture notes, from text alone

The pages are lecture notes on mathematical logic (Göttingen, winter 1929/30: propositional and predicate
calculus, axiomatics, consistency, the decision problem, with references to the literature), written in German
in Gabelsberger shorthand. An automatic recogniser has read every row, and a second reader has read the rows from their images. You get both readings as text. You do not get
the images. Part of the rows has been transcribed already (see `known` below); for the others you get no
transcription. Your task is to give, for every row, the text that
was most probably written.

## What is in a page file
`pNNN.txt` lists the rows of one page in order. Consecutive rows usually continue one another (a sentence runs
over several rows); some rows are headings, marginal notes, page numbers or formulas only. For each row:

- `formula :` and `other   :` a row that holds only a formula (`¤`), or no text at all (a page number,
  a rule). It is shown so that you see where it stands. It is not read: do not list it in your answer.
- `known :` some rows have already been transcribed by the editors of the notes. For such a row you get only
  this line: it is the text of the row and it is certain. It is your context. Do not change it and do not list
  the row in your answer. The other rows are the ones to read:
- `raw`   : what a neural network reads letter by letter from the ink, without any dictionary. It is noisy, but
  it is the only direct trace of the ink you have. The script does not write many letters (unstressed e, many
  vowels, doubled consonants, endings), frequent words are single short signs, and the network garbles words it
  has rarely seen. So `raw` is often a misspelt but recognisable version of the true word.
- `first` : the recogniser's own decision, made with a word list and a simple word-sequence model. It replaces
  words it does not know by frequent words, and it knows nothing of the sense of the sentence.
- `alt N` : other complete readings of the row that the recogniser considered, best first.
- `eye`   : a second, independent reading of the row. It was made by a reader who looked at the image of the
  row with a gallery of this writer's known outlines, and who saw neither the recogniser's readings nor any
  transcription. That reader is not trained on this hand. It counts the outlines of a row well and is often
  right about long words whose parts it could compare; it is often wrong in small frequent words and in
  endings, and it sometimes writes a word that merely fits. `⟨?⟩` is an outline it could not name, `⟨?:signs⟩`
  gives the signs it made out. A row without an `eye` line was not read by it.
- `¤` stands for a formula or symbol region. You cannot see it. Keep every `¤` where `first` has it unless an
  alternative clearly places it better. Never write out a formula.

## Conventions of the text
Lower case throughout; `ss` for `ß`; ä ö ü kept; punctuation attached to the word before it, as in `first`;
single spaces. Abbreviations as written (`z.b.`, `d.h.`, `bzw.`). Do not modernise or normalise spelling.

## How to decide
1. Start from `first`. Most words in it are right. Change a word only for a reason.
2. A change counts as **supported** when the new word (a) stands at that place in one of the alternatives, or
   (b) is clearly nearer to `raw` than the word of `first` is (the letters that the script does write agree).
   The new word need not be in any of the readings: you may write a word that only `raw` suggests.
   A change is also supported when (c) the new word stands at that place in `eye` and `raw` does not speak
   against it (the letters `raw` has there fit the word, or `raw` is garbled or empty there); say so (kind
   `eye`). `eye` and the recogniser are two witnesses who did not see each other: a word on which `eye` agrees
   with `raw` or with an alternative is the best supported there is; where they disagree, neither wins by
   itself, and the sense decides between the words they offer.
3. The sense of the sentence, the mathematics, the rows before and after, and grammar tell you which supported
   word is right, and where `first` cannot be right. They do not by themselves justify a word that neither `raw`
   nor an alternative points to.
4. Inflection endings are a special case: the script often leaves them out, so `raw` may not show them. Where
   grammar clearly requires another ending of the same word, you may change the ending; say so (kind `ending`).
5. Where you believe from the sense alone that another word was written, without support in `raw` or the
   alternatives, that is a **conjecture**. It goes into `best` but not into `strict` (see below).
6. Do not join or split rows, do not move words between rows, do not add words for which there is no trace in
   `raw` or in `eye`, and do not delete words unless an alternative, `raw` or `eye` lacks them too. The
   recogniser sometimes drops a word: where `eye` has a word more than every reading of the recogniser and the
   sentence needs it, add it (kind `eye`).

## What to deliver
For each page file `pNNN.txt` write one file `pNNN.json` into your answers folder:

```json
{
 "page": 3,
 "rows": {
  "07": {
   "strict": "the row with supported changes and grammatical endings only",
   "best": "the row as you think it was written, conjectures included",
   "changes": [
    {"from": "word(s) in first", "to": "your word(s)", "kind": "alt | raw | eye | ending | conjecture", "sure": 0-100, "why": "short reason"}
   ]
  }
 }
}
```
List only rows in which you change something; every other row counts as `first`. `strict` and `best` are
complete rows. `sure` is your probability that this change is right. Row keys are the two-digit row numbers of
the page file. Check that every file parses as JSON.

Work page by page in the order of the page numbers; pages that follow one another in number usually continue
the same text. Be bold where the sense is clear and the raw reading agrees; be honest where it is not.
