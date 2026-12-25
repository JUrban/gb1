# Let local Qwen choose shorter stretches

[The coverage calculation](segments.md) gives 217 errors with
perfect whole-line selection and 212 with independent choices
between shared words preserving the number of formula marks per
stretch. The main opportunity is the difference between the 299
errors from Qwen and 217 with perfect selection. Can the short
reader improve selection with explicit local alternatives?

## Procedure fixed before new evidence

Use the CPU server configuration of [the original run](forward2.md)
after the active CPU study finishes. Same GGUF, single slot, page
order, 25 development pages, packet, raw text, generation limit,
temperature zero, retry on length only, no reasoning and no
continuations. No prior Qwen answer, reference or judgment enters
the reader. Leave the GPU transfer intact. This is exploratory,
selected because of measured potential on these same pages.

Construct the protected branches of the registered [split](segments.md).
Use exact word sequences after the original spacing rule. Keep
the first occurrence of every distinct stretch in recognizer order.
Display fixed words once in a frame with numbered blanks. Display
the original first reading and raw trace once per target row.
Ask for one number per blank where a real choice remains. Represent
an empty stretch explicitly. Use the first option when a page
fails. Reconstruct in original sequence with single spaces between
tokens. No further normalization or postprocessing. Keep the 27
scored rows without targets fixed.

Measure on the same 189 rows and 1,093 words after sealing and
offline replay. Compare to 299 errors with complete-line forward
and 321 optical first. Report gross gain, gross cost, pages helped
and harmed, rows where the output differs from every **displayed**
option, their gain and loss, failures, prompt and generated tokens.
Keep the same 10,000 paired page bootstrap draws for descriptive
uncertainty. To advance require at least **five** fewer errors
than whole-line forward, more pages helped than harmed against it,
no failed calls and at most 50% more prompt tokens than 80,953.
Count recombination as independently promising only if answers
outside the displayed set save at least two net word errors versus
whole-line forward. Even success would still require an independent
page sample and a GPU test. No notebook or production change here.
