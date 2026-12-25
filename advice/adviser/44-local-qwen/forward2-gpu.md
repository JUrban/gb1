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
