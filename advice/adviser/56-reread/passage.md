# Read the passage before seeing the preferred optical wording

[Results and lexical follow-up](passage-results.md) · 177 and 176 errors on 743 words.

26 December, after the [conjecture audit](conjectures.md). Register
the following comparison before making a new reader call. It uses
the same twelve development pages. Do not select by earlier scores.
No reserved image, hand key, historical answer, competing reader
or first pilot answer is an input. Run both arms to completion
before measuring either.

## Question

Can Qwen recover a passage in German from the noisy letters, make
a prediction about a particular word or missing phrase from the
proof, then recognise evidence for or against it? Does showing the
dictionary decoder's preferred wording at the outset interfere?

1. In a separate request per page, read **all raw rows in order**.
   In the control show the optical first reading alongside each raw
   row. Change only that field. In both cases reconstruct tentative
   wording row by row where raw has letters. Ask for the argument,
   dependencies, a specific rival reading and a visible observation
   that would distinguish the two. A page may be a heading or notes
   rather than a proof. No forced changes. Seal this provisional
   reading before the standard pass. It never directly edits text.
2. Use the same Opus text instructions, page, targets and eight
   alternatives as the local pilot. Also supply the provisional
   account, predictions and tentative wording of the target rows.
   Judge them afresh and separate supported text from conjecture.
   A failed draft leaves no additional evidence. Keep the original
   fallback from failed text to optical.
3. Return to the image with the Opus guide, page context, strips,
   gallery and this arm's own strict and conjectural readings as in
   the local pilot. Remind the reader of the provisional account
   and target wording, even if the text pass dismissed them.
   A failed image request leaves the strict reading. Keep all
   requests and decisions for replay. Use the same local Qwen4
   weights and 2,048 reasoning budget per request, two slots.
   Scheduling can cause variation. This pilot is exploratory.

## Evaluation

Primary contrast is final word errors with the first reading delayed
versus supplied immediately. Also report both against the original
local two-pass result and historical Opus on exactly the original
146 rows and 743 words. Give better and worse rows, savings and
losses, and paired differences over pages. Check provisional alone
with optical fallback on missing rows, strict, best, ink, and the
best possible cost if an omniscient selector could also choose the
provisional whole row. Count the times the provisional reading is
better than both optical and the eight alternatives. A row can help
by mixing words already present separately. Report request failures
and formula-marker count changes separately. Keep both versions
regardless of outcome. Do not tune a selector on these results.

## Reproduction

The two reader runs are `q4-passage-delayed` and
`q4-passage-immediate`, each with the suffixes `-draft`, `-text`
and `-look`. The latter two always have the draft as a parent.
Only the draft request changes its access to the first reading.
All raw lines are shown. The draft targets are the 200 rows with
a letter in raw. Later targets follow the earlier pilot rules,
so their counts can differ. The draft uses no optical alternatives.
A provisional interpretation is always explicitly called tentative.

Use the same pinned gallery and server as the original pilot, with
two fresh output folders below the private base and the data root
pointing to the original development data. From this directory run

```bash
python -B -m unittest -q test_material test_local_pass test_passage
for stage in draft text look; do
  for arm in delayed immediate; do
    for mode in prepare plan read replay; do
      python -B passage.py "$DATA" "$BASE/r56" "$arm" "$stage" "$mode" || exit 1
    done
  done
done
```

With a simulated server and unchanged text, both versions passed
12 draft, 43 text and 73 image requests each and failed replay
on deliberate removal of a cached draft. The original pilot
answers still replay unchanged after factoring out the common
runner. This tests the machinery only.

Score only after all six new receipts and the original
`paired12-words` are available. Run twice for `passage12-words`.

```bash
python -B -m unittest -q test_passage_score test_passage test_conjectures test_compare
python -B passage_score.py "$ROOT" "$BASE/r56" "$BASE/provenance"
```

The report includes conjectural rows, formula count changes on
all and scored rows separately, and whether the ink reading
also beats every offered optical row when the draft does.
