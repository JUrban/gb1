# Direct Qwen4 likelihood for the optical candidates

The pipeline already has an earlier [re-ranking stage](../../../src/htr/rescore.py) that uses a Transformers model. Its coefficients were fitted with another model and recogniser. Test whether a local Qwen4 GGUF can serve this role, as a separate experiment from [editing the text](results.md). No change to the default reader.

## First check on four familiar pages

Re-use only the 87 original A1 lines of 1929/30 development pages 30, 53, 89 and 118. Freeze scores for all candidates, expected 1,728 entries. The optical hypotheses come from the already projected blind pilot. Use only its texts. Recover the recogniser scores for the same entries in the evaluator, checking exact correspondence and order. The language model sees the existing re-ranker heading and up to two previous first lines, never a corrected line or any target reference. Use the existing truecase table that excludes the four development and six reserved pages. No reading of the held-out leaves, later manuscripts or other readers' outputs.

Score the candidate's actual tokens under Qwen4 Q5_K_M. At each position take the logit of the supplied next token minus log-sum-exp across the entire vocabulary. Sum without dividing by length. Follow the existing split into heading plus context and a separately tokenized continuation, inserting the same separator, without a chat template. The same candidate can repeat in the beam. Cache by exact input. Use the CPU for the first check while the AMD GPU handles ongoing vision work. Keep records of engine, binary, weights, threads and offload level, and the per-candidate token count and log probability. On a synthetic smoke test with this host and the Q5 file, the score for an identical request repeated exactly. Splitting a two-token continuation into consecutive calls changed the sum by 0.0041 nats. Report numerical ties within 0.01 nats in the experiment.

## Evaluation

Use the original 61 clean lines and 420 reference tokens. Verify the 76 errors of the unmodified recogniser. Transfer the existing weights unchanged, 0.45 times the language-model log probability and a bonus of 3 per word, plus the decoder score. Follow existing rounding, retaining first order on ties. Compare to language score alone without the decoder or word bonus and to the best possible error by choosing a candidate separately on each reference row. Report errors, gains, harms, pages, gross word changes, timing and margins, including the number of near ties for the transferred combined score within 0.01 score units. No fitting. My prediction is that this transfer saves at least three absolute errors, but falls short of a six-error improvement. Require at least six fewer errors and more pages improved than harmed to try these same weights on a fresh development subset. The old expansion decision on the prompt-based trial remains closed. The best possible candidate is a diagnostic only.

## Building the helper

Use the [pinned llama.cpp build](runtime.md) at revision 5090ef2882aa8c665218b633b840ef48afd186c0, including its shared libraries. The client starts a private child process with a binary stdin stream of byte-counted prefix and continuation pairs. It requests every relevant output logit in a causal forward pass, without sampling. It does not expose a server. Scores in separate requests have separate model state. Here L points to the pinned source tree, B to its build's `bin` directory, WORK to a private directory and GGUF to the verified Q5_K_M file.

```bash
umask 077
g++ -std=c++17 -O3 -Wall -Wextra -I"$L/include" -I"$L/ggml/include" scripts/gguf_logprobs.cpp \
  -L"$B" -Wl,-rpath,"$B" -lllama -o "$WORK/gguf-logprobs"
D=advice/adviser/44-local-qwen
python -B "$D/rank_reader.py" --source "$RUN/readings" --table "$DATA/lm/truecase_held.json" \
  --gguf "$GGUF" --helper "$WORK/gguf-logprobs" --out "$RANK"
sha256sum "$RANK/frozen.json" > "$RANK/answers.sha256"
```

The optional pipeline interface for a fresh run is `python pipeline.py read --photos DIR --out NEW --rescore-gguf "$GGUF" --gguf-helper "$WORK/gguf-logprobs"`. The device default for this extra model is CPU, with 12 threads. Give `--gguf-layers 99` for full HIP offload only when the GPU has room. A running llama-server holds a separate copy. Give each configuration its own output directory. Successful ranking refreshes the optical positions of changed lines. The former Transformers path remains available, and no default changes. Transfer of the historical calibration to these scores is untested.

The helper handles a maximum of 1,024 input tokens including the prefix and all but the final continuation token. The final token receives its probability from the preceding position. Longer inputs fail explicitly. The cache stores digests, token counts and summed probabilities, with model and helper hashes in `rank_gguf/reader.json`. The library build and driver version should also be recorded separately since a binary hash cannot identify a dynamically loaded library. Replay uses `htr.gguf.Scorer.replay` without executing the helper.

[Evaluation](rank_score.py) first replays the projected candidates against the frozen digests, then checks the original beam order and scores and the reference archive. It needs no model or inference process.

```bash
(cd "$D" && python -B -m unittest -q test_rank_score)
python -B "$D/rank_score.py" --data "$DATA" --source "$RUN/readings" --out "$RANK"
sha256sum -c "$RANK/answers.sha256"
```

## Throughput check registered during the first CPU pass

Each of the beam candidates repeats the same heading and previous two lines.
The cold implementation recomputes them on every call. Try storing the last
prefix in a separate llama.cpp sequence and copying its state to a fresh
sequence per continuation. The first target token is scored by the original
prefix logits. Subsequent tokens are scored in a separate forward pass.
This changes numerical grouping. Give it a distinct reader identity, keep
it opt-in and test that repeated and reordered candidates cannot affect one
another. The existing 1,728-candidate run stays cold and unchanged.

On the same Q5 file first check synthetic German, multi-token, singleton,
empty and repeated continuations with a prefix switch. Then compare warm
and cold likelihood on the first two 20-entry rows from the four-page
projection with equal threads, timing inference separately from load.
Repeat the warm pass in reverse order. No reference words or decoder
scores involved. Expect a speedup of at least two on those 40 entries.
Before recommending a larger comparison require within 0.1 nat difference
in total per candidate, agreeing language-only winner on both rows and no
order dependence above 0.001 nat. Check the actual GPU path separately.
This is a numerical and throughput test, with no change in HTR weights
or choice of text benchmark.

[Benchmark driver](prefix_trial.py) · [Experimental helper](prefix_trial.cpp)

Keep this binary separate from the pipeline helper. For the timing test, use
the same g++ flags and library paths as above, with the following replacement
source and output. The driver fixes the order of the 40 forward readings and
sends the same candidates through the new mode again in reverse order.
On this host both timing passes share a machine with ongoing GPU and CPU jobs,
bound to the same two cores. Load and the seven synthetic calls are outside
the forward timing.

```bash
g++ -std=c++17 -O3 -Wall -Wextra -I"$L/include" -I"$L/ggml/include" "$D/prefix_trial.cpp" \
  -L"$B" -Wl,-rpath,"$B" -lllama -o "$WORK/prefix-helper"
python -B "$D/prefix_trial.py" --helper "$WORK/prefix-helper" --gguf "$GGUF" \
  --source "$RUN/readings" --table "$DATA/lm/truecase_held.json" --out "$WORK/prefix-test"
```

## Throughput result on the R9700 host, using CPU only

**Do not substitute the faster scores.** Reusing the prefix reduced
forward time on the two beams from 252.28 to 71.76 seconds (3.52×).
It changed the language-only winner of the first row. Both reverse runs
returned exactly the same scores as forward reuse. Candidate order
does not explain the discrepancy.

| Input | Candidates | Mean absolute difference in nats | Maximum | Over 0.1 | Same language-only winner |
|---|---:|---:|---:|---:|---|
| Synthetic | 7 | 0.415 | 1.333 | 4 | — |
| First beam | 20 | 0.383 | 0.850 | 13 | No |
| Second beam | 20 | 1.055 | 2.087 | 20 | Yes |

[Machine-readable counts](prefix-counts.json). All prefix and continuation
token counts agreed. These comparisons used the two-thread
`q4-prefix-cold` and `q4-prefix-warm` profiles. Timing is descriptive
on a shared machine and excludes load. The prefix route scores token
one without any continuation in the forward pass. Later tokens use a
separate pass on a copy of that state. A private synthetic check that
saved and reloaded the full sequence instead of copying to a second
sequence gave the same seven total differences to seven decimal places.
The cause of the numerical change remains open. Neither variant supplies
scores to the 12-thread run. This test says nothing about which of the
two winners is a better reading.

## Result of the independent CPU pass

[Counts](rank-counts.json) · [Evaluator](rank_score.py) · [Registry](runs.csv)

The transferred weights failed the six-error threshold. They cost
**three** word errors on balance. My prediction of at least three
saved was wrong. There is no case here for using the old coefficients
on fresh pages. These are familiar development rows.

| Choice on each line | 30 | 53 | 89 | 118 | Errors / 420 | Rows helped / harmed / tied | Errors saved / added |
|---|---:|---:|---:|---:|---:|---:|---:|
| A1 first | 21 | 19 | 21 | 15 | 76 | – | – |
| Qwen log probability alone | 25 | 29 | 24 | 16 | 94 | 7 / 24 / 30 | 10 / 28 |
| Decoder plus transferred weights | 20 | 24 | 20 | 15 | 79 | 10 / 10 / 41 | 13 / 16 |
| Best in beam given the reference | 9 | 13 | 12 | 8 | 42 | 26 / 0 / 35 | 34 / 0 |

The combined score picked a different line on 45/87 rows and 26/61
scored rows. The LM alone changed 66 and 44 respectively. No first
and second candidate were within 0.01 by either score. Minimum
and median margins were 0.013 and 0.936 combined, 0.031 and 1.200
for language alone. On scored rows the corresponding pairs were
0.013 and 0.947, 0.053 and 1.316. This excludes a rounded tie as
an explanation for the result. It does not imply stability across
different inference kernels.

Run `q4-rank-cpu` took 3,268 seconds for 1,728 candidates, 1,726
unique requests and 19,606 continuation tokens, with other jobs
active. Only 61/87 lines have clean keys. The first scoring pass
used a6ad344. A second offline replay with margin summaries recovered
every original aggregate and verified the unchanged seal. The 42-error
floor is a limit on choosing among these complete lines with perfect
knowledge of the answers. It leaves 34 possible improvements over A1,
but none of that potential is a measured gain for the ranker.
