# Can Qwen report whether a photograph reached it?

28 December, after looking at the results of [109](../109-qwen-signs/README.md)
and before any new inference. All 202 calls reported no image. Yet the
answers in the side fields alone recovered 13 of 16 printed controls
at native scale and ten enlarged. A possible explanation is that the
instructions defined when to use “unavailable” and never explicitly
said when to use “seen”. A model that always reports “seen” after a
prompt change would still make a poor availability check.

## One change and a negative control

Repeat the 101 **native** requests on the same local Qwen4 Q5_K_M
with the same token budget, seed, schema and user message. Append one
sentence to the system message specifying what to do when an image
is visible, including when its content is hard to read. Add a request
without an image for each distinct central letter. Use exactly the
same text and schema for these controls. Shuffle all calls and keep
them independent. No answer, status or explanation from 109 goes into
an input. The original task, photos, examples and counts are familiar
to the analyst. This is a diagnostic on development material.

After offline replay count seen, unavailable, invalid and unavailable
with definite sign decisions separately for real images, synthetic
images and missing images. I expect at least 90 of 101 images reported
seen and no more than one false “seen” among the ten missing images.
Check the native printed answers against the 14/16 threshold in 109.
Report the 85 manuscript readings and the same 55 contrasts and 17
equal pairs under the original abstention rule. Count the paired
changes on the same 85 sites relative to the exploratory side answers
in 109. Do not select different rules at different sites.

Do not change any transcription. All replies and images stay private.
