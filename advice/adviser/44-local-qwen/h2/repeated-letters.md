# Do recurring letter choices explain local formula errors?

Alice's [H15](https://github.com/JUrban/gb1/commit/4e6d2c9) proposes
a separate judge for a disagreement repeated on one page. Our
[synthetic exercise](../../49-letters/README.md) shows why even a
good row judge can lose correct formulas when votes are pooled.
Test how much room there is for such a judge between the two
**local Qwen4** prompts, well before considering any notebook use.

## Before checking individual disagreements

Use the 92 frozen H6 replies on the [six 1929/30 development pages](h6.md),
with their 46 marked rows and 76 supplied formula addresses. We
know the totals of four exact without the sheets and 18 with them.
Use the latter as the baseline. This is a feasibility study on the
existing proposals. There are no new model calls, test leaves, other
notebooks or changes to the chosen readings.

* Verify the two sets of positions and image bindings. Group the
  proposals **before** consulting reference symbols. Normalize both
  with the original H6 `fnorm` and no extra macro expansion. Exclude
  blanks and question marks. Use the same position in both arms.
* Consider a formula eligible if both normalized lists have equal
  positive length and every difference is an instance of a single
  unordered pair of letters, in either direction. Count ordinary
  Latin letters, FR and SC Latin letters and explicit Greek letters.
  Include differences of alphabet. No change of operators, braces or
  other symbols. Several occurrences at the same address count as
  one formula. Group by physical page and unordered pair.
* Require at least **three distinct rows** of evidence in that group
  for the main study. Report all supports as a secondary inventory.
  Count how many questions, rows and formulas this permits before
  computing ceilings. Do not equate repeated signs in one formula
  to distinct rows.
* For each eligible address, compare two hypothetical candidates,
  obtained by filling all disputed locations with the same letter
  from that pair while keeping the agreed symbols. Count cases
  where the key equals neither. Compute the best possible number
  exact for independent choices at each address, one choice per row
  and one choice per question. Count new hits and losses relative
  to the illustrated arm under the last policy. In a tie report the
  range of losses. Report also the best of the two supplied answers
  per address. The key supplies an optimistic ceiling at scoring
  only. This is a test of possible recovery, not an actual reader.

I expect few eligible questions. To justify a separate local judge
on this task, require at least two qualifying questions on distinct
pages and at least five net additional exact formulas with one
choice per qualifying question. Retain all other illustrated answers.
Keep this evidence separate from Alice's different models and
planted questions.

## Results on the marked Qwen readings

**No recurring question qualified.** Even before requiring three
rows, only three addresses on three different rows qualified across
two pages. Each formed a different question. Two were already exact
with the sheet. Neither proposed letter could complete the remaining
formula. Whether choosing per address, per row or per question, the
optimistic total on the full task remains **18 of 76**.

The equal-length, single-pair condition is intentionally narrower
than extracting letters from a partially matching expression.
There are too few such complete formula alternatives here to test
a page judge. This says little about readers that already get most
of the surrounding expression right. No third pass on these data.

[Counts](repeated-letter-counts.json) · [Scoring code](repeated_letters.py) · [Synthetic cases](test_repeated_letters.py)

Two offline runs verified all 92 replies and produced identical
reports. Use the original private marked packet and reply paths.

```bash
D=advice/adviser/44-local-qwen/h2
(cd "$D" && python -B -m unittest -q test_repeated_letters test_marked_score)
python -B "$D/repeated_letters.py" --packet "$PACKET" --out "$OUT" --data "$DATA" \
    | diff -u "$D/repeated-letter-counts.json" -
```
