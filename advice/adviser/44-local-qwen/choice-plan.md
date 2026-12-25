# Can Qwen choose an existing line by number?

[Eligibility from actual displayed alternatives](visibility.md) ·
[Prior strict arms](budget.md) · [Real continuation trial](next.md)

Use all four familiar pages and all sixteen fold 0 target pages.
The procedure qualifies from the measured ceilings. Score against
the same two populations, 61 clean rows of 420 tokens and 97 of
545. These are development results. No target notebook or held-out
page in preparation, model input, selection or scoring.

## Procedure

Use only the original projected page files and instructions. On fold
0 retain the same uncorrected real continuation excerpt and notice.
Do not include the distant passage, any other reading, the full
hidden beam, prior strict answers, hints selected from the answers,
images, transcripts or editorial judgments. Retain the original
groups of eligible text rows as a **single page request**. Each row
offers its first reading and up to eight displayed alternatives,
with the raw trace as evidence and the first marked explicitly.
Only an option number can be returned. Keep rows outside the text
pass unchanged. Do not repair or normalize selected options beyond
the same detached formula punctuation rule and scoring conventions.

Use the local Qwen4 Q5_K_M model twice for each page. Present the
candidates in original order and in reverse order, renumbered from 1.
Alternate the initial order by page. Both prompts mark the same
recogniser favourite. Use the existing JSON grammar mechanism,
temperature zero, seed 4441, reasoning disabled, 768 output tokens.
No earlier model reply is supplied. Retry only a cutoff, once at 1536.
Record any unresolved failures and fall back to first on that page.
The primary selection switches only when both orders agree on the
same reading. Report the two single-order choices as controls.
This is a test of the **procedure**. The prompt, allowed answers,
number of requests and computation differ from the prior arms.

Use a separate local CPU process to run this short-answer test in
parallel with the AMD queue. Use the pinned llama.cpp build with
`--device none --no-op-offload --no-mmproj -ngl 0 -fa on -c 16384
-np 1 -t 12 -tb 14 --no-context-shift --cache-ram 1024 --jinja
--reasoning off`, offline and bound to loopback. Keep the CPU profile
separate. Report total generated tokens alongside input tokens and
wall time. Fewer generated tokens on different hardware cannot prove
an end-to-end speedup. Any later GPU deployment needs a separate
identity and replication.

## Decision fixed before inference

I predict the agreed choices save at least five errors over first
on each panel, with fewer harms than switching on original order
alone. Require at least five fewer errors per panel, no more than
three additional errors relative to prior strict per panel, and
at least 80% fewer generated tokens **including both orders** on
each panel before trying this as a rapid alternative on the GPU.
That means at most 69 and 191 word errors on the two panels.
For denominators use the prior 27,605 and 92,281 output tokens.
Report rates of agreement, switches, gains, losses and ties,
including unscored rows for agreement. Freeze both orders on all
twenty pages before checking answers. No tuning after the fact.

## Reproduction on the private inputs

Use the model and engine revisions from [readers.json](readers.json)
and the [ordinary server launcher](serve.sh) with the CPU options above,
the alias `gb1-qwen4-q5-cpu-choice` and loopback port 18766. Disable
accelerator visibility in this process only. Use separate private
directories. Copy the following 37 files into an empty packet.

* `INSTRUCTIONS.md` is the standard `config/corrector.md`.
* `pages/pNNN.txt` consists of the four text files from the
  [budget pilot](budget-plan.md) and sixteen from the near arm of
  [the continuation trial](next-plan.md).
* `continuations/pNNN.txt` consists of the sixteen near excerpts.

The plan checks 40 requests, 578 decisions and a maximum of 12,488
prompt characters. The reader needs no reference files.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_choice test_choice_eval)
for mode in plan read
do
  python -B "$D/choice.py" "$mode" --packet "$PACKET" --out "$CHOICE" || exit 1
done
sha256sum "$CHOICE/frozen.json" > "$CHOICE/answers.sha256"
python -B "$D/choice.py" replay --packet "$PACKET" --out "$CHOICE"
python -B "$D/choice_eval.py" --packet "$PACKET" --out "$CHOICE" --data "$DATA" --pilot "$RUN"
sha256sum --quiet -c "$CHOICE/answers.sha256"
```
