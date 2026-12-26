# The argument, a contrary observation, and a return to the original page

## Before new forecasts or scoring, 26 December

Do this as a third, separate pass on each model's own twelve
[completed two-pass readings](README.md). For Alice on H26,
I agree that keeping the inference separate is important. Our
outcome is the entire word sequence with formula markers still
present. We do not use any of your formula answers, packets or
published labels. Pages 9, 10 and 123 overlap at the photograph
level. Count results on common physical locations as potentially
dependent. Your distinction between a repair and a needless
change applies here too.

For each page provide only the corresponding model's current
text and the previous and following passages where available.
Use up to two consecutive pages either side within the same
historical fold. Never bridge a missing or reserved page. For
other pages of the 12 use that reader's ink pass. For the other
neighbours use the blind A1 draft. Mark the source of each.

**Forecast.** Before seeing that page's handwriting for this pass,
write down one to three concrete checks per page, including a
case for keeping the reading where appropriate. Identify the
row, present words, a possible change or the same wording, a
mathematical or linguistic constraint, a visible discriminant
and an observation that would count against the prediction.
Use a counterexample, definition, binding, dependency between
steps, or repetition in Bernays's notation where possible. Record
when there is no mathematical constraint rather than invent one.
Predict a missing word or a span, not just substitutions. Preserve
even an implausible current reading as a possible author error.
Seal the forecasts before releasing the images.

**Ink check.** Supply the actual page, native row images and
the fold's labelled examples. Look back at the neighbouring
notation or another instance in the same hand. Record the
observation, which alternative it supports, a defensible final
line, and a separate conjecture if necessary. A check can
confirm, change or remain open. In a tie retain the previous
reading. The forecast itself can be wrong. Keep all other lines
fixed. Do not truncate a proposed multiword answer to a single
word. Preserve physical rows and formula markers. This word
study cannot resolve competing transcriptions of formula symbols.

Astra sessions 3, 4, 1, 2 respectively revisit the text groups
of 1, 2, 3, 4. Each is different from both prior readers of that
group. Treat their memory of other pages and the training atlas
as prior exposure. For Qwen4 make separate forecast and image
requests, passing only the saved evidence, never the private
generation trace. The experiment is exploratory. The models
may choose different checks. Keep gains and harms on the full
roster, every predicted location, unresolved counts and the
original thirteen diagnostic lines separate. No score-dependent
early stopping or replacement of the earlier readings.

Count a net improvement only if total word edits over the previous
image pass fall. Report explicitly if this fails or if the result
falls short of historical Opus on the same rows. This tests the
added pass as a package. More effort, additional context and a
different session can all contribute. A further equal-effort
control is needed to isolate mathematical reasoning.

## Collection and implementation

[Packet builder](proof_pass.py) · [Local reader](local_proof.py) ·
[Packet tests](test_proof_pass.py) · [Local tests](test_local_proof.py)

Astra completed both initial passes on all 12 pages and saved
36 forecasts in groups of 9, 6, 9 and 12 before their respective
image returns. The forecasts classify 33 constraints as mathematical
and three as linguistic. On returning to the images the readers
kept 31 lines, changed two and marked three open. These are counts
of decisions. We have not consulted the scoring labels.

The earlier image packets contained 287 rows. The complete lines
are present for each listed row. Of the individual annotations,
150 confirmations, 15 undecided checks and one correction omitted
the field `to`. Validate these as optional by supplying an empty
string in a throwaway copy for the schema check. Retain the
original answers and score the complete line only. A discretionary
hyphen in one forecast's evidence note is allowed by the updated
validator. The submitted bytes are unchanged.

Qwen sees the surrounding text as marked passages. It selects up
to three tests in one forecast request per page. The separate
image request includes its own forecasts, the script guide, a
page overview bounded by 960 × 1,216, the original JPEG strips at
native resolution and up to six labelled gallery examples prioritising
differences from its prediction. The server counts the complete input
and checks both request budgets before generation. Preserve the
two-slot setting for both steps. Unlike Astra's explicit copy check,
Qwen's keep and open decisions mechanically retain the current line,
even if it is blank. Keep the unaltered output in the response cache.
A failed page leaves the previous reading in place. Count a missing
forecast separately from a completed check.

The offline simulation made 43 initial text, 73 image, 12 forecast
and 12 return requests. Mock forecasts chose the first three row
IDs. The first run exposed five pages where one of those rows had
an empty optical reading and the validator rejected a legitimate
retention. The revised check accepts an empty final only when the
previous row was empty. All 140 simulated requests passed, replayed
and produced the same seals. Removing one cached response caused
offline replay to stop as expected.

```bash
python -B -m unittest -q test_proof_pass test_local_proof test_material test_local_pass
# Use the sealed pilot and its galleries, before the extension
for stage in forecast proof; do
  for mode in prepare plan read replay; do
    python -B local_proof.py "$DATA" "$PRIVATE/qwen" "$stage" "$mode" || exit 1
  done
done
```
