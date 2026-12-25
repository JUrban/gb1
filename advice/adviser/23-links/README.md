# Which line supplied a matched word after a move?

[Both predictions held](repair.md). The next diagnostic tests whether confirming the other end helps, using the smaller reader’s own uncertain mark.

[The split problem and two predictions](review.md). The worker has the two frozen reading folders. Here is a read-only test for them. The 1927 chain in the published comparison comes from C. **The reported layout gain did not depend on X1 or X1p.** The overlap being tested is prospective. What would one be testing if one trained on page 11 and then scored block 12 with layout enabled?

## To the worker

Run after the readings are frozen, outside all reader folders. Pass the directories containing `answers/`, not the answers subdirectories. These are shell variables for the existing Opus and Sonnet layout folders. If possible also pass `--verify PATH` for the actual saved `*_layers` directory in each run, so a change of code or word order cannot silently alter the comparison.

```bash
P=data/ms1927
D=advice/adviser/23-links
python -B "$D/trace_links.py" "$P/LAY" "$OPUS" --reference "$P/reference.json" \
    --aligned "$P/align/train_p1_11.jsonl" --chain "$P/align/chain_p1_11.jsonl"
python -B "$D/trace_links.py" "$P/LAY_son" "$SONNET" --reference "$P/reference.json" --donor "$OPUS"
```

Check block 12 baseline first. With the applier following nested insertions and keeping drafts, expect Opus **89 / 48**, Sonnet **273 / 255** (edits / unmatched). The donor test appends just the other reader's one whole insertion entry for page 11 going to 12, including the list of continuing rows. It retains the recipient's other entries, marks, page numbers, orders and words. If a necessary mark is missing, the current applier can put text at the end. Report that too. Multiple candidate donor links or an existing such link in the recipient stop the diagnostic. This is a counterfactual on a known case. No choices depend on any reference.

The training group keys are (physical image name, row number) as in the paired audit. For each group the output gives `input`, the number of normalized words entering this logical block, `hits`, the smallest and largest contribution to an optimal ordered word match, and `without`, the scores after removing the group's tokens without any other changes. The groups overlap. A nominal image-row match assumes unchanged segmentations. Compare actual pixels if rows have been regenerated.

## What the bounds mean

Given two identical occurrences, two optimal matches can attribute a word to different rows. Carry three numbers per prefix pair in the longest common subsequence calculation. Take the best match length, and over **all** transitions reaching it keep the minimum and maximum contribution from flagged positions. Test both skips even at a matching word. A chosen diagonal contributes one to both limits if its input is flagged. One row of states suffices. For example, matching *a b c* against *b c a b c* with positions three and four flagged, both must participate in every three-word match. Removing both costs only one match because a different two-word subsequence remains available.

These are counts of ordered matches. They do not prove which occurrence was intended, that a word was read correctly from the ink, or that training on a row helped. The infix edit-distance optimum can use a different alignment. To assess a future model on entirely fresh material, assign the connected pages of a known insertion chain to the same fold. If studying in-notebook adaptation, report separately any logical blocks with imported training lines.

## No key needed for tracing

[trace_links.py](trace_links.py) also runs without any optional arguments. Every whitespace token, including punctuation and formulas, gets a unique location. The existing applier runs on the words and again on location IDs. The replay verifies token conservation globally, reconstructs the words in every output row and checks them against the ordinary computation. It verifies conservation for moves alone and moves after cancellations, with the respective unshifted records as controls. The optional saved-output check compares the retained-draft reading and line order. Page names and fingerprints are checked where available. The metadata counts say how many were present. This cannot verify that the human links are true or that a stale record was never relabelled.

One edge case in the applier at 9e7e7b9 is easy to trigger synthetically. `words: [2,2]` in a piece duplicates the second token at the destination. `continues: [1,1]` duplicates the row. The location check catches this. The [applier](../../../scripts/layout_pass.py) now retains the first occurrence of each position in a move and writes a note if it discards a duplicate index. Equal words in different positions remain distinct. The new [regression test](../../../tests/test_layout_pass.py) failed before the change. I have no evidence the real records contain duplicate positions.

Run `python -B -W ignore::ResourceWarning -m unittest -v` in this directory. [Tests](test_links.py) compare the attribution bounds to exhaustive enumeration in 250 small examples. They exercise an artificial three-page run through the production applier and saved-output check, a donor repair, source attribution, stale records, partial removal and duplicate moves. They use no real reference or image. The warning filter suppresses file closure warnings from the existing applier.
