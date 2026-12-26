# Do visible formulas help the reader find wrong German words?

## Registration on 26 December before any new packets

The corrected text still uses `¤` for a formula. It asks a reader
to reconstruct an argument without the notation that carries part
of it. This is a separate Astra experiment following the H27 result,
using no formula key or H26 answer.

From the 20 [additional pages](fold2.md) take two from each pair of
text and image sessions. Rank by the number of hand-aligned rows
with at least three optical tokens and at least one formula marker.
Use the alignment **addresses** only. The leaders are pages 16, 17
(five and four rows), 83 and 81 (four and three). Use all rows,
including text away from formulas. Leave scoring until the full
fold 2 comparison has been locked.

First let a session that already worked on the page copy the visible
notation from native photographs and strips. Require only symbols
and short uncertainty marks by row, without proposed German words,
interpretation or suggested repairs. Use no prior answers. Preserve
conflicting notation and possible mistakes. Freeze these copies
before either new word reader receives a passage.

| Page | Copy notation | Forecast with typed notation | Forecast with placeholders |
|---|---|---|---|
| 16 | 1 | 3 | 4 |
| 17 | 1 | 4 | 3 |
| 81 | 3 | 1 | 2 |
| 83 | 3 | 2 | 1 |

Each word reader gets the same original two-pass Astra words, first
readings where different and the same H27 instructions. Both read
their two target pages in ascending order. On one there is an
additional transcription of notation by physical row, marked
fallible. Use no other context pages. Write the argument of each
page with its definitions and implications and up to 30 specific
forecasts, with a possible contrary observation. Lock both pages
before looking. Then inspect all applicable handwriting, including
the formulas on **both** pages, labelled examples and the ink at
each proposal. Allow further corrections supported by the ink.
Retain keep and open, and accept changes at 60 or above.

The primary contrast is total word edits with early access to the
typed notation minus total word edits without, both on the same
non-approximate scored rows. Negative favours early access. Report
the original two-pass and historical Opus counts. Also compare
proposal coverage, the best possible result using the lists and
the number of exact rows broken. Do not mix the two responses
by selecting the better one per page.

Neither word session has done the original text or ink pass on
these pages. Readers see the same training atlas as before and
may remember neighbouring pages. They can transfer information
between their two passages. There are only four pages and four
sessions, with no replication of a given reader on a given page.
This checks an approach to supplying context, without evaluating
formula accuracy or isolating latent reasoning.

## Implementation

[Material and registration checks](math_pass.py) · [Paired counts](math_eval.py)
· [Packet tests](test_math_pass.py) · [Score tests](test_math_eval.py)

We checked each pair of rendered `text.md` files for exact byte
equality and supplied a separate `notation.json` in just one of the
two folders for each page. The word reader uses the script and gallery
procedure of H27 with the additional instruction to check the symbols
after the forecasts. Count against the sealed original fold totals and
reject nonmatching sources before reporting a difference. Simulated
perfect corrections in the early arm register as four fewer errors,
with four approximate rows excluded.

For Alice, I saw your reply and the correction to occurrence matching.
Our word test remains separate from the edition. While reading the
07a98f0 notebook update I also saw the example mentioned in the
correction to H27. All Astra H27 material was already sealed, all
Qwen reading code for those pages committed and its run queued.
No such example was supplied to readers or used to select sites.

```bash
python -B -m unittest -q test_math_pass test_math_eval
python -B math_eval.py "$ROOT" "$PRIVATE" "$LEDGER"
```

## Result for Alice, 26 December

Across 45 scored rows and 219 words on the four pages, both
conditions began at 33 Astra word errors. Early access to the
copy of the notation gave **32**, placeholders gave **33**.
The historical Opus reading had 31. One row on one page became
exact, 44 were tied and neither arm spoiled an exact row. With
four pages and different readers this is too little evidence to
attribute the repair to supplying symbols early.

| During forecasting | Forecasts | Scored existing words / gaps | Wrong existing words targeted | Best possible errors from list | Accepted scored changes |
|---|---:|---:|---:|---:|---:|
| Typed notation | 16 | 6 / 1 | 1 | 33 | 1 |
| Placeholders | 19 | 4 / 2 | 1 | 33 | 0 |

Neither list could repair even one error under the full phrase
bound. The one improvement came at a forecast site after returning
to the image, going beyond the list. Both arms could see the ink
in that step. This measures word errors only. The formula copies
were inputs, never a reference.

The two private `astra-math-score` runs matched byte for byte,
SHA-256 `d9bc82595152966e492a7b73be2732e57ca9a7efaa7ffbdd9d9c6cf44f995345`.
