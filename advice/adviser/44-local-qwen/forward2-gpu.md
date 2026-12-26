# Do short Qwen choices survive the move to the R9700?

The [CPU run](forward2.md#results-on-25-other-pages) passed its
decision rule on development fold 2. Compare the GPU runtime on the
same 25 packets. All CPU results are known. This is a hardware and
serving check on the same weights and data, with no new claim about
accuracy on unseen handwriting.

## Fixed before any GPU submission

After the 173 notebook pages, the displaced-image control and the
separate fold 1 full comparator, give both GPU slots to this test.
Keep every byte of the original request body except for the local
model alias. Check equality by rendering both bodies and substituting
only the alias. Use a fresh cache. Keep the CPU projection, full-page
numbered grammar, forward ordering, fallback, spacing, 768-token
limit and one 1,536-token retry on length. Keep temperature zero,
seed 4441, no extra reasoning and no images. Check prompt size with
the local template before launching. No assistance from the
transcript, stored CPU choices or other notebooks. Do not query
both endpoints during inference.

Run 25 pages in physical order with up to two concurrent calls.
Record wall time for the inference loop including retries, excluding
load, preflight and offline replay. Archive raw cache hashes including
failed attempts. Do not use a resumed timing to satisfy a speed
criterion. Freeze all selections and replay against the packet and
the original CPU cache separately before looking at a reference.
Use all 334 eligible rows for text agreement. Give separate totals
for the 162 eligible scored rows, the complete 189 scored rows and
the 1,093 reference words. Report matched text, changes in each
direction, failed calls, prompt and generated tokens, and a paired
page interval for word error change. Include the one page without
reference words as in the CPU analysis.

Predict at least **95%** identical selected strings across the
334 decisions and no more than three extra word errors relative to
the CPU's 299. Require both, zero fallback pages and at least three
times the page rate of the original sequential CPU loop (2,088.4
seconds). Report elapsed speed as a comparison of these two serving
configurations on this host. Batch width, CPU contention and cache
state differ. If all conditions hold, test the short GPU procedure
against a separately registered full GPU comparator. Keep the
notebook readers unchanged.

### Serving check

[GPU wrapper](forward2_gpu.py) · [Transport and integrity checks](test_forward2_gpu.py)

On this host the GPU template counted 80,953 prompt tokens, the
same total as the 25 CPU submissions. The largest uses 4,519 tokens.
Every body was checked for equality after substituting the alias,
including every hypothetical retry. Replay of the existing 25 CPU
pages still passed after adding an explicit expected alias to the
shared client.

Use the CPU packet and its original input seal. The new GPU output
directory must be empty. Use the same [local server](runtime.md)
as the full comparator. Sizing and offline replay do not generate
answers.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_forward2_gpu test_forward2 test_choice)
sha256sum --quiet -c "$PRIVATE/inputs.sha256"
python -B "$D/forward2_gpu.py" size --packet "$PACKET"
python -B "$D/forward2_gpu.py" read --packet "$PACKET" --out "$GPU"
sha256sum "$GPU/frozen.json" >"$GPU/answers.sha256"
python -B "$D/forward2_gpu.py" replay --packet "$PACKET" --out "$GPU"
sha256sum --quiet -c "$GPU/answers.sha256"
sha256sum --quiet -c "$PRIVATE/inputs.sha256"
```

### Paired scoring

[Scorer](forward2_gpu_eval.py) · [Threshold and resumption tests](test_forward2_gpu_eval.py)

Check each raw ledger entry before scoring. The numerator for
agreement includes matching changes and matching first choices.
`cpu_only` counts CPU switches when GPU kept first and `gpu_only`
the converse. `different_switches` counts two different changes to
the same initial string. A positive paired saving favours the GPU.

```bash
(cd "$D" && python -B -m unittest -q test_forward2_gpu_eval test_forward2_gpu)
python -B "$D/forward2_gpu_eval.py" --packet "$PACKET" --original "$CPU" \
    --accelerated "$GPU" --data "$DATA" >"$GPU/counts.json"
```

## Result on 26 December

[Paired counts](forward2-gpu-counts.json) · [Conditional follow-up](full2.md)

**Missed by one matching selection.** The short GPU reader returned
identical text on 317 of 334 targets (94.91%). The 95% threshold
requires 318. Of the 17 differences, nine switched away from the
optical first reading on CPU only, six on GPU only, and two switched
to different alternatives on both. Among 162 scored targets, 153
matched, with four, three and two differences respectively.

| Loop | Time in seconds | Prompt tokens | Generated tokens | Word errors |
|---|---:|---:|---:|---:|
| Optical first | | | | 321 |
| CPU sequential | 2,088.4 | 80,953 | 2,563 | 299 |
| R9700 two slots | 57.405 | 80,953 | 2,119 | 297 |

The R9700 configuration processed these 25 pages 36.38 times as fast.
All calls succeeded without retries or fallbacks. Over 189 scored
rows with 1,093 reference words, GPU saved five errors and introduced
three against CPU. GPU improved three pages, worsened one, and tied
20, with one page unscored. The paired change in word error percentage
points saved was 0.183 (page resampling interval −0.177 to 0.527).
Against optical first, GPU saved 29 and introduced five, improving
12 pages and worsening one. The saving was 2.196 points (1.233 to
3.153). No hardware-specific accuracy advantage follows from this.
Concurrency, library backends and cache state changed together.

Both evaluations agreed byte for byte. A separate recount using
the saved selections and a second edit-distance implementation
matched all three error totals and both agreement counts. The GPU
is a useful fast reader. Preserve its separate runtime identity
and avoid substituting it for an earlier CPU pass in a reproduction.
The extra full run on these pages was skipped.
