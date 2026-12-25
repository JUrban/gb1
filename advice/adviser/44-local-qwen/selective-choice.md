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
