# When should the short Qwen reader ask for a full correction?

[Numbered options](choice-plan.md) gave a promising forward control
and large order effects. [Selecting two thirds](triage.md) of full
calls by the diversity of the displayed beam saved some generation
but missed its criteria. The scores of those experiments are known.
The next question is whether variation between two actual decisions
can identify the groups worth spending more tokens on. This is
retrospective development on the same 20 pages. The [25 other pages](forward2.md)
and all notebook and reserved inputs are excluded.

## Before joining the choices to the scores

Use the full **forward** numbered choice for every target. Run the
reverse order as well. For each of the existing groups of five or
fewer targets, count how many rows receive *different strings* from
the two orders. Rank groups by that count descending, breaking ties
by physical page then group index ascending. Send the first half,
rounding up, for the full strict answer instead (nine of 17 and
24 of 48). Use the existing full answer for every row of each such
group, leaving the forward choice everywhere else. Context-only rows
always retain first.

I predict fewer errors than forward on both panels, with a larger
saving on the four familiar pages. For a further study require at
least two fewer errors than forward per panel, no more than two
extra errors versus full strict per panel, at least 35% less total
generation per panel, and fewer errors than the mean uniform subset
per panel. Count all CPU generations including the reverse pass.
Require the combined saved errors across panels to exceed the best
single fixed control by at least two. No changes to live inference.

For the controls, use the same forward fallback, replacing the rank
with the two earlier rules (displayed disagreement or length), and
also try the number of forward switches from the optical first.
These require only forward choice plus the selected full requests.
For a uniform comparison enumerate the distribution of savings
over all same-size subsets by dynamic programming, including ties.
Compare cases on the same 61 and 97 clean rows with 420 and 545
reference tokens. Use the actual continuation, since the short
reader did not receive the distant one. Report absolute errors,
gross gains and losses versus forward, page wins and losses and
prompt and generation costs separately. Do not equate fewer
generated tokens with faster execution.

Freeze the rankings from the choice files and the existing
input-only group plan before joining full answers or reference
words. Recreate both short choices and verify the full replies
offline. None of the policies uses target accuracy to select a
particular group.

### Frozen rankings

[Selection](selective_choice.py) · [Coverage and ordering tests](test_selective_choice.py)

First recreate the old [input-only grouping](triage.md) at
`$TRIAGE/plan.json` with its checksum and recover the original
two-order choice packet and sealed replies. The command below uses
only those inputs. The choice reader verified all 40 cached replies
before constructing the new rankings. Keep the two plans separate.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_selective_choice test_choice_eval)
python -B "$D/selective_choice.py" --packet "$PACKET" --choice "$CHOICE" \
    --triage "$TRIAGE" --out "$SELECTION/plan.json"
sha256sum "$SELECTION/plan.json" >"$SELECTION/plan.sha256"
```

## Results on the same 20 pages

The disagreement between the two orders passed the conditions for
a further study. Keep the full reader for the notebooks. The advantage
over full strict is just **one error per panel**. The prediction of a
larger absolute saving over forward on the familiar four pages was
wrong. It saved three there and four on the other sixteen.

[Aggregate counts](selective-counts.json) · [Offline scorer](selective_eval.py) · [Tests](test_selective_eval.py)

| Word errors | Pilot, 420 words | Fold 0, 545 words | Combined |
|---|---:|---:|---:|
| Optical first | 76 | 201 | 277 |
| Short forward only | 68 | 191 | 259 |
| Full GPU strict | 66 | 188 | 254 |
| Forward plus half by order changes | 65 | 187 | 252 |
| Forward plus half by displayed disagreement | 69 | 188 | 257 |
| Forward plus half by length | 68 | 187 | 255 |
| Forward plus half by forward switches | 69 | 190 | 259 |
| Forward plus a uniform half, mean | 66.94 | 189.50 | 256.44 |

The selected calls covered 44 of 76 and 117 of 213 eligible targets.
Only 31 and 36 of those had scored references. Relative to forward,
the pilot saved four errors and added one across three improved rows
and one worse row. Fold 0 saved four and added none across four
improved rows. Two and four pages improved, none worsened in total.
The other pages tied, including pages with no selected group.
Among equally sized uniform subsets, **16.8% and 11.8%** did at least
as well. The length rule tied on fold 0 and needed one fewer CPU
pass. The small differences on familiar data warrant caution.

| Panel | Short plus full calls | Prompt | Generated | Full prompt | Full generated | Generated saving |
|---|---:|---:|---:|---:|---:|---:|
| Pilot | 8 + 9 | 78,367 | 16,548 | 81,964 | 27,605 | 40.1% |
| Fold 0 | 32 + 24 | 221,969 | 51,943 | 207,447 | 92,281 | 43.7% |

Combined generation fell 42.9%, from 119,886 to 68,491 tokens.
Prompt volume **rose 3.8%**. The 40 CPU calls alone took about 7,139
seconds in the original run under varying memory pressure. The
calculation reuses frozen answers from different runs. There is no
measured wall time for this mixed procedure.

### Reproduce the scores

Use the private paths from [the original choice run](choice-plan.md)
and [grouping](triage.md). The scorer verifies the rankings, cached
replies, source projections, row coverage and totals before scoring.
Two runs gave byte-identical reports. A separate check rebuilt the
order-change ranking directly from the selected strings, assigned
each scored row to its reader and summed token-list edit distances
with `editdistance.eval`. Both error counts and the raw usage sums
agreed.

```bash
(cd "$D" && python -B -m unittest -q test_selective_eval test_selective_choice test_triage_eval)
python -B "$D/selective_eval.py" --packet "$PACKET" --choice "$CHOICE" \
    --grouping "$TRIAGE" --selection "$SELECTION" --data "$DATA" \
    --pilot "$PILOT" --later "$LATER" >"$SELECTION/counts.json"
cmp "$SELECTION/counts.json" "$D/selective-counts.json"
```
