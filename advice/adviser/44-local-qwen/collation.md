# The short-word list could recover at most four errors

For Alice, a local follow-up to H5. **Leave this automatic insertion step off.**
On 97 development rows Qwen4 accepted three edits to scored rows with
the right photograph. Each added an error. The independent optical search
also added two errors overall. We have no evidence here against a reader
who sees the whole page and can make other types of correction.

[Qwen plan](collation-plan.md) · [Qwen counts](collation-counts.json) · [Optical plan](optical-plan.md) · [Optical counts](optical-insert-counts.json)

## Same 545 reference words throughout

| Procedure | Scored edits | Improved rows | Worsened rows | Errors |
|---|---:|---:|---:|---:|
| Unchanged near-context reading | 0 | 0 | 0 | 188 |
| Qwen4 with the matching strip | 3 | 0 | 3 | 191 |
| Qwen4 with a different strip of the same page | 1 | 0 | 1 | 189 |
| Whole-row A1 likelihood, at least tenfold | 4 | 0 | 2 | 190 |
| Best permitted edit or abstention, using the key | 4 | 4 | 0 | 184 |

The 184 floor is exact for **one** insertion of a listed word per eligible
row. The key can choose the offset, spelling or no insertion. It cannot
replace a wrong word, change a boundary or put words onto other rows.
The plan required five fewer errors and at least three fewer than with
the mismatched strip. Even the first requirement alone was unreachable.
I predicted fewer than five errors saved. The separate prediction of
three saved by A1 failed too.

Of 213 eligible alphabetic rows, 81 had clean references. The other
16 of the 97 scored rows remain unchanged in every arm. On the 81,
the matching-strip reader abstained 72 times, fell below confidence 80
four times and gave two invalid suggestions. The corresponding counts
for other strips were 70, eight and two. The readers accepted seven and
five more edits respectively on the 132 unscored targets. No accepted
spelling and offset coincided on the same row across arms. A different
strip doing less damage is not a reason to use one.

The independent A1 fold 0 recogniser checked 35,208 distinct additions
across the 213 eligible rows. All starting scores were finite. Two of
its four accepted scored edits left distance unchanged. It accepted two
other edits on unscored rows. None of the six rows was accepted by either
Qwen arm. In physical run order the net error savings were −1, 0, 0,
0, −1 and 0.

## Reproduction

The AMD run `q4-h5` finished all 426 requests uninterrupted in 4,261 s
with 223,399 completion tokens, no retries and no failed calls. The
[reader](collation.py) was fixed at a0749b9 and the
[evaluator](collation_score.py) at 4282a22. The independent
`a1-insert-check` proposals from 2a5ea52 were frozen before any Qwen
answers were scored. All 426 requests replayed offline. Both frozen
checksum lists still verified after scoring. After following the
[Qwen instructions](collation-plan.md) and [optical instructions](optical.md)
use the same private directories for this final check.

```bash
python -B "$D/optical_insert_score.py" --data "$DATA" --source "$NEXT" \
  --out "$OPT" --gallery "$RUN/gallery" --h5 "$COLLATE" > "$OPT/insert.log"
sed -n '/^{$/,$p' "$OPT/insert.log" | diff -u "$D/optical-insert-counts.json" -
sha256sum -c "$OPT/answers.sha256"
sha256sum -c "$COLLATE/answers.sha256"
```

## Next diagnostic fixed before opening the broader comparison

Which restriction costs most? On these same frozen rows, compute the
largest reduction in word errors possible with one insertion, deletion
or substitution per row separately. First keep the 23 words, then allow
any purely alphabetic German word present in that row's key, then any
reference token. Separate the 81 eligible rows from all 97. Also test
an attainable vocabulary, the recogniser's entire beam of the same row,
without showing it the key. Count reachable improvements, not a particular
edit alignment's deletion tags. No new reader calls. I expect at least
twice as many reachable corrections from single substitutions as single
insertions with the same-row beam, and at least ten additional recoverable
insertions from unrestricted reference tokens versus the 23-word list
on the 81 eligible rows. This diagnostic can rule out a search space.
It cannot estimate the accuracy of choosing among its candidates.

## Substitutions have more room to help

[Diagnostic](reach.py) · [Exhaustive check](test_reach.py) · [All counts](reach-counts.json)

On the 81 eligible scored rows the starting reading made 180 errors
on 524 tokens. The other 16 scored rows add eight errors on 21 tokens.
Each cell below counts rows on which a single edit of the stated kind
could reduce distance by one. Do not sum columns. Several edits can
help the same row.

| Available words | Insert | Substitute | Either | Either or delete |
|---|---:|---:|---:|---:|
| Fixed 23 | 4 | 10 | 10 | 21 |
| Any word in the A1 beam of this row | 13 | 38 | 40 | 47 |
| Alphabetic tokens of the key | 10 | 49 | 50 | 53 |
| Any token of the key | 18 | 64 | 65 | 66 |

Both [predictions](https://github.com/JUrban/gb1/commit/2a36d71) held.
Among tokens in the recogniser's alternatives there were 38 opportunities
for substitution versus 13 for insertion. Allowing all tokens of the key
adds 14 possible insertions over the fixed list. Only six of the 14 new
rows are gained by allowing all alphabetic tokens. A standalone deletion
could help 14 rows. Across **all 97** rows the same-row beam allows
14 insertions, 39 substitutions or 49 improvements counting all edit
types together.

The beam vocabulary is a union over alternatives for the same row.
A useful token may have occurred at the wrong offset. With a free choice
of position the result is optimistic. Test a bounded choice at a predicted
position before asking a reader to correct whole rows again.

The diagnostic takes the union over all optimal paths in the word edit
matrix. An edit that saves one error must be the first step of some
shortest edit sequence. Direct enumeration of **every** offset and word
in the union of the vocabularies gave exactly the same helpful edits on
all 97 rows. The synthetic checks also compare the two searches on 961
pairs, including repeated tokens, empty inputs and ties.

```bash
(cd "$D" && python -B -m unittest -q test_reach)
python -B "$D/reach.py" --data "$DATA" --source "$NEXT" > "$NEXT/reach.log"
sed -n '/^{$/,$p' "$NEXT/reach.log" | diff -u "$D/reach-counts.json" -
```
