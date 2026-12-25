# When the short readers agree on an extra word

The [numbered-choice test](choice-plan.md) has completed 31 of 40
CPU requests. No choice output has been inspected. This is a separate
test of a possible improvement in accuracy on top of the full GPU text
reader. All prior aggregate scores on these pages are known. Freeze
both orders completely before generating, examining or scoring any
combination. The original choice test and its decision rule stand.

## Prediction and method

A one-word correction can be shared by two whole lines that differ
elsewhere. I predict at least one additional correct word on each of
the two panels, with fewer losses than letting just the original order
make these changes. Require a net saving of at least two errors on
**each** panel, at most one gross error added on each, and a net gain
on at least three distinct pages overall to consider further use.
This is development work on 1929/30. No transfer or reserved pages.

1. Reuse the four pilot pages at 2048 extra tokens and the real
   continuation arm on the 16 fold 0 pages. Use strict text with
   the existing formula punctuation handling. Compare the same 61
   rows of 420 tokens and 97 rows of 545 tokens as in the choice
   test. The expected strict totals are 66 and 188 errors.
2. On each eligible row, split on whitespace, keeping punctuation
   and formula markers. Align the optical first line separately to
   the strict line and to each of the two short choices. Use unit
   word insertion, deletion and substitution costs. For a position
   in the first reading require the very same diagonal pairing in
   **every** optimal alignment to that other line. A possible deletion
   or second possible partner rules the position out.
3. Consider only an alphabetic word unchanged in strict. Both short
   choices must align to it and agree on a different alphabetic word.
   Require unchanged, unambiguous immediate neighbours in all three
   alignments, contiguous with the candidate. A row edge must stay
   a row edge. Apply qualifying changes simultaneously to strict.
   Never add a position, delete one or revert an existing strict edit.
4. Report as controls the same local rule using forward only and
   reverse only. Also try the coarser rule that takes an entire short
   line if both orders give the same changed reading and strict
   retained the original line. Otherwise this control keeps strict.
   Show how many changes are eligible and scored, paired gains and
   losses and page coverage. Count any failed choice at its fallback
   as in the original comparison. Give no independence credit to
   two orders of the same model.

Use the same pinned CPU and GPU answers offline. This test adds
computation to the full correction and claims no token savings.
Record a new derived run and leave the underlying answers untouched.

[Implementation](shared_words.py) · [Synthetic checks](test_shared_words.py)

The alignment test uses forward and backward edit costs. A deletion
is possible whenever the costs on its two sides plus one equal the
optimum. Exclude such a position. Otherwise require exactly one
partner whose two costs and substitution cost equal the optimum.
Direct enumeration of all optimal paths agrees on all 3,969 pairs of
binary sequences up to length five.

After the [choice evaluation](choice-plan.md) finishes, retain its
JSON result alone in `$CHOICE/counts.json`. Check the prompt and answer
seals, then use offline replay for both parent experiments.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_shared_words test_choice test_choice_eval)
python -B "$D/shared_words.py" --packet "$PACKET" --choice "$CHOICE" \
    --data "$DATA" --pilot "$RUN" --later "$NEXT" --out "$PRIVATE/combined.json"
```

## Result

[Recorded counts](shared-counts.json). **Keep GPU strict unchanged.**
Of seven eligible substitutions from both orders, five could be
scored. The pilot gain and loss cancelled on the same page. One page
improved on fold 0. Neither panel met the required net saving. Even
the expected reduction in losses relative to forward alone did not
materialize.

| Panel and addition to strict | Changed rows / scored | Gross saved / added | Better / worse pages | Errors |
|---|---:|---:|---:|---:|
| Pilot, shared words | 3 / 3 | 1 / 1 | 0 / 0 | 66 |
| Pilot, forward | 3 / 3 | 1 / 1 | 0 / 0 | 66 |
| Pilot, reverse | 9 / 7 | 1 / 3 | 0 / 2 | 68 |
| Pilot, whole line | 4 / 4 | 1 / 2 | 0 / 1 | 67 |
| Fold 0, shared words | 4 / 2 | 1 / 0 | 1 / 0 | 187 |
| Fold 0, forward | 7 / 4 | 1 / 0 | 1 / 0 | 187 |
| Fold 0, reverse | 24 / 8 | 2 / 1 | 2 / 1 | 187 |
| Fold 0, whole line | 4 / 1 | 1 / 0 | 1 / 0 | 187 |

The unchanged totals were 66 and 188 errors. Each affected row in
these arms changed by one word edit. Offline replay reproduced the
derived reading file byte for byte and verified the parent counts.
