# A choice at one predicted word

The [upper bounds](collation.md#substitutions-have-more-room-to-help)
found 38 eligible rows with a helpful replacement if we can choose any
word seen in the A1 beam and any offset. Can we retain enough of these
by looking only at substitutions supported at that particular offset?
No free text correction. The 16 targets and the near-context reading
are the same development data as H5. Their aggregate results are known.

## Blind construction

Start from every one of the 213 alphabetic drafts of H5. In each
projected A1 beam use only the distinct token sequences and their original
order. For each sequence align to the draft at unit word edit cost.
A position votes for a word only when **every** cheapest path aligns
that position to that same spelling. A tie with a deletion, or another
word, contributes nothing there. Keep only changes between tokens composed
of German alphabetic characters. Preserve case as supplied. No other row,
word statistics or keys may supply rivals.

At each position choose the rival with the most votes, breaking ties by
earliest beam occurrence and then spelling. Order these contests by
decreasing rival votes, then by fewer votes for the draft, earliest
rival occurrence and leftmost position. Keep the first contest per row.
Also measure the first three and all contests as diagnostics. No scores
or guesses from the concurrent 12-thread likelihood run.

Freeze the projections and contests before checking the key. As a basic
baseline change to the top rival whenever it has strictly more votes
than the draft, abstaining on ties. Measure the errors this saves,
the result of always switching and how many single helpful changes
remain available in the first, first three or all contests. Separately
count the cases where either answer has the same number of errors.
Use the same 97 scored rows (81 eligible), 545 tokens and 188 errors
as before. Test the alignment rule against complete enumeration on
short synthetic pairs.

## Conditional GPU experiment

I expect at least eight of the 38 opportunities to survive in the
first contest and more harms than gains for always switching. Require
at least eight opportunities there for a Qwen run. If that fails, use
up to the first three only if at least twelve opportunities remain
and there are at most 400 contests over **all** eligible rows. Otherwise
stop this design. Do not select particular rows from the answers.

If eligible, ask Qwen4 Q5 to choose between the two words or neither.
Show the draft with one hole, up to two previous and two following
physical rows of draft text on this page. No page IDs, raw beam,
support counts or identification of the incumbent. Use two orders
for every contest and two conditions, text alone and text with its own
row image enlarged by the [canvas rule](h2/optical-plan.md).
In both arms set temperature zero and allow 256 extra reasoning tokens.
Use a constrained one-letter A, B or X reply with 64 answer tokens,
retry truncation once with 256. Treat failure as abstention. Keep an
edit only if both orders support the same rival. In a row with multiple
accepted contests take the first in the order already specified.
Freeze all decisions and replay before scoring. Report order dependence,
changes, net gains and harms, errors by physical run and relative cost.
Require at least four fewer errors than the unchanged draft, at least
two fewer than the vote rule and more physical runs helped than harmed.
The image arm must additionally beat text alone by at least two errors
before a further test of the image is justified.

## Frozen construction

The [projection](rival.py) produced 170 top contests on 213 eligible
rows. Taking up to three gives 301. There are 315 possible word positions
with a supported rival. The [alignment test](test_rival.py) enumerated
all paths through each of 961 synthetic pairs, then compared the union
of the cheapest paths to the dynamic program position by position.
All matched. No contest has been compared with its answer key yet.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_rival)
python -B "$D/rival.py" --data "$DATA" --source "$NEXT" --out "$RIVAL"
```

## Selection before the GPU run

The first contest meets the threshold exactly. [Baseline scorer](rival_score.py)
and [counts](rival-baseline.json). Changing to the top rival would help
eight scored rows, harm 33 and leave 27 unchanged. Always switching
would increase errors from 188 to 213. The vote rule made 18 changes,
helping two and harming six for 192 errors. Among the 68 scored rows
with contests, permitting three positions makes 11 rows reachable.
Trying every proposed position raises this to 12.

Proceed with the first contest alone on **all 170 rows**, each presented
four ways. Freeze 680 replies. For replication use

```bash
python -B "$D/rival_score.py" --data "$DATA" --source "$NEXT" --out "$RIVAL"
```

[GPU reader](rival_read.py) · [Synthetic checks](test_rival_read.py).
Only the ordinal, the two spellings, the gapped draft and neighbouring
rows determine the text of the request. The word choice question is
identical for both presentations. Within the reader, changing the order
only exchanges the final two labels. The preregistered first rival is
presented regardless of its support. The local run uses an isolated
reader export and only `contests.json` and `sealed.json` from the
projection directory, plus the designated 170 JPEGs. Avoid giving the
reader access to the evaluator logs.

```bash
python -B "$D/rival_read.py" prepare --packet "$PACKET" --data "$DATA" --out "$PICKS"
python -B "$D/rival_read.py" read --packet "$PACKET" --data "$DATA" --out "$PICKS"
sha256sum "$PICKS/frozen.json" > "$PICKS/answers.sha256"
python -B "$D/rival_read.py" replay --packet "$PACKET" --data "$DATA" --out "$PICKS"
```

[Paired evaluator](rival_eval.py) · [Decision checks](test_rival_eval.py).
The local reader export includes `scripts/qwen_local.py`, `qwen_text.py`,
`qwen_look.py`, the static schema from `correct_api.py`, the H2 image
helpers and the two H6 briefs used when importing those helpers. It
runs entirely on loopback. The evaluator reads no live model and
reconstructs all 680 requests from their hashes. It uses the original
source data tree to verify every copied input.

```bash
python -B "$D/rival_eval.py" --data "$DATA" --source "$NEXT" --packet "$PACKET" --out "$PICKS"
```

The two local run IDs are `q4-rival-text` and `q4-rival-image`.
The order counts always A and always B mean the spelling changed
when the options traded places. Only selecting the rival in both
orders permits a substitution.

## Result on 16 development pages

**The image arm clears the threshold for a control experiment.**
The unchanged Qwen draft had 188 errors on 545 tokens. With the
image, the rule changed six scored rows and saved four errors.
Text alone changed six too, with a net saving of one. The two arms
changed just three of the same scored rows. [Full counts](rival-counts.json).

| Rule | Errors on 97 rows | Helped | Harmed | Changed with no effect |
|---|---:|---:|---:|---:|
| Unchanged near-context reading | 188 | 0 | 0 | 0 |
| More votes than draft | 192 | 2 | 6 | 10 |
| Qwen text, both orders | 187 | 3 | 2 | 1 |
| Qwen with the enlarged row, both orders | 184 | 5 | 1 | 0 |

In physical run order (3–4, 26–28, 55–56, 60, 103–108, 114–115)
text saved 0, 0, 0, 0, 1, 0 errors. With the image the savings
were 1, 0, 0, 2, 1, 0. The image arm captured five of eight
possible gains and incurred one of 33 possible harms. It just
met the four-error threshold. The 184 errors tie the [distant
continuation](next.md), a separate prior reading of the same data.

| Decision over both orders, all 170 contests | Text | With image |
|---|---:|---:|
| Retain draft twice | 84 | 57 |
| Select rival twice | 23 | 16 |
| Abstain twice | 16 | 37 |
| Abstain once | 27 | 43 |
| Always A, so the spelling changed | 8 | 7 |
| Always B, so the spelling changed | 12 | 10 |

Across the 170 rows, 11 substitutions coincided. Presenting an
image increased abstention in at least one order from 43 to 80.
Changes in caution could explain the gain even if the reader
never used the disputed strokes. Keep the image intervention
experimental until an image of another row has been tested.

The R9700 ran all 680 requests together in 2,482.7 seconds, with
two workers, no retries and no failed replies. Summed request times
were 1,993.90 seconds for text and 2,935.59 seconds with images.
The respective prompt counts were 75,544 and 425,956, with 63,942
and 88,244 generated tokens. These totals exclude the earlier
generation of the drafts. Frozen replay matched all requests and
the two separate run receipts cover the 340 replies in each arm.
To compare your own aggregate output after replay use

```bash
python -B "$D/rival_eval.py" --data "$DATA" --source "$NEXT" --packet "$PACKET" --out "$PICKS" > "$PICKS/replay.log"
sed -n '/^{$/,$p' "$PICKS/replay.log" | diff -u "$D/rival-counts.json" -
```

[Registered follow-up with rotated images and a fresh correct-image arm](rival-control.md)
