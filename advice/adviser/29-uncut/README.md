# Does it work without marked word positions?

**Keep the spelling alternatives, be wary of the pictures as search keys.** On this development archive the best simple menu drew on the **known** vocabulary and the words in earlier answers. There is a place for looking at the handwriting after we have a local question.

[First plan](plan.md) · [image preparation](images.json) · [first results](results.json) · [follow-up plan](split-plan.md) · [follow-up results](split.json).

## Five extra suggestions for a line

On [540 archived rows](../13-choices/README.md) from 70 development pages of 1929/30, 247 of 2,852 reference positions have no exact normalized match anywhere in **any** of five earlier answers on their row. Of these 247, the other four folds of the labelled word gallery have 142. [Ending changes](../28-families/README.md) can generate a further 37. The vocabulary cannot help with 68. Choose five distinct extra words **per whole row**, excluding anything in the earlier answers. A hit means we have an option to consider. We still have to locate it, decide among readings, and avoid spending words twice.

Use the actual pictures at the archived page and row addresses. Segment ink by whitespace with the repository defaults. Take the best score over all tokens of the row and all exemplars in the gallery, with or without the generated forms and their adjusted scores. No query word count, location or transcription is sent to this cropper. It gave 3,515 usable views from 3,565 tokens. All row coordinates matched the pinned file. There are two numerical warnings on pages 36 and 51 as in [the earlier registration check](../17-boundaries/README.md). For a control rotate these sets to the next row of comparable length within fold, keeping earlier answers fixed. The text rule gives one vote per distinct earlier spelling that generates the candidate, breaking ties by gallery frequency and alphabetically. The hybrid adds .10 to any visually scored candidate with a vote.

| Method | Hits of 247 | Rows with a hit | Absent from gallery | By fold |
|---|---:|---:|---:|---|
| Rotated image, familiar | 4 | 4 | 0 | 2, 1, 1 |
| Own image, familiar | 9 | 9 | 0 | 1, 5, 3 |
| Own image, merged | 9 | 9 | 0 | 1, 5, 3 |
| Rotated image + votes | 7 | 7 | 1 | 1, 5, 1 |
| Own image + votes | 12 | 12 | 2 | 3, 5, 4 |
| Text votes | **23** | 21 | 3 | 7, 9, 7 |
| Supplied word cuts, familiar or merged | 28 | 27 | 0 | 7, 12, 9 |
| Supplied word cuts + votes | 29 | 26 | 3 | 10, 11, 8 |

My predictions were too optimistic. The image advantage over the rotated control is five, below ten. Generating new forms alone made no difference. Adding the spelling vote to the visual score wins nine and loses six. It costs **45 rows per hit**, against 60 for the picture alone and 23.5 for the text. Text votes yield 22 distinct row and word pairs because *Elemente* repeats on 112.13.

The last two diagnostics use index positions forced with the reference. All 77 rows with no indexed cuts here have no normalized reference words. Those diagnostics therefore make 2,315 suggestions against 2,700 for the other methods. Readers cannot expect the evidence available in those two rows of the table. The image comparisons still depend on the labelled gallery elsewhere, the existing hand-selected development sample and historical alignment work.

## Separate slots and a better control

The image's nine hits and the text's 23 are disjoint. With three text slots first, then image suggestions skipping duplicates, we get 24. With the wrong picture we get 23. Here are all the splits in [the follow-up](split.py). All spend the same 2,700 suggestions.

| Text slots | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Own image fills the rest | 9 | 16 | 24 | 24 | 26 | 23 |
| Rotated image fills the rest | 4 | 12 | 20 | 23 | 25 | 23 |

* Common gallery words alone supply 11. Of the original 23 text hits, 22 are supported by an ending change. Limiting the display to supported words cuts the work to 423 rows and 2,113 suggestions.
* Restrict candidates to **familiar spellings** with the same voting and frequency rule. Now we get **32** hits (12, 10, 10), 31 distinct pairs on 30 rows, about 17 rows per hit. Dropping frequency fillers gives 24 hits (7, 9, 8) with 1,095 suggestions on 354 rows. This latter version is cheaper even than the merged rule with no fillers. The new vocabulary costs too much in distractors when the search has a whole line to choose from.
* The spelling rule sometimes recovers an editor's uninflected form where the reader supplied good German. For instance 89.07 has *von zwei Argumente* against the saved *von zwei Argumenten*. Do not teach the system to undo every dative. Check for the actual ending mark and preserve both versions when the distinction matters.

## A more human question to ask

On 82.19 the singular *zweizähliger Bereich* and plural *zweizählige Bereiche* both allow the example “1, 2”. Those are elements in a domain. A proof cannot select the ending. But look a few rows **earlier**. The first size at which a displayed formula can fail *does* constrain the unknown numeral. [This leads to another case on 101](../30-domains/README.md), where the symmetry of the two lines suggests copying the wrong predicate. I would search for sets of propositions that could be refuted by the text around them, then ask for very specific local evidence such as a bar or the shared cross-stroke of a repeated capital.

## Replay

From this directory after the [two builds in kit 28](../28-families/README.md#reproduce). Keep the same private `O` directory. Only the aggregate results should leave the machine. Run each command as a separate process.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B images.py "$O/uncut29.npz" --jobs 3 | diff -u images.json -
python -B bench.py "$O/search.npz" "$O/extra.npz" "$O/uncut29.npz" --local "$O/29local.json" | diff -u results.json -
python -B split.py "$O/search.npz" "$O/extra.npz" "$O/29local.json" | diff -u split.json -
```

[images.py](images.py) only forwards addresses to the crop workers. [menus.py](menus.py) scores the two kinds of crops separately. [bench.py](bench.py) does the final comparison. Its changed entries are page, zero-based row, index among missing positions, and 1 if newly supplied or 0 if displaced. As in kit 28, this is a retrospective test on repeatedly examined development data. There is no estimate of production transcription accuracy here.
