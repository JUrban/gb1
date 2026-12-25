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
