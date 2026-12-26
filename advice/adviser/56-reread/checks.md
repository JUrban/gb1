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
