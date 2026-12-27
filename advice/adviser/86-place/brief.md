# Match the handwritten shapes

One writer produced all these marks. Each image shows one connected
piece of ink from a photograph. The longer side was scaled to a common
length. A stroke may be missing or a neighbouring mark may be attached.

Use `exemplars.png` to learn the three labels {LETTERS}.
Compare each numbered image in `items.png` with the examples.
The same images appear enlarged in `items/NN.png`.
Choose by shape alone. If a join, a broken stroke or ambiguity prevents
a decision, use `cannot tell`. Every item needs a response.

Return `answers.tsv`, one line for each number in order, without a
header. Separate these four fields by tabs.

1. Item number
2. One of {WORDS} or cannot tell
3. Confidence from 0 to 100
4. The distinguishing strokes, and any difficulty judging them
