# Give the second reader the original strips

26 December. A difference from Opus emerged when auditing the
pilot. The local client shrinks every target to fit 1440 × 160
pixels, then encodes it again as JPEG. Opus could consult the
original strips. The local prompt also includes the original
shorthand, procedure and spelling guide but omits some of the
explanation of the evidence provided to the reader.

## Feasibility on the twelve pages

[Audit](native_size.py) · [Synthetic checks](test_native_size.py)

Verify each request against its receipt, the incoming original
JPEG against the sealed input and the resized image against the
previous transmitted bytes. Count tokens using the same local
server's multimodal input counter without generating a response.

Of 212 strips, 173 were reduced. Median retained pixel count
70.13%, minimum 19.65%. Across all strips, 27,516,235 pixels
reached the server out of 45,635,331 in the source files. The
vision encoder can resample the images internally as well. This
is a measurement at the client boundary.

| Variant | Requests | Input tokens | Peak including full reply allowance | Over 16,384 |
|---|---:|---:|---:|---:|
| Original local preprocessing | 73 | 189,899 | 9,198 | 0 |
| Send original strip bytes | 73 | 207,404 | 9,690 | 0 |
| Original bytes with additional reading guide | 73 | 224,924 | 9,930 | 0 |

## Plan before collecting replies

Use the original twelve pages only. Keep the same strict text,
three-row maximum, neighbour context, gallery, decoding, weights
and 2,048 reasoning budget. For every original request run three
fresh versions. **Repeat** the existing preprocessing, **native**
changes only target image bytes, **guided** adds an explanation
of field meanings, crop margins, scale and verdicts to native.
Rotate the order with equal representation of all six orders
to within one request. Preserve the same order within each
group, one client at a time. No other reader outputs are inputs.

Require complete offline replay before scoring. Failed requests
retain the strict reading. Primary comparison is native against
repeat on all 146 scored rows, 743 words. Compare guided against
native and repeat against the previous pilot as diagnostics.
Report net errors, savings and losses, exact rows spoiled, and
whether more of the 66 missing lexical occurrences are recovered.
Give the same row changes separately for reduced and unreduced
target strips. A neighbouring strip may also have changed in
the same request. The unreduced case still changes JPEG encoding.
Do not select a version by page. Keep existing pilot and
extension scores unchanged.

## Reproduction

Use the original pilot receipts and private output tree.
Run [native_size.py](native_size.py) at dfb9fd6 with the project
root, study directory and ledger as positional arguments. Write
the JSON output to `native-sizes.json` in the study directory and
verify an independent repeat is identical. Register as
`native12-inputs` before calling [native_read.py](native_read.py)
at 772d99a with the same arguments plus a mode.

1. `plan` verifies every request against both the original pilot
   and its measured token count.
2. `read` writes to `native-read` below the study directory.
   Each condition has its own requests, decisions and page files.
3. `replay` reconstructs each reply offline. Record the shared
   plan and seal as inputs to the three runs in the reader index,
   with the contents of each condition's folder as its outputs.
4. [native_score.py](native_score.py) takes the same three paths
   without a mode. Compare two runs byte for byte before registering
   the aggregate as `native12-words`.

A separate synthetic run returned blank final fields to all 219
real request shapes. The offline replay was identical. All three
conditions then matched strict reading scores across 146 rows,
743 words and 66 missing lexical occurrences as expected. This
tests the wiring and fallback.

## Result on 26 December

The [actual comparison](native-counts.json) completed all 219
requests and replayed all three conditions. Counts agreed in two
runs of `native12-words`. The unaltered two-pass pilot had 186
errors after ink, the new repeat 188. All versions start from
the same strict text with 190 word errors in 743 words.

| Output | Errors | Missing vocabulary recovered / 66 |
|---|---:|---:|
| Repeat | 188 | 5 |
| Native strips | 184 | 5 |
| Native with extra guide | 194 | 4 |

| Comparison | Better / tied / worse rows | Saved / lost edits | Exact rows spoiled |
|---|---:|---:|---:|
| Native against repeat | 4 / 140 / 2 | 6 / 2 | 2 |
| Of these, reduced in repeat | 3 / 98 / 2 | 5 / 2 | 2 |
| Unreduced in repeat | 1 / 17 / 0 | 1 / 0 | 0 |
| Guide against native | 2 / 138 / 6 | 2 / 12 | 2 |
| Of these, reduced in repeat | 2 / 96 / 5 | 2 / 11 | 1 |
| Unreduced in repeat | 0 / 17 / 1 | 0 / 1 | 1 |
| Repeat against earlier pilot | 2 / 140 / 4 | 2 / 4 | 2 |

Twenty-five rows with no image request tied throughout. The
page-resampling interval for the primary difference spans −1.54
to +0.27 percentage points. Neither image size alone nor the
extra guide improved recovery of missing vocabulary over repeat.
Leave the guide out of new trials.
