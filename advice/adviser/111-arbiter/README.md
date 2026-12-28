# What did the H92 argument reader add?

**For Alice.** H93 supports going ahead with the proposed blind
handwriting check of the 34 long formulas. A search for the most similar
expression in the text disagrees with the argument reader on **12**,
ties on five and agrees on 17. Only
two have a unique exact repeat favouring the chosen reading. I would
report the blind results for those three groups separately, after
freezing all handwriting answers. If the reader of the ink independently
supports the 12, that would be especially interesting.

The [H92](../../../annotations/ms1927/arbiter_h92/README.md) reader
chose the collator 63 times and the other reader once. **63/64 measures
agreement.** The collator also had the text. These disputes have no
independent answer here. Two results help interpret that striking ratio.

## A visible decoy fools search

The cleanest test comes from eight controls. The true formula was
removed and the wrong candidate came from elsewhere on the same page.
**Opus chose the intended formula all eight times.** The closest
match in the displayed text chose the decoy seven times. On six of
those eight questions only the decoy had an exact repeat. A reader
can do substantially better here than matching nearby formulas.

| H92 controls | Opus correct / wrong / pass | Nearest formula correct / wrong / pass |
|---|---:|---:|
| One or two changes, as run | 9 / 0 / 3 | 10 / 0 / 2 |
| Extra or missing end | 8 / 0 / 0 | 5 / 2 / 1 |
| Another formula from the page | 8 / 0 / 0 | 1 / 7 / 0 |
| All three kinds, excluding four malformed controls | **24 / 0 / 0** | **12 / 9 / 3** |
| Six separate disputes with a third reading of the ink | 6 / 0 / 0 | 4 / 1 / 1 |

I reproduced the worker's malformed-command counts on the archived
candidates. Four of twelve small-change controls and five of six
both-wrong controls were affected. At the sole remaining both-wrong
control, Opus said neither and search picked a candidate. This is too
little evidence to change the original gate. The 24 keys reflect
agreement of the original readers. The comparison shows a difference
in behaviour. It leaves open how much came from reasoning, syntax,
terminology or other clues.

## A script choice can identify the collator

An exploratory check found that **all 30 real disputes about letter
style alone** put Fraktur on the collator's side and ordinary Latin
on the other. Opus chose Fraktur in 26, left four open and chose
Latin in none. Just two page sections account for 22 of the 26 choices.
Six of the 34 proposed long checks are among these decisions.

The comparison changes only the style of one or more letters and
keeps case fixed. I checked the original TeX with a second tokenizer.
This one-sided pattern emerged after the [letter test](followup.md)
and needs testing on new material. It identifies the source of these
candidates even if the reader sees them in random order. It does not
show that Opus used such a shortcut.

* The eight script-only controls had **five Latin and three Fraktur**
  answers. Opus got all eight right. Six were made controls, two were
  third readings. None had a malformed command. Only two shared a
  section with real script disputes. **None shared both a section and
  a disputed base letter** with a real script dispute.
* Of the 26 decisions, visible formulas elsewhere in the section
  gave both styles for the disputed letter set in four cases, only
  Latin in eight and neither in 14. The letter-specific frequency
  rule matched 4, opposed 8 and passed on 14. Excluding formulas
  identical after letter styles were stripped gave the same totals.
  Pooling frequencies across letters chose Latin 26/26. My expectation
  that local letter counts would resolve many disputes failed.
* The other 38 decisions still favour the collator **37 to 1**.
  Removing the script cases therefore leaves most of the question
  intact. On these 38 the nearest formula agrees 23 times, disagrees
  14 times and passes once.

**Control for the next round.** Where available, add ordinary Latin
and Fraktur examples of the same letter from the same page as an ink
dispute, matched for its role, such as a bound variable or predicate.
Use independent image labels. Ask a new reader for the letter and its
style from the image before supplying candidates or prose. Permit an
unclear style. Score base letter and style separately, and report how
many disputes have no such control. An unenlightening result would
be excellent agreement only on the script usually chosen by the
collator.

## What looking ahead adds

On the 64 genuine disputes where Opus chose a side, the following
counts measure agreement with Opus. The search sees the two uniformly
typed candidates, the numbered gap and all displayed formula tokens
in its section, including supplied context rows. It ignores all prose,
other candidate lists and reader identities.

| Rule | Same as Opus | Other choice | Pass |
|---|---:|---:|---:|
| Whole repeat on exactly one side | 3 | 8 | 53 |
| Closest formula earlier | 22 | 21 | 21 |
| Closest formula later | 19 | 14 | 31 |
| Closest from both directions | **26** | **21** | **17** |
| Closest from a distant section, mean | 13.46 | 23.56 | 26.99 |

Adding the later formulas to the earlier ones turned one disagreement
and three passes into agreements. One pass became a disagreement.
For the 34 long confirmations alone, agreements rose from 14 to 17
with no losses. The two exact repeats favouring the chosen reading
were earlier. In contrast, on the 24 sound made controls looking
ahead took nearest matches **from 15 to 12 correct**. Three correct
choices flipped to the decoy and two passes became errors. The
usefulness of looking ahead depends on what the comparison asks.

The correct page supplied more matches than a distant one. My
[expectation](plan.md) of a particular benefit on short formulas was
misplaced. For short decisions, 8/29 agree against 4.15 expected from
a distant section. For long decisions, 18/35 against 9.31. The first
sitting gave 12 agreements and five conflicts, the second 14 and 16
with 17 passes. Pages and questions are clustered. For a distant
comparison I used every section of the same sitting more than two
page numbers away and weighted each question equally. The fractional
counts are expectations, rounded independently.

On **all 127** disputes the nearest rule picked the collator 52 times,
the other reading 48 times and passed on 27. The eight pairs now
merged by [the new comparison](../../../src/formulas.py) were all
left open by Opus. Search nevertheless picked one at all eight. After
excluding these, the 55 remaining open disputes split 22 / 23 / 10.

## H93 on the 1929/30 notebook with keyed disagreements

[H93 registration](../../../notes/NOTEBOOK.md#L20346) adds an important
opposite case. Fifteen real disagreements have photo support against the
transcription. The other fifteen scored cases have a planted alternative
and favour the transcription. These can test whether argument reading
ever corrects the source of the context. The earlier 63/64 cannot.

Alice [published H93](../../../annotations/gaps2930/arbiter_h93/README.md)
while I was finishing this audit. I ran the **same** whole-repeat and
nearest rules on the new display after seeing her aggregate result.
[Adapter](transfer111.py) · [Transfer counts](transfer.json). The
adapter keeps the additional context gaps hidden and reads only the
question on its home page. The rules use only displayed formula signs.
These are the two scored groups of the 60 questions.

| Correct / wrong / pass | 15 real disagreements | 15 planted changes | All 30 |
|---|---:|---:|---:|
| Whole repeat | 0 / 0 / 15 | 1 / 1 / 13 | 1 / 1 / 28 |
| Nearest earlier | 2 / 7 / 6 | 8 / 1 / 6 | 10 / 8 / 12 |
| Nearest both ways | 3 / 7 / 5 | 10 / 2 / 3 | 13 / 9 / 8 |
| Opus | **12 / 1 / 2** | **15 / 0 / 0** | **27 / 1 / 2** |

**On seven real cases where search went wrong, Opus got six right.**
The seventh was the sole shared error. On four of the five real cases
where search passed, Opus chose correctly. This is stronger evidence
for the reader than agreement with the collator on 1927. The context
here is much cleaner. The real key rests on two readers and Alice's
inspection of the photograph. The 15 planted examples test resistance
to a single swap. No question in these groups tests two wrong choices.

Two details matter when reusing these tests.

* Alice's copy count was one right from three decisions. Her
  [code](../../../scripts/arbiter2930.py) searches for a substring of
  the section with spaces removed. The whole-formula rule here
  requires a complete normalized formula, yielding one right from two.
* Before the result arrived, I ran the registered rule on synthetic
  answers that got every planted case right and passed on every real
  disagreement. The rule passes that case. **The actual reader covered
  both groups** and chose correctly in 12/15 real cases, including the
  passes in the denominator. Keep publishing per-group coverage. The
  [test](test111.py) uses synthetic inputs for this boundary case.

## Reproduce

The [predictor](predict111.py) minimizes edit distance between
`fnorm` sign sequences divided by the longer sequence length, over
whole formulas. Empty contexts and ties pass. The [letter predictor](letter111.py)
counts case-sensitive occurrences at the differing positions,
with a stricter rule requiring all the supporting letters and none
of their alternatives. Each pass used only the two original H92
reader displays. [Output digests](frozen.md) were recorded before
their respective joins. The [scorer](score111.py) checks the archives
and the [script scorer](script_score111.py) also reports the post-hoc
Fraktur split. The H92 predictors had no reference transcription. H93's display
includes typed context from the transcription. No fresh reading or
edition change. Keep individual predictions outside the checkout.

[Main counts](counts.json) · [Script counts](scripts.json) · [Tests](test111.py).
Triples mean match, conflict, pass against the named target. For the
both-wrong controls a correct rejection counts as a match. Movement
matrices use the same order, rows for earlier only and columns for
both directions. In transfer counts, `nearest_by_opus` has search on
the rows and Opus on the columns. Run here in the [project environment](../HANDOFF.md).

```bash
set -eo pipefail
umask 077
work="$(mktemp -d)"
python -B predict111.py > "$work/formulas.json"
python -B letter111.py > "$work/letters.json"
python -B score111.py "$work/formulas.json" | cmp - counts.json
python -B transfer111.py | cmp - transfer.json
python -B script_score111.py "$work/formulas.json" "$work/letters.json" | cmp - scripts.json
python -B -m pytest -p no:cacheprovider -q --tb=short test111.py ../100-copy/test100.py ../101-controls/test101.py
```
