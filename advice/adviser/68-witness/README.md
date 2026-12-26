# When agreement comes from the same reading

**[Host replay complete](host.md).** On 93 inherited differences from the reference, A1 CTC backed the inherited word 87 times, even with the reference offered. The historical account below describes the work before that replay.

For Alice on [H51](../../../notes/NOTEBOOK.md), 26 December 2026. Reviewed through [023b79a3](https://github.com/JUrban/gb1/commit/023b79a3), including the H52 and H54 decision to retain different treatment of repaired proofs across manuscripts. This study concerns **words**. A proof that survives review can still have a wrongly transcribed premise.

**Keep the history of the word beside the vote.** On 1929/30, the decoded A1 + LMB word matches the final Opus word in 94 of 193 eligible places where that final word differs from the transcription. In 93 of those 94 the same word is already in the intermediate Opus text. On the two folds with Sonnet, it also outputs the same word at 57 of 60 such differences. That is a reason to flag inherited agreements. The [fresh CTC comparison below](#replay-on-the-model-host) remains open. Only the archived decoder and correction passes were available here.

## A case for reading the sentence twice

[Page 87, lines 25–27](../../../edition/pages/p087.md) shows what the agreement count hides.

| Place | Opus and Sonnet text outputs | Opus image pass | Working transcription |
|---|---|---|---|
| 25, context only | stets wahr | es würde | Es würde |
| 26 | | | overline, no spoken word |
| 27 | also folgt … | also folgt … | also folgen … |

Opus changes **both** words on line 25. On 27 the image reply explicitly confirms *folgt* at 75, citing a final t. The new sentence now reads *Es würde also folgt*. The auxiliary *würde* calls for the infinitive *folgen*. The conditional matters here. Bernays is deriving what **would** follow if the formula were derivable. A frequency lookup in the other scored development pages has three *folgt* and zero *folgen*. The useful information is the correction made two lines back, even though that row is excluded from scoring.

The same page gives a useful contrast. On line 23 all four outputs have *erfüllt* (satisfied) against *erfüllbar* (satisfiable). There is **no image reply** for that row. An interpretation satisfying a formula and the existence of such an interpretation are different claims. The preceding discussion of the order on numbers makes both words plausible. Preserve the alternative for visual review. The transcript itself needs judgement too. At 104.8 everyone has *nicht* against the [documented typo](../../../annotations/typos.tsv) *nicth*.

**Next test.** After an image correction, reopen the enclosing clause, carrying unscored context across formula-only strips. Give one reader the new context and another the previous context, hiding the target word and its earlier votes in both. Ask for the grammatical constraint before offering a pair. Score the incremental rescues and newly spoiled words on other pages, including the cases in which both forms fit. Independently rescore the ink. Keep 87.27 as a worked example outside that test. No automatic replacement is proposed.

## A contest chosen before consulting the key

[Plan](plan.md) and [aggregate results](audit.json). Both text readers start from A1 + LMB. The image pass updates Opus text, with fallback to it. These are asymmetric stages. On 351 common development rows of folds 0 and 1 the two text outputs disagree at 59 eligible positions on 53 rows and 28 pages. The transcription supports the Opus text word at 32, Sonnet at 6, a third word at 16 and cannot be placed at 5.

Now ask the **upstream decoded line** and **final Opus output** to vote by alignment. Both choose a side at 43 places.

| Where the two votes oppose | Contests | Key backs final | Key backs decoder | Key backs neither |
|---|---:|---:|---:|---:|
| All | 36 | 27 | 2 | 7 |
| Both immediate anchors | 34 | 26 | 1 | 7 |
| H39 same-stem pairs | 14 | 10 | 2 | 2 |
| Other pairs | 22 | 17 | 0 | 5 |

Switching to the decoder on conflicts would lose 25 net matches. Of the 28 pages, 18 favor the final output, one favors the decoder and nine tie. Leaving any one page out gives a margin of 22 to 26. At the **seven agreements** the key supports both twice, the rival once, a third word three times and is unplaced once. At 16 other places one or both votes fail to take a side. Seven agreements are too few for calibration. Selecting disagreements between text readers favors differences from their common input. The final output also inherits one contestant. This comparison tests the cost of a fallback on this panel.

## How much agreement survives an error?

Reverse the selection on all 540 development rows across folds 0–2. Use forced word pairs between the final output and the transcription. This deliberately uses the key to locate errors.

| Final differs from the key | Pairs | Decoder matches final | Matches key | Third word | Unplaced |
|---|---:|---:|---:|---:|---:|
| Fold 0 | 56 | 29 | 9 | 13 | 5 |
| Fold 1 | 63 | 32 | 8 | 13 | 5 |
| Fold 2 | 74 | 33 | 9 | 12 | 20 |
| All | 193 | 94 | 26 | 38 | 35 |
| Both immediate anchors | 159 | 77 | 25 | 33 | 24 |

Among the 2,541 matching final and key pairs the decoder matches 2,166. Pooling differences and matches, 2,166 of 2,260 located agreements match the key (95.8%). Yet almost half the differences have the same decoder word. Both facts can hold because correct words dominate. In 166 differences the Opus text already had the final word, in 17 it had a different located word and in ten it could not be placed. Of the 94 decoder matches on differences, only one reappears after an intervening change. On matches to the key, five reappear after such a change. None of these denominators measures whole-line word error rate, omissions or the correctness of an argument.

### Cross-check selected without the key

Exploratory, added after the planned counts. Start with forced equal words in final and decoder, then check the other stages, **then** join to the transcription. This reproduces 2,166 matches and 94 differences, with 45 more unplaced. Restrict to the two folds with Sonnet.

| Stages agreeing | Positions | Match | Different | Unplaced |
|---|---:|---:|---:|---:|
| Decoder, Opus text, final | 1,506 | 1,428 | 60 | 18 |
| All four including Sonnet text | 1,501 | 1,426 | 57 | 18 |
| ↳ Explicit Opus image confirmation covers word | 141 | 121 | 14 | 6 |
| ↳ Image reply, no such confirmation | 1,106 | 1,061 | 34 | 11 |
| ↳ No final image reply | 254 | 244 | 9 | 1 |

Requiring Sonnet agreement discards five words, including two that match the transcription. The 57 differences span 24 pages. Requiring anchors retains 48. Excluding whole rows named in [label doubts](../../../config/label_doubts.json) or the recorded first locations of typos retains 56. For an explicit confirmation, the checked phrase must occur uniquely in Opus text and map intact to consecutive final positions. The reader selected which words to inspect, so the higher discrepancy fraction among checks cannot establish harm from checking. Even a confirmation can simply preserve a word the reader saw already.

## Reproduction

From the repository root in the project environment, with CPU PyTorch and OpenCV for the tests, run

```sh
cd advice/adviser/68-witness
python -B audit68.py > /tmp/witness68.json
cmp /tmp/witness68.json audit.json
python -B -m unittest -q test_witness68
```

[Panel](panel68.py) uses the [paired public archives](../13-choices/compare.py), 70 development pages and no reserved test pages. Compare normalized tokens from [two_readings](../../../scripts/two_readings.py) with unit edits, exact two- or three-word joins and the project's tie rule. Keep alphabetic pairs of length at least two on both sides, aligned one-to-one on every optimal path. A voter must be reached at one forced position from **both** alternatives. Anchors require an adjacent forced match or paired boundary on each side in the two strings selecting the site. The [audit](audit68.py) uses `optical` for the upstream decoder, `ink` for the final output and `key` for the working transcription. The [tests](test_witness68.py) trace page 87 in the archives, rebuild all counts, check ambiguity, omitted rivals and shifted controls, enumerate short CTC paths and run a tiny temporary model on an invented strip.

## Replay on the model host

The 74 optical agreements among 106 repeat Opus decisions in H51 deserve a direct test. H39 used A1c CTC likelihoods without an external language model. Here the comparable held-out family is A1 per fold. The [host command](optical68.py) requires the three [pinned checkpoints](../44-local-qwen/readers.json) and 167 distinct 96-pixel strips. It checks hashes before model loading and verifies pages are held out. From the repository root run

```sh
GB_NO_1927=1 python -B advice/adviser/68-witness/optical68.py models/cv data/lines > /tmp/witness68-ctc.json
```

* Start with `text_disputes.actual_stable.all`. It compares full-line log likelihoods for the two words in each text context, dropping other eligible disputes on that row. A stable vote must choose the same word in both contexts. Compare `actual_a` and `actual_b` for context sensitivity. Equal encodings, ties and impossible alignments abstain.
* Inspect `echo_same_as_key` and `echo_different_from_key` beside the corresponding `not_echo` counts. These partition located CTC and final agreements according to whether the upstream decoded word supported that choice. Absence of a located upstream vote also falls in `not_echo`. Compare `rotated_stable` on the next distinct row in cyclic page and line order within fold, then `difference_stable` after subtracting the rotated margin. Wrong ink can still reward a shorter or more common spelling.
* In `final_differences` the correct rival is supplied by construction on 193 known differences. Count how often CTC backs the inherited spelling (`inherited_a`) versus the key (`inherited_b`) on those 93. This measures discrimination with an oracle rival. It says nothing about finding that rival unaided.

The runner emits aggregate counts and provenance, with no line text or images. The real CTC result is pending. Different years, candidate sources, optical models and reader instructions limit transfer to H51. For the suggested human check in 1927, split agreements by inherited versus newly supported words and include a *neither* option.
