# Reading shorthand rows from the images alone

Lecture notes on mathematical logic (Göttingen, about 1930), German, written in Gabelsberger shorthand by one
writer.  You read every row of the pages in this folder **from the images**, without any earlier reading: your
reading is wanted as an independent witness, to be compared later with what a trained network reads.  A
confident wrong word is worse than an honest gap.

## What you may use
Only the files in this folder; no web search and no other source.  Your own knowledge of German, of mathematical
logic and of the shorthand system is allowed.  `/project/rocm-venv/bin/python` (with PIL) only to crop or enlarge
images of this folder and to write or check your answer files; keep crops in `work/`.

- `sheets/pNNN_rowsAA-BB.jpg`: the row images of a page, five to a sheet, each with its row number in red at the
  left.  A strip is cut generously: ink of the row above or below can intrude at its upper or lower edge; the row
  meant runs through the middle of the strip.  Rows follow one another as on the page: consecutive rows usually
  continue one another; some rows are headings, marginal notes, page numbers or formulas only.
- `rows/pNNN/rRR.jpg`: the same strips singly at full resolution, for a closer look.
- `gallery/`: outlines of known words from **other** pages of the same notes.  `gallery/index.json` maps a
  spelling (lower case) to up to four image files in that folder; 997 spellings.  This is your key to the
  hand: look up how this writer writes a word you expect, or a word with the same beginning or ending, and
  compare.  The outlines were cut out by machine and scaled to one height: compare shapes and proportions, not
  size.  A word that is not in the index only has no example.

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
1. Take a page sheet by sheet, in row order.  Read each row outline by outline.  The frequent short words
   (der, die, das, und, ist, in, von, zu, ein, nicht, wir, man, auch, so, dass ...) are worth learning first from
   the gallery: they are most of the outlines and they anchor the row.
2. Use the sense of the passage to choose among words the ink allows, never to write a word the ink does not
   show.  Count the outlines of a row: your reading should have a word for each, and no word without ink.
3. Where you cannot name an outline, write `⟨?⟩`, or better `⟨?:signs⟩` with the signs you can make out in
   order, as letters (for example `⟨?:b-n-d-n-t⟩` or `⟨?:ent-…-ung⟩`).  Where you can name it only with doubt,
   write the word and list it under `doubt`.
4. Go back over a page once it is read: later rows often settle earlier ones (a word that returns, a sentence
   that continues).

## Conventions
German in lower case, ss for ß; longhand words and numbers as written; punctuation only where a mark is
visible.  A formula or a run of symbols is written as one `¤` (do not transcribe formulas).  Ditto marks as `„`,
one per mark.  Struck-out ink is left out.  A row that is only a formula is `¤`; a row with no ink is `""`.

## Answer files `answers/pNNN.json`, one per page
```json
{"page": 3, "rows": {"00": {"reading": "... ⟨?:signs⟩ ...", "sure": 70, "doubt": ["word", "word"]}, "01": {"reading": "¤", "sure": 90}}}
```
`sure`: your certainty in per cent that the row is right as a whole (apart from the outlines you left open).
Every row on the sheets gets an entry.  Budget: about 110 tool calls for the whole folder; do not spend it all on
the first page.
