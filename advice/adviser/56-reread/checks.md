# Does the ink evidence support a confirmation?

26 December. The pilot reply files put the final reading before
the checks in all 212 responses by row. Qwen supplied 300
confirmed, 43 unsure and 15 corrected checks. There were no
reversions. This order follows the response schema. It does
not reveal the order of the model's internal deliberation.

## Diagnostic registered before checking agreement

Replay the Qwen pilot and then, after the primary comparison,
the full three development folds. Verify identities, per-page
word scores and the order in the original response files. Never
expose a reference or a past answer to a new reader.

1. For a confirmed or unsure check, look for its named span
   in the strict reading, which was the image reader's starting
   text. Use [the same lexical extraction](recovered.md). Set
   aside spans without letters, absent spans and ambiguous
   locations. Count each check once. Overlap is possible.
2. On each minimum edit alignment of lexical tokens with the
   reference, count exact hits among the named positions. Find
   the smallest and largest such count. If even the largest
   misses a word, call the check contradicted. If the smallest
   includes all of them, call it supported at the word level.
   Keep the rest ambiguous. Report confirmed checks with
   stated certainty at least 90 separately. The test ignores
   punctuation, formulas and insertions between matched words.
   Agreement cannot prove a particular shape was seen.
3. Group scored rows by whether there was a correction, any
   uncertainty, only confirmations, no checks, or no usable
   image answer, in that priority order. Compare strict and
   final errors and count bad rows and remaining errors that
   would be missed by revisiting only uncertain or edited rows.
   Verify the overall word errors against the primary score.

Use only aggregate counts for deciding whether to test an
evidence-first answer format. Do not select particular rows
for revision based on the key. Neither a confidence threshold
nor a check changes any reading here.

## Twelve-page result

Both runs of [the counter](checks.py) agree, including every
primary page score. [Synthetic tests](test_checks.py) include
exhaustive enumeration of alignments of pairs of short strings.
Use `python -B checks.py "$ROOT" "$BASE/r56" "$BASE/provenance" pilot`
at eccc328. Substitute `complete` for the full three folds after
the main comparison. The index names are `checks12-words` and
`checks75-words`.

| Verdict on scored rows | Total | Unique lexical spans | Supported | Contradicted | Ambiguous alignment |
|---|---:|---:|---:|---:|---:|
| Confirmed | 177 | 171 | 121 | 50 | 0 |
| Of those, certainty ≥90 | 32 | 29 | 27 | 2 | 0 |
| Unsure | 24 | 19 | 4 | 15 | 0 |

Six confirmations could not be located uniquely, two nonlexical,
one absent and three repeated. Five unsure checks were nonlexical.
A span can be right in a line with other errors.

| Row category | Rows | Words | Strict errors | Ink errors | Rows still wrong |
|---|---:|---:|---:|---:|---:|
| Correction or reversion proposed | 5 | 42 | 9 | 4 | 1 |
| Some uncertainty | 23 | 144 | 47 | 47 | 22 |
| Confirmations only | 93 | 529 | 132 | 133 | 66 |
| No usable image answer | 25 | 28 | 2 | 2 | 1 |

All 73 requests succeeded. The 25 rows without an answer were
outside the image targets. There were no rows with an empty
check list among the scored image replies. Doubt identifies
real difficulty, with errors on 22 of 23 rows. Yet revisiting
only uncertainty and proposals would miss 135 of 186 errors
(72.6%). The 50 contradictions concern the specific wording
Qwen explicitly confirmed, even allowing alignment ties.

Two rows changed despite having confirmations only. Rejecting
those changes would have saved one error on the pilot. As a
prospective test on the other 63 pages, retain the strict text
unless the image response contains a corrected or reverted
verdict. Count savings and losses, including changes in exact
rows, on those pages separately. Keep the primary results
unchanged. An explicit verdict is only a minimum requirement
in this diagnostic. It need not explain every edit.

In particular, ask the next reader for evidence before the
final transcription. Test the order separately from any change
to images, wording, example selection or reasoning budget.

The [verdict test](verdict.py) at aa2784f takes the same three
paths without a mode. Run after checks75-words. The reader
index records the separate scores together as verdict63-words.
The new [response order comparison](evidence.md) uses fresh
generations and leaves this retrospective test unchanged.
