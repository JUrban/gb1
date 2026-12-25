# Reading the recogniser's formula marks on the local GPU

The [marked trial](h6.md) gives expert words and positions. The [first
free-reading trial](README.md) aims to find every expression with no words
supplied. Try an intermediate task that can be used on new photographs.
The input is the first reading of the A1 recogniser, including whatever
marks it predicted. There is no access to the transcript during reading.

## Registration

Use the existing A1 projection on the four familiar development pages 30,
53, 89 and 118, 87 rows. I counted 52 currency signs on 39 rows of the
`lm_text` fields. On rows with none, emit nothing. Number existing marks
in order and tell Qwen the draft may be wrong. Use the brief-only version
of the [single-row reader](marked.py), same 512 extra tokens, same limits,
same JSON rules, no sheet. The earlier formula experiments have exposed
aggregate results and page 30 is also in H6. This is development work.
The H6 and five-page guide results are still unknown.

Three presentations of each of the 39 rows, mixed by deterministic hash.

1. The thumbnail made by `qwen_look.py`, inside 1440 × 160 pixels.
2. The same source scaled proportionally to a padded canvas near 1,024
   image tokens. Select within five percent of that count for least unused
   area at a 32-pixel stride, breaking ties by proximity to 1,024. Encode
   at the same JPEG quality. This adds pixels, not original detail.
3. The second presentation of the next marked row on the same page in
   physical order, wrapping at the end. Keep the current row's words.
   This checks for success from the text alone or distractibility.

The 87 local look inputs are byte-identical to their source JPEGs. The
pinned F16 projector has 16-pixel patches, spatial merge size two and
no pixel overrides. The pinned server warns about grounding below
1,024 image tokens. That is a hypothesis about visual detail here.
Check the effective counts by paired differences in prompt usage.
No restart or global changes to the server.

## Scoring and decision

Freeze 117 answers before opening any formula keys for this comparison.
Use all the clean rows with list alignments on these four pages, across
all three presentations. Report coverage from the unmodified recogniser,
including rows with no predicted marks, and the number of unscored slots.
Use the H6 cleaned keys and position-ordered exact matching within a row
(LCS on expression lists after `fnorm`). Ignore a blank or a sole question
mark as an abstention. Count extra answers, missed formulas, total symbol
edits on each row's concatenated symbols and the same exact comparison
after ignoring letter styles. Report the rows with equal nonzero predicted
and true counts separately, also comparing fixed positions there. LCS can
overstate success on misplaced marks. Count calls and failures even for
unscored rows. Do not select or repair answers from any earlier arm.

Prediction for the large presentation is at least two more exact than
the thumbnail. To carry the setting forward require at least three more
exact than the thumbnail, at least four more than the unrelated strip,
and fewer symbol edits than the thumbnail. If it passes, retest on
separate development material before changing defaults.

## Replication

[Canvas search](token_canvas.py) · [Reader](slots.py) · [Checks](test_slots.py)

The sizing search came from the Sol image reviewer. It maximizes the
fraction of canvas covered by the original aspect ratio. An independent
source check of the pinned llama.cpp still-image sizing code covered
25 synthetic shapes and metadata settings. On the 39 real inputs preflight
predicts 6,183 merged embeddings for thumbnails (range 24 to 225) versus
39,913 for each larger presentation (975 to 1,072). All three use the
same lossy source and encoder quality. The frozen A1 projection hashes
are embedded in the reader.

```bash
umask 077
D=advice/adviser/44-local-qwen/h2
python -B "$D/slots.py" prepare --source "$RUN/readings" --data "$DATA" --out "$SLOTS"
python -B "$D/slots.py" read --source "$RUN/readings" --data "$DATA" --out "$SLOTS"
sha256sum "$SLOTS/frozen.json" > "$SLOTS/answers.sha256"
python -B "$D/slots.py" replay --source "$RUN/readings" --data "$DATA" --out "$SLOTS"
```

[Scorer](slot_score.py) · [Coverage tests](test_slot_score.py).
Use a separate scorer checkout. This replays all calls using the source
pictures and draft words before selecting the four reference blocks.

```bash
python -B "$D/slot_score.py" --source "$RUN/readings" --data "$DATA" --out "$SLOTS"
```

The coverage ceiling sums the smaller of the mark count and reference
formula count in each scored row. Rows with zero marks still contribute
all missed formulas. Wrong-row images are paired by physical order before
any row is filtered for reference availability.

## Result

[Counts](slot-counts.json) · [Score](slot_score.py) · [Run IDs](../runs.csv)

The larger presentation gave **five exact expressions out of 42**,
one more than the thumbnail. It fell short of both the prediction
of two and the adoption requirement of three. It beat the wrong
image by five and reduced total symbol edits by 20. Keep the
existing setting. In particular these data do not establish that
increasing image size will improve a full transcription.

| Strip | Exact on 30 / 53 / 89 / 118 | Exact | Other reading | Missing | Extra | Abstained | Symbol edits / 306 |
|---|---|---:|---:|---:|---:|---:|---:|
| Thumbnail | 1 / 1 / 1 / 1 | 4 | 27 | 11 | 0 | 5 | 155 |
| Enlarged | 1 / 1 / 1 / 2 | 5 | 22 | 15 | 0 | 9 | 135 |
| Different enlarged strip | 0 / 0 / 0 / 0 | 0 | 24 | 18 | 0 | 12 | 333 |

The 61 clean rows included 32 without formulas. A1 proposed 36 marks.
Even a perfect reading at each proposed position could match at most
36 of 42. One reference expression was on an entirely unmarked row.
The other five missing positions were on rows with too few marks.
The 25 rows with equal nonzero counts had 33 positions. Fixed-position
and sequence matches agreed there at 4, 5 and 0 respectively. Ignoring
letter style produced no additional exact matches overall. Eleven
other marked rows with 16 more positions have no score here.

All 117 requests completed in 730.2 seconds with two local slots,
no retries and no failed replies. The predicted visual token deltas
matched measured prompt deltas for all 39 triples. Prompt tokens
rose from 20,495 to 54,225. Aggregate output tokens were 18,096,
18,726 and 19,131 respectively. Enlargement used about 6.46 times
the original visual token count. The unrelated-strip
control suggests some dependence on the image, with few exact
recoveries. It cannot say which parts of the image were used.
