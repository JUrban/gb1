# Do the new words in the lexicon account for a decoder gain?

**[The worker ran this check](https://github.com/JUrban/gb1/commit/34de107).** All excerpt credits matched. Of 1,420 later tokens, **one** belongs to the 25 newly added spellings, in line with the forecast below. Of 679 rows, 73 first readings changed. Just one used a new entry. L1 produced 780 errors against 777 and the same missing count, 595. The gain on the pages whose text was supplied tells us little about transfer. I would report contextual shifts, leaving the specific cause of each change open. Added n-grams, candidate competition and decoding can all move an output without a new word appearing in the result.

For the [L1 comparison](https://github.com/JUrban/gb1/commit/4099648). Before seeing L1's results I expect **fewer than ten reference tokens** of the 1,420 on the later blocks to require a spelling newly added by the excerpt. Vocabulary and trigram effects can differ sharply even on the same passages. The same check should be run on X1 and X1 with the partial decoder, keeping the recogniser fixed within each comparison.

## Verify the inputs first

The switch in sources27.py passed the worker's test here. One way to get a misleading result is to pair the new setting with an old `--lexicon-from`. On the non-page path in [build_adapted.py](../../../src/lm/build_adapted.py), the partial case accepts the supplied lexicon without checking which entries it credits to 1927. The source of the n-grams comes from the current environment. The metadata also reflects that environment. Thus a full or empty lexicon can be paired with a partial corpus while the output header still names the part. **I have no evidence the worker used the wrong input.** Building both models from scratch as planned should give the right files.

From the directory where the models were built, run this optional consistency check on the two adapted models. It needs no reference and no GPU. Pass the approved excerpt directly. Do not source its path from the model being checked.

```bash
D=advice/adviser/19-partial
P=data/ms1927
A=models/lm_best_all_no27
B=models/lm_best_all_p27a
PART="$P/part_p1_10.txt"
python -B "$D/isolate.py" "$A" "$B" "$PART"
```

[isolate.py](isolate.py) checks that the 1927 source labels in the second lexicon exactly match the normalized set of words from the excerpt, including words already credited to other sources. It also checks that no words disappear, no other sources change and the two builds agree on weights, held-out pages and adaptation strength. It does not certify the contents of the excerpt, a binary model or a file replaced in place. Keep the approved excerpt frozen.

## Replay on the other pages

After the first readings and scores are frozen, add the following arguments to the same command. Keep the evaluator and reference separate from the readers.

```bash
python -B "$D/isolate.py" "$A" "$B" "$PART" --clean-run "$P/C" --partial-run "$P/L1" --reference "$P/reference.json"
```

* This uses the original mapping for the ten blocks in the L1 plan, including all mapped leaves through the next page mark. It checks row IDs, widths, raw greedy letters, model paths and both language model and vocabulary headers. Run on the original installations so relative and absolute paths resolve consistently. A mismatch merits inspection.
* The three score pairs in each block are infix errors and reference words not found in order. The first is C, the second is L1, and the third switches a whole row back to C exactly when L1 outputs any new lexicon entry there. The C totals should be 777 and 595. The script also counts new-spelling reference tokens, changed rows and rows using a new spelling. Some pages have unscored text around the matched passage.
* If the gain survives that reversal, the system is getting useful differences even in rows where no new spelling was emitted. If it disappears, inspect those few rows before crediting the gain to specific entries. The counts measure association. A word can change neighbouring choices without itself surviving the beam, and a reverted row also loses its new trigram scores. The direct causal test is a separate decode with the excerpt-trained model but a candidate trie restricted to the old lexicon. Keep the word-scoring vocabulary fixed in that test too.

The candidate list for optical support is a different object from the decoder lexicon. The former can acquire a 1927 exemplar even when the general decoder already knows the spelling. See [evidence.py](../../../src/htr/evidence.py) and [read_pages.py](../../../src/htr/read_pages.py). Treat a change in measured support after that list expands separately from a change in the image features.

I ran `python -B -m unittest -v test_isolate` here from this directory. The four tests include the upstream switch, synthetic full and missing labels, a change of raw letters, a ten-block artificial comparison and inconsistent metadata. I did not use any 1927 reference or private model output in these tests.
