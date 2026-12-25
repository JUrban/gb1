# Second pass: check a reading of shorthand lecture notes against the ink

The pages are lecture notes on mathematical logic (Göttingen, winter 1929/30: propositional and predicate
calculus, axiomatics, consistency, the decision problem, with references to the literature), written in German
in Gabelsberger shorthand by one writer. An automatic recogniser has read every row. A first reader, who knew
German and logic but saw **no image**, has corrected the recogniser's reading from its text output alone. You
now have the images of the rows. Your task is to check that reading against the ink and to give, for every row,
the text that is written there.

## What you may use
Only the files in this folder. Do not open, list or search anything else on this machine, and use no web search
or other outside source. Your own knowledge of German, of mathematical logic and its literature, and of
shorthand is allowed and wanted. You may run `/project/rocm-venv/bin/python` (with PIL) only to crop or enlarge
images of this folder and to write or check your answer files; scripts and crops you make stay in this folder.

## What is in the folder
- `pages/pNNN.txt`: the rows of a page in order. Consecutive rows usually continue one another; some rows are
  headings, marginal notes, page numbers or formulas only. For each row:
  - `raw`   : what the network reads letter by letter from the ink, without a dictionary. Noisy; the script does
    not write many letters, and the network garbles words it has rarely seen.
  - `first` : the recogniser's own decision with a word list; it replaces unknown words by frequent ones.
  - `alt N` : other readings of the row that the recogniser considered.
  - `eye`   : an independent reading of the row made from its image by another reader, who had the gallery but
    saw none of the recogniser's readings. Often right about long words and about the number of words in a row,
    often wrong in small frequent words and endings. `⟨?⟩` is an outline it could not name, `⟨?:signs⟩` gives the
    signs it made out.
  - `now`   : the first reader's reading. **This is your starting point.**
  - `guess` : shown where the first reader would go further from the sense alone, without support in the readings.
  - `changed:` each change of the first reader against `first`, with its kind (alt = taken from an alternative,
    raw = suggested by the raw reading, eye = taken from the `eye` reading, ending = inflection by grammar, conjecture = from the sense alone) and
    the certainty the reader gave it.
  - `¤` stands for a formula or symbol region; rows marked "not read by the recogniser" have no reading.
  - `known :` some rows have already been transcribed by the editors of the notes. Such a row shows only this
    line: it is the text of the row and it is certain. Do not check it, do not change it and do not list it in
    your answer. It is your context, and its image (in `rows/`) shows how this writer writes exactly these
    words on this page: use it like the gallery.
  - `formula :` and `other   :` a row that holds only a formula (`¤`), or no text at all (a page number,
    a rule). It is shown so that you see where it stands. It is not read: do not list it in your answer.
- `sheets/pNNN_rowsAA-BB.jpg`: the images of the rows of a page that are to be read (the `known` rows are not on
  the sheets), five to a sheet, each with its row number in red at the left. A strip is cut generously: ink of the row above or below can intrude at its upper or lower edge;
  the row meant runs through the middle of the strip.
- `rows/pNNN/rRR.jpg`: the same strips singly at full resolution, for a closer look.
- `gallery/`: outlines of known words from **other** pages of the same notes. `gallery/index.json` maps a spelling
  (lower case) to up to four image files in that folder; 997 spellings. Look a word up there to see how this
  writer writes it, or a word with the same beginning or ending. The outlines were cut out by machine and scaled
  to one height: check that a crop shows the whole word, and compare shapes and proportions, not size. A word
  that is not in the index only has no example.

## How the script works

A word is one connected outline, or a few. Consonants are signs; vowels are mostly **not** written as signs of their own but shown by how the neighbouring consonant is written:

| what you see | what it means | example |
|---|---|---|
| plain hairline between two consonants | `e` | |
| following consonant thickened | `a` | Kehle : kahle |
| following consonant set low: long signs a little, middle signs by half, small signs entirely below the line | `u` | decken : ducken |
| following consonant set high, small signs up to the upper line | `i` | necken : nicken |
| low and thick | `au` | Zahn : Zaun |
| small sign joined to a middle one at half height | `a` (optional, instead of thickening) | Mann, kam |
| preceding consonant rounded | `o`; the same but longer and flatter: `ö` | Hebel : Hobel |
| steep `t` or `r` | `i` | beten : bitten |

* If a small first sign stands before a larger one, the small sign itself is raised or lowered to carry the vowel.
* **Size tells consonants apart.** There are three classes: small, middle, long. Small signs are at most half a middle one, long ones about 2 1/2 times. Everything is relative to the neighbouring signs.
* **This writer hardly shades.** Measured on his words, `a` is not visibly thicker than `e` or `i`. Do not reject a word with `a` because no stroke is thick; the printed dictionary does shade.
* The same word in his hand varies by about 20 % in height, width and proportions, and 6 degrees in slant.

**Endings, prefixes, compounds**

* The stem of a longer word usually looks like the base word: inflected forms, and words in -ig, -lich, -er, -isch, -ung, -keit, -bar, -haft, -los, start with the outline of the stem. So a gallery outline with the same beginning is useful evidence, and the rest of the outline must then account for the ending.
* Suffixes have fixed signs. -ung is a `u` lengthened down to the lower line and fuses with some preceding consonants; -heit is an `h` lengthened to the left, running back under the stem; -bar is a strengthened "wr".
* Compounds: the parts are written as they are alone, closely joined or now and then set apart. The second part starts at the height where the first ends, so it can look shifted.
* Prefixes un-, ge-, an- mostly leave the stem unchanged. With ver-, be-, zu- it changes more. er-, her-, ver-, vor- move up or down to where the stem begins.
* **Inflection endings may be left out** where no confusion follows. The word can therefore have an ending that is not on the paper; grammar must then decide.
* A change of the stem vowel changes the outline; an ending can be fused with the last consonant. Frequent words can be abbreviated to one or two signs, and their letters then have no ink of their own.

## How to work
1. Go page by page in the order of the page numbers. Read the page text first, then open its sheets.
2. `now` is right in most words. Check, in this order of importance: every `changed:` item and every `guess`;
   words where `raw` and `now` disagree strongly although nothing was changed; places where the sentence still
   makes no sense. Rows that are only formulas need no check.
3. For a doubtful place, say first which visible difference you expect between the competing words (number of
   outlines in the row, length of the outline, a characteristic sign, an ending), then test it on the strip and,
   where it helps, on gallery outlines. Count the outlines of the row against the words of the reading: a
   missing or surplus word shows there.
4. The ink decides between words; the sense decides between words the ink allows. Do not write a word the
   outline contradicts because it reads better, and do not keep a word of `now` that the outline contradicts.
   Where the ink shows no ending and the grammar asks for one, keep what fits the ink best and say so.
5. Where you cannot decide, keep the word of `now` and list the place under `unsure`.
6. Do not join or split rows and do not move words between rows. Do not write out formulas: `¤` stays.

## Conventions of the text
Lower case throughout; `ss` for `ß`; ä ö ü kept; punctuation attached to the word before it; single spaces.
Abbreviations as written (`z.b.`, `d.h.`, `bzw.`). Do not modernise or normalise spelling.
Three cases the rows often show (conventions of this edition; they say how to write a thing down, not what to
read):
- **Ditto marks.** Marks that repeat what stands above them are written as `„`, one per mark, standing alone
  (`¤ „ „ ¤`). Do not write out the repeated words: a later step does that and keeps your row as written.
- **Struck-out ink.** Words the writer struck out are left out of `final`; name them in `seen` of a check
  (`struck out: ...`), so that they are not lost.
- **Ink of another row.** An insertion written above or below the line belongs to the row it is inserted into,
  at its place; ink of the neighbouring row that only intrudes into the strip is not part of this row.

## What to deliver
For each page one file `answers/pNNN.json`:

```json
{
 "page": 3,
 "rows": {
  "07": {
   "final": "the complete row as you read it",
   "checks": [
    {"word": "the word of now, or the place", "verdict": "confirmed | corrected | reverted | unsure",
     "to": "your word, if it differs from now", "seen": "what the ink shows, in a few words", "sure": 0-100}
   ]
  }
 }
}
```
List every row in which you examined something, also when `final` is the same as `now`; rows you do not list
count as `now`. `verdict`: confirmed = the ink supports the word of `now`; corrected = you read another word;
reverted = the word of `first` was right after all; unsure = undecided, `final` keeps `now`. `sure` is your
probability that the word in `final` is right. Row keys are the two-digit row numbers. Check that every file
parses as JSON.

Be thorough rather than fast: a place you did not look at is a place nobody has checked against the ink.
