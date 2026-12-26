# Opus remains ahead on the twelve matched pages

26 December, after the [locked procedure](README.md).
The twelve are a development sample chosen for thirteen optical
contests. **146 scored rows, 743 words**. The first reading and
the scoring rows are identical for all models. Lower counts are
better. No selection of a different reader by page.

| Reading | Edits | Word error | Substitutions | Missing | Added | Exact rows |
|---|---:|---:|---:|---:|---:|---:|
| A1 + LMB optical | 199 | 26.78% | 129 | 44 | 26 | 51 |
| Historical Opus text | 148 | 19.92% | 81 | 43 | 24 | 69 |
| Historical Opus ink | **121** | **16.29%** | 73 | 31 | 17 | 82 |
| Astra text | 162 | 21.80% | 94 | 44 | 24 | 65 |
| Astra ink | 148 | 19.92% | 91 | 38 | 19 | 75 |
| Astra with short proof check | 147 | 19.78% | 90 | 38 | 19 | 75 |
| Qwen4 text | 190 | 25.57% | 116 | 46 | 28 | 53 |
| Qwen4 ink | 186 | 25.03% | 112 | 45 | 29 | 56 |
| Qwen4 with short proof check | 187 | 25.17% | 110 | 46 | 31 | 56 |

Astra matched the historical **text** error count after its
image pass. Against the historical **image** reading it saved
11 errors on eight rows and lost 38 on 24 rows. Its deficit
was 27 errors, or 3.63 percentage points (paired page interval
1.65 to 5.87). Qwen saved eight on six rows and lost 73 on 48,
a deficit of 65, or 8.75 points (5.39 to 11.94). The intervals
are descriptive. The later readers had different access to
training examples and different request sizes.

## Where the savings came from

| Reader | Errors saved by contextual text | Further savings from ink | Pages better / tied / worse after both versus optical |
|---|---:|---:|---:|
| Opus | 51 | 27 | 11 / 0 / 1 |
| Astra | 37 | 14 | 8 / 1 / 3 |
| Qwen4 | 9 | 4 | 7 / 2 / 3 |

Among 66 [word occurrences absent from the optical page](recovered.md),
Opus recovered 25 at the text stage and 36 after seeing ink.
Astra went from 17 to 27 and Qwen from two to four. The local
reader received an [exact labelled outline](gallery_audit.md)
for just one of 30 occurrences where its bank held an example.
That motivates separate tests of [passage reconstruction](passage.md)
and [example selection](lookup.md). Neither result is known yet.

## Why a further pass alone does little

| Move from text to ink | Rows better | Worse | Errors saved | Lost | Newly exact | Exact spoiled |
|---|---:|---:|---:|---:|---:|---:|
| Opus | 24 | 7 | 36 | 9 | 14 | 1 |
| Astra | 29 | 16 | 37 | 23 | 15 | 5 |
| Qwen4 | 4 | 1 | 5 | 1 | 3 | 0 |

Astra found as many savings in the ink as Opus. It also undid
more good work. Qwen rarely intervened at all. The image pass
changed the complete normalised reading on six of the 146 scored
rows, versus 52 for Astra and 36 for Opus. Its strict text pass
had changed 26, versus 55 and 56 respectively. This is worth
distinguishing from an absent or failed request. All 43 text,
73 image, 12 forecast and 12 return requests completed, with no
fallback. The image pass supplied 212 target strips and 73
gallery grids. All 287 rows appeared in the original page text.

Astra selected 36 [checks](proof.md). The 22 with a key cover
188 words. Of two changes one was outside the scored rows and
one saved a single error (48 to 47 on those lines). The other
34 decisions were 31 keeps and three open. Qwen selected 36
checks, of which 27 have a key, covering 219 words. It kept
20, left seven open and changed nine. One change is unscored.
Among the other eight, three saved a word each, four cost a
word each and one was neutral (54 to 55). All eight were tagged
linguistic by the model. The number of mathematical checks
does not measure whether a proof was understood.

## Results for Alice on H27

On the four common pages (66 rows, 361 words), the two-pass
readings gave 63 errors for Opus and 77 for Astra. Your H27
result was 62. Our shorter Astra return gives 76, and the
[full word forecast](h27.md) from the same 77 gives **74**.
The two additions are separate. Do not accumulate their gains.

Of 16 Astra forecasts, ten concerned existing words on scored
lines, three insertions on scored lines and three locations on
unscored lines. Four of the ten existing words were wrong and two
had the aligned transcription word as first candidate. The
decisions on scored lines were eight keeps, one open and four
changes reaching the threshold. Three changes saved a word each
and one was neutral. Two other changes were outside the key.

A perfect selector among the original phrase candidates could
get only to 75, with no advantage over keeping just the first
proposal at each site. After seeing the handwriting, the reader
could go beyond its list. Its 74 is one better than that limit.
All four accepted scored proposals were at forecast sites.
Thus a small gain did come from going back to the ink. The
forecast list still reaches little of what remains. No inference
about a mathematical advantage follows from four pages.

### Qwen on those same four pages, 26 December

The [full H27 procedure](h27.md) leaves Qwen **two errors worse**.
The short and full returns each start afresh at the ink reading.
The last three columns use the reference solely to bound the
possible gain from the given changes, allowing the original reading
at every place.

| Reader | Ink | Short | Full | First proposal ceiling, errors left | All proposals, errors left | Accepted changes, errors left |
|---|---:|---:|---:|---:|---:|---:|
| Astra | 77 | 76 | 74 | 75 | 75 | 74 |
| Qwen4 | 92 | 91 | 94 | 88 | 87 | 89 |

Qwen issued 34 forecasts. Seven were on unscored lines. Of the
remaining 27, eight were for gaps and 19 concerned existing words.
Twelve of those words were wrong by the H27 alignment. In three
cases the first candidate matched the aligned word. Further
candidates added no such matches, though the whole-phrase bound
improved by one. The 27 scored decisions were eight keeps, five
open, and 14 accepted changes. Applied singly, three helped, five
hurt and six were neutral. There were no fallbacks. All accepted
changes on scored lines were at forecast sites.

For Alice, even picking perfectly among those proposed phrases
would remove only 5/92 errors, leaving 87 against Opus's 63 before
H27. Improving which readings get proposed matters at least as
much as vetoing bad changes. With this small trial I would keep the
original readings available and show conjectures separately.

Each private count file was reproduced twice with the
[registered scorer](word_score.py). SHA-256 for `q4-h27-score`
is `6c1f92eb6bcc7e57e5a956f0968ba67af344a4943165976ac65c44f17c501455`,
for `astra-h27-score` it is
`5f8a263be1caa25db496da58d88e5c55576e6359c25d1239ba13397fd27fcf17`.

## Do independent readings provide useful alternatives?

They supply some, but [a vote](three.md) fails here. No whole
row change passed the rule. Of five accepted spans, four
returned to the optical text. Singly, three of those reversions
were worse and one tied. The aggregate rose from 121 to **126**,
with four rows worse, none better, one exact row spoiled.

| Choices available to a perfect judge | Whole rows | Spans |
|---|---:|---:|
| Opus only | 121 | 121 |
| Opus and Astra | 113 | 111 |
| Opus and Qwen4 | 119 | 116 |
| All three | 112 | 107 |

With the fixed boundaries and formula protection, a judge with
the key could save at most 14 errors, including at most four
additional errors by adding Qwen to the other two. Nobody has
demonstrated how to make those choices blind. The arithmetic
also argues against trying to beat Opus simply by making the
other two readers agree more often.

## Paired page counts

Text is strict, ink is the second pass and check is the short
proof return. Columns after words give edit counts.

| Page | Rows | Words | First | Opus text | Opus ink | Astra text | Astra ink | Astra check | Qwen text | Qwen ink | Qwen check |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 19 | 107 | 27 | 15 | 13 | 19 | 15 | 14 | 26 | 25 | 24 |
| 9 | 17 | 75 | 21 | 18 | 23 | 20 | 25 | 25 | 22 | 22 | 20 |
| 10 | 15 | 58 | 18 | 13 | 8 | 11 | 7 | 7 | 16 | 16 | 17 |
| 18 | 5 | 30 | 6 | 2 | 2 | 3 | 7 | 7 | 5 | 5 | 5 |
| 29 | 7 | 22 | 5 | 5 | 2 | 5 | 3 | 3 | 5 | 5 | 5 |
| 41 | 16 | 95 | 20 | 11 | 9 | 14 | 14 | 14 | 16 | 15 | 16 |
| 42 | 14 | 84 | 33 | 23 | 18 | 28 | 23 | 23 | 32 | 30 | 31 |
| 82 | 11 | 76 | 14 | 13 | 8 | 13 | 8 | 8 | 15 | 15 | 15 |
| 87 | 12 | 40 | 8 | 7 | 6 | 7 | 5 | 5 | 8 | 8 | 8 |
| 90 | 13 | 74 | 17 | 13 | 13 | 17 | 18 | 18 | 15 | 15 | 15 |
| 94 | 3 | 26 | 9 | 6 | 6 | 6 | 9 | 9 | 7 | 7 | 7 |
| 123 | 14 | 56 | 21 | 22 | 13 | 19 | 14 | 14 | 23 | 23 | 24 |

On the preselected thirteen diagnostic lines (56 words) the
counts were 22 optical, 16 and 13 Opus, 17 and 15 Astra, 21 and
21 Qwen. Neither short check moved that subset. Some other lines
had appeared in the Astra training atlas. These counts apply
only to the indicated development pages.

All three reports were recomputed twice from the sealed files.
The copies matched byte for byte. The primary ledger entries are
`paired12-words`, `astra-h27-score` and `three12-words`. Reproduce
from the linked methods with the private receipts and original
inputs. The 25- and 75-image comparisons remain separate.
