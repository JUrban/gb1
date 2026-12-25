# Which word is this outline?  (judge's brief)

You are checking single words in handwritten lecture notes on logic and the foundations of mathematics (German,
about 1930), written by one writer in Gabelsberger shorthand.  Two readers have read the notes independently of
each other.  This folder holds places where their readings differ.  For each place you decide **from the ink** which
of the two words the outline is, if either.  Nobody has told you which reader is the better one, and in this packet
neither is.

**You are not given the sentence.**  You see one outline, cut out of its row, and nothing of what stands around it.
There is no context to go by, and the two candidates may be words of quite different kinds: only the shape can
decide.

## Your folder

* `items.tsv`: one line per place: its number and the two candidate words A and B (lower case, ss for ß).
* `items/NN.png`: the sheet of place NN.  Top: THE OUTLINE, framed and enlarged, cut out of its row with the whole
  height of the row, so that you see how high it stands.  The cut was placed by a machine: it can be a little too
  wide (then a stroke of a neighbouring outline shows at an edge) or too narrow (then the outline is clipped), and
  now and then it misses the outline.  Below: for A and for B a few outlines **of the same writer from other
  pages**, each labelled with the word it shows: the candidate word itself where the writer has it elsewhere,
  otherwise words that begin or end like it (then only the shared part is evidence).  These crops are blurred, a
  few are clipped or carry a piece of a neighbouring word, and now and then a label is wrong.  A candidate without
  crops is neither better nor worse for that.

Open nothing outside this folder.  No network, no other programs than what you need to look at the sheets, no
helpers of your own (no sub-agents).  Never leave a command waiting for input; never end a command with a bare
`cat` or an unclosed here-document.

## How to work

1. Look at the framed outline: its strokes, loops and hooks, how long it is, how high it stands in the row, what is
   thick and what is thin.
2. Compare it with the labelled outlines under A and under B, and with what the rules of the script (below) make
   you expect for each word.
3. Decide by the shape alone.  Do not prefer a word because it is the commoner or the more learned one.

To save time, open the sheets five at a time in one step, then answer those five.

## Your answer

Write `answers.tsv` in this folder, tab-separated, one line per place, no header:

    NN<TAB>choice<TAB>certainty<TAB>own reading<TAB>what you saw

* `choice` is one of
  * `A` or `B`: this word is what the ink shows;
  * `same`: the two words differ only in an ending (or an umlaut) and the ink does not show which;
  * `neither`: the ink shows another word (give it under "own reading" if you can read it);
  * `lost`: the cut shows no whole outline, or the ink is illegible.
* `certainty` 0-100: a whole number, your probability that the choice is right.
* `what you saw`: one sentence naming the strokes that decided.

Answer every place.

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
* **This writer hardly shades.** Measured on his words, `a` is not visibly thicker than `e` or `i`. Do not reject a candidate with `a` because no stroke is thick; the printed dictionary does shade.
* The same word in his hand varies by about 20 % in height, width and proportions, and 6 degrees in slant.

**Endings, prefixes, compounds**

* The stem of a longer word usually looks like the base word: inflected forms, and words in -ig, -lich, -er, -isch, -ung, -keit, -bar, -haft, -los, start with the outline of the stem. So a reference with the same beginning is useful evidence, and the rest of the outline must then account for the ending.
* Suffixes have fixed signs. -ung is a `u` lengthened down to the lower line and fuses with some preceding consonants; -heit is an `h` lengthened to the left, running back under the stem; -bar is a strengthened "wr".
* Compounds: the parts are written as they are alone, closely joined or now and then set apart. The second part starts at the height where the first ends, so it can look shifted.
* Prefixes un-, ge-, an- mostly leave the stem unchanged. With ver-, be-, zu- it changes more. er-, her-, ver-, vor- move up or down to where the stem begins.
* **Inflection endings may be left out** where no confusion follows. The right word can therefore have an ending that is not on the paper; grammar must then decide.
* A change of the stem vowel changes the outline; an ending can be fused with the last consonant. Frequent words can be abbreviated to one or two signs, and their letters then have no ink of their own.

