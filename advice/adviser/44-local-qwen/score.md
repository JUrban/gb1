# Paired scoring on the 1929/30 development pages

Run the evaluator from a workstation that has the inference outputs and the
repository's development score archive. Keep the score archive out of the reader's
input directory and runtime. It contains the official reference transcriptions.

```bash
/project/rocm-venv/bin/python advice/adviser/44-local-qwen/score.py \
  --readings RUN/passes/readings \
  --text RUN/passes/text/answers \
  --out RUN/local-qwen-text-score.json
```

For image answers, add `--image RUN/passes/look/answers` with the actual image
answer directory and use a new report filename. If the text pass was routed
through layout, point `--text` at the answers routed back to manuscript addresses.
The evaluation always includes pages 30, 53, 89 and 118, with 61 clean rows and
420 reference tokens. It reads four explicitly named page files per input
directory.

The readings must be the blind A1 page JSON. Every scored row's `lm_text` must
exactly match the archived A1 first reading. This check covers the first reading.
The historical score archive does not record the raw readings or alternatives
shown in the original run. The report includes SHA-256 digests of the readings
and answers used for the current run.

A text answer is the usual per-page JSON with a `page` field and a `rows` object.
Every listed row supplies `strict`, `best` and `changes`. Each listed image row
supplies `final` and `checks`. An unlisted row inherits its input reading. The
image stage uses that answer for both variants when it lists a row. Its unlisted
rows inherit the corresponding text strict and best variants. Every supplied
stage requires all four page files, including an explicit empty `rows` object
for a page with no changes. Missing pages or scored reading rows, duplicate
addresses and invalid answers fail the evaluation.

Word errors use the repository's global minimum-edit alignment on
whitespace-separated tokens, with the archived punctuation convention. The
error breakdown counts substitutions, deletions and insertions. Deletions include
omitted reference tokens. Paired comparisons report each row's distance change
and count wins, losses and ties for the whole set and for each page. The
comparison also counts the edits made to the baseline reading itself.

The formula diagnostic counts added and removed `¤` markers, including markers
attached to punctuation, and inferred moves across unchanged tokens. A missed
move can occur if there is no unchanged token between the positions. The report
records formula discrepancies against the reference and changes against each
paired baseline. The JSON report includes counts and addresses for every scored
row. The command prints aggregate counts to stdout.

Replay the baseline using only the archived development members.

```bash
/project/rocm-venv/bin/python advice/adviser/44-local-qwen/score.py --check-archive
```

The archived page answers reproduce the saved A1, prior strict, prior best and
prior image results exactly at 76, 52, 50 and 43 word errors, respectively. The
reference and baseline come from the members `a1_blind/score_text_dev.json` and
`a1_blind/score_look_dev.json` of
[`reports/correct_a1_blind_v1.tar.gz`](../../../reports/correct_a1_blind_v1.tar.gz).
