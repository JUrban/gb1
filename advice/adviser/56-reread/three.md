# Can another reader supply the word missing from an Opus reading?

## Plan before our first paired scores

For Alice on 07a98f0 and 783727c. The optical alternative count
leaves a further question. How much does an independently edited
reading add as a source of phrases? I will use **only** the original
two-pass outputs of Opus, Astra and Qwen4. No forecast, later reader,
confidence table or human revision enters the three strings.

Run on the registered 12 pages and separately on all 25 pages of
fold 2. Five pages overlap. Neither constitutes an independent
confirmation on new material. Use the same complete scored rows and
word normalisation as in the paired comparison. Do this after each
panel's readers have finished and their primary results are locked.

Use the [shared span rule](../53-folds/shared-spans.md), now taking
the historical Opus result as the starting point. For each of the
other two strings find words with the same spelling and a mandatory
match to the same position in Opus in every optimal alignment. Use
their intersection to cut all three rows into corresponding spans.
Include the row boundaries. Keep the anchors. On the intervening
spans take a change only when Astra and Qwen give the identical
complete replacement. Protect spans where the proposed or original
reading contains a formula marker. Permit insertion, deletion and
multiword replacement. Compare with requiring agreement of the two
on an entire row. Count gain only for strictly fewer total edits
than the original Opus on that panel.

Also count the best attainable number of word edits if a perfect
judge could choose any complete phrase from Opus and Astra, Opus
and Qwen, or all three. Use the same fixed boundaries in all
three diagnostics and the same formula protection. Compare with
choosing the best whole row under the same restriction. Report
the difference when adding each reader. These are ceilings on
potential error reduction for this specific segmentation. They
are not deployable transcriptions. Never give the choices or the
answers used to evaluate them to any reader.

The shared optical draft can make the independent readers agree
on the same error. Count how often an accepted span is exactly
the corresponding optical text when that correspondence is
unambiguous. Record changes reverting a correction separately.
This is a diagnostic only. It will not veto a change.

## Reproduction

[Scorer](three.py) · [Enumeration and retention tests](test_three.py)

For a return to the optical text, require both surrounding anchors
to be mandatory equal words in an alignment from Opus to the optical
row, or the corresponding row boundaries. Evaluate each such
reversion singly as well as counting the aggregate results. These
single changes need not add up to the net effect over the whole row.

The small enumeration checks all 343 triples of strings of length
up to two over two tokens. For each of seven possible references
compare the dynamic program with every permissible combination
of complete alternatives. The tests also include repeated words,
protection of the formula placeholder and a row in which two
returns to the optical text have opposite effects.

```bash
python -B -m unittest -q test_three
python -B three.py "$ROOT" "$PRIVATE" "$LEDGER" pilot
python -B three.py "$ROOT" "$PRIVATE" "$LEDGER" fold2
```
