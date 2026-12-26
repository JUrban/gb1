# GPU capacity check before the five image studies

[Counts](vision-size.json) · [Reader inputs](vision_size.py) · [Checks](test_vision_size.py)

On 26 December between 00:33 and 00:35 UTC I sent each planned
request to the local token counter. All **2,324** first requests fit
with their full output allowances. They contain 4,428 image
appearances in 2,192 multimodal requests. The other 132 are
the text condition in H15. Each of the 680 possible retries in
the first study was also checked at its increased output limit.
The longest first prompt over all five was 2,874 tokens.
No generation or answer access was needed.

| Comparison | First requests | Image appearances | Prompt tokens | Minimum spare in one slot |
|---|---:|---:|---:|---:|
| [Displaced strip](rival-control.md) | 680 | 680 | 851,912 | 14,531 |
| [H15](h15.md) | 528 | 1,360 | 587,822 | 13,462 |
| [H15c](h15c.md) | 264 | 1,110 | 412,888 | 13,504 |
| [H19](h19.md) | 528 | 792 | 526,548 | 15,139 |
| [H20](h20.md) | 324 | 486 | 319,312 | 15,136 |

The 2,698,482 input tokens include repeated questions. These
are logical prompt volumes. Prefix reuse, image encoding and
response length will affect elapsed time. The displaced-strip
minimum includes the full retry reserve of 256 output and 256
reasoning tokens. All other studies allow 48 output tokens and
no reasoning. The H19 and H20 ordered request digests matched
those fixed before the keys. Each study still uses its original
reader revision, order and packet.

Reproduce with the [local server](runtime.md) and packets in
the linked protocols. The command needs the prepared question
directory for each, without any keys. Run from the repository root.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_vision_size test_h15 test_h15c test_h19_read test_rival_control)
python -B "$D/vision_size.py" control "$RIVAL"
python -B "$D/vision_size.py" h15 "$LETTERS"
python -B "$D/vision_size.py" h15c "$BLIND"
python -B "$D/vision_size.py" h19 "$OUTLINES"
python -B "$D/vision_size.py" h20 "$SET_B"
```

Check each body's SHA-256 in request order. The recorded digest
is SHA-256 of the compact JSON array of those lowercase hexadecimal
strings, without trailing newline. The slot has 16,384 tokens.
Successful sizing cannot establish that a reply will finish in
its output allowance, that a crop is sound or that the image
improves a choice.
