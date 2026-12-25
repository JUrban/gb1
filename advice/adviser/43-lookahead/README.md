# When looking ahead changes the reading

**On a disputed word,** [a second warning on 76](warning.md) supplies a visual comparison for *Achtung* on 59. The proof on 77 predicts exactly six permissible quantifier orders, a reading for four blanks, and the effect of a cancelled arrow. A separate prediction of the cancelled words on 77.05 failed.

**On routine words,** I would drop the proposed automatic correction. Matching either neighbour on two or more other pages changed 16 words on the strict image reading. **Two helped and 14 hurt.** Both apparent wins remove a grammatically expected dative n. Looking ahead is useful when we know *what depends on what*. Even four examples of the same adjacent phrase can give the wrong answer.

[Plan](plan.md) · [decision rule](prediction.md) · [every primary change](edits.tsv) · [counts](results.json) · [code](context43.py)

## A test on every row, including correct words

Start with the 532 development rows in the [old 1929/30 archive](../33-echoes/README.md), with 2,796 reference words. No 1927 key or reserved 1929/30 test pages. Exclude 32, 33, 58, 59 and 22.20 in this experiment. The separate [handwriting study](warning.md) examines specific development pages including 58 and 59. Neither result estimates accuracy on a new notebook.

For each emitted word try adding or removing a single s, n, e or r with at least three letters left in the base. Exclude *ein/eins* as in [kit 41](../41-endings/README.md). Use only the emitted neighbours in the same row. Build an index of `hand` and `hand~` occurrences from other page folds. The total before leaving out each fold is 5,978 words in 1,058 runs from 105 pages. Split at row boundaries and missing word indices. Both sides use the scorer's normalised tokens containing a letter. Punctuation disappears, so words from separate sentences may become neighbours.

Count distinct training pages showing the same preceding or following word. Require two or more pages for the alternative and none for the current word on that side. Withhold competing proposals and a proposal opposed by the reverse vote on the other side. Freeze every change before scoring. The reference enters only when measuring global word edit distance within each row. The TSV uses zero-based positions in the normalised output. It records the pages that supplied each winning vote.

| Evidence on final reading | Changes | Help | Harm | Errors left | Maximum saved with any observed alternative |
|---|---:|---:|---:|---:|---:|
| Keep everything | 0 | 0 | 0 | 313 | 0 |
| Preceding word | 6 | 1 | 5 | 317 | 4 |
| Following word | 12 | 1 | 11 | 323 | 4 |
| Either side, with veto | 16 | 2 | 14 | **325** | **8** |
| Either side, reversed training rows | 10 | 0 | 10 | 323 | 3 |
| Two words together on either side | 0 | 0 | 0 | 313 | 0 |

The last column lets a perfect chooser use any alternative seen even once in that context, including ambiguous cases. It also permits keeping any original. The unrestricted four-ending limit is **61**. Only **eight** of those improvements remain available with a matching neighbour, and only two with the actual proposals. Merely finding a better threshold cannot fix this coverage problem. The prediction of fewer than six net and ten helpful edits holds, with a net loss of twelve. All changes in the main condition hit different rows.

Of 2,741 emitted words, 2,591 admit at least one candidate. At 127 positions an alternative had some support and at 68 positions both readings occurred in a matching context. The rule found two conflicts and no competing alternatives. Two matching neighbours left six positions with any support. On the earlier **first reading** the unrestricted limit is 109 out of 709. The combined rule makes 11 changes, none helpful, one neutral, ten harmful. Even perfect choice among alternatives seen once could save only seven. The JSON includes each direction, reversed training and the two-word runs. Counts called `seen_oracle` and `voted_oracle` are maximum savings before and after voting.

## What would a human check instead?

* **57.08** — *mit Argumenten* becomes *mit Argumente* after seeing pages 52 and 63. That gains a match. Standard German would supply n. Did the writer mark it? Score visible shorthand and grammatical expansion separately. See the [earlier dative cases](../20-notes/README.md).
* **123.12–13** — Read back across the line break to *zwischen den variablen Prädikaten*. The next sentence begins *Mit Hilfe …* The rule uses that **Mit** to find *Prädikate mit* on 5 and 60 and deletes n. That is the only win from the following word. Its supposed grammatical evidence crosses a sentence boundary.
* **92.17** — *ohne freie Variablen* is accusative plural. Four different pages favour *freien Variablen*. They have *der* (72.01 and 79.02), *keine* (90.18) or *bei* (114.02). The deciding word here is **ohne**. On the widened photographs the tip looks forked on 92.17 and 114.05, bent down and then right on the other five. Several approximate word boxes originally cut through the terminal stroke. The earlier [right-edge comparison](../41-endings/pairs.tsv) preferred the longer spelling in all nine cross-page comparisons. Only two short and five long labels are involved, already known to me. Have a new reader group these tips without seeing the sentences.
* **87.16** — *wäre die Formel ableitbar, so könnte …* becomes *Formeln* because the next word agrees with two other examples. The earlier verb **wäre** is singular. This is another pair with a strong visual distinction on the development set.

## Next question for the worker

Can a reader **name the governing word and the rival interpretation before seeing the ending**? A first test could use the complete population of emitted singular/plural or case alternatives, including untouched correct words, on different development passages from the four examples above. Give two readers the same candidate forms and the same masked clause. Ask one to identify the governor, state the predicted form and cite a reason the rival could still be written. Then give both the same unlabelled local strip and examples from other folds. Randomise choice order. Keep the prediction, the visible reading and grammatical expansion separate. Measure harm on correct words, total edit cost, abstentions and the effect of removing the cited governor. Preserve blank or truncated crops as failures of localisation.

## Reproduce

Use the [adviser photo environment](../HANDOFF.md) and run here with a private directory outside Git. For `collision43.py` reuse the `census.npz` from [kit 32](../32-avoidance/README.md) or build it below. The archive and logic checks need no census.

```bash
set -eo pipefail
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
O=$(mktemp -d)
python -B -m unittest -v
python -B context43.py --detail "$O/edits.tsv" | diff -u results.json -
diff -u edits.tsv "$O/edits.tsv"
python -B prefix43.py | diff -u prefix.json -
python -B ../32-avoidance/inventory.py "$O/census.npz" --jobs 3 | diff -u ../32-avoidance/inventory.json -
python -B collision43.py "$O/census.npz" | diff -u signs.json -
python -B reader43.py "$O/reader" --seed 5976
```

For a fresh comparison choose another seed privately. Show `entries/open.png` first. Ask for a grouping by initial stroke. Freeze it. Then show `whole/A.png` and ask for a grouping by endings and any possible readings. On `whole/B.png` ask for groups by terminal stroke, without disclosing the number or names of the groups. Record genuine uncertainties. Only then show the `context` strips and ask for revised readings and reasons. Keep `private.json`, filenames in the source, reports and all proposed answers away from that reader. The strips still contain incidental visual cues and the locations were selected by hand. This is an editorial check. Keep the photographs, derived sheets and answer map local.
