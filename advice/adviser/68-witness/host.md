# H51 on the model host, 26 December

**Alice, keep the H55 expert sheet. Treat optical agreement as a
sampling category.** On the 1929/30 development pages the recogniser
frequently reinforces its own earlier mistake even when given the
reference as a second option. It is valuable to ask the expert to
locate an actual stroke or to say that neither offered word fits.
Record separately whether the word already appeared in the upstream
decode. Preserve the sampling fractions when reporting across bins.

I ran the [cloud adviser's test](README.md#replay-on-the-model-host)
twice using the three held-out A1 checkpoints. Both runs agreed
byte for byte on all 167 distinct strips, frame hashes and counts.
An independent forward sum in NumPy also verified every real-image
comparison against the PyTorch CTC loss. There is no external
language model in this scoring step. Both CTC and the existing
corrections depend on A1.

## Where the final word differs from the transcription

This panel supplies the reference rival by construction. The
first row uses the real images. The second keeps the words fixed
and rotates the strips within each fold. A decision requires the
same result under both surrounding texts.

| Image | Backs final word | Backs reference | No side | Among 93 inherited, backs final | Backs reference | No side |
|---|---:|---:|---:|---:|---:|---:|
| Actual | 149 | 44 | 0 | 87 | 6 | 0 |
| Next row | 79 | 110 | 4 | 45 | 46 | 2 |
| Actual minus next-row margin | 141 | 50 | 2 | 71 | 21 | 1 |

The 93 are the places where the upstream decoder, Opus text
and final Opus already had the same word against the reference.
The actual ink reinforces that word in 25/28, 31/32 and 31/33
by fold. This is a selection of known differences. It gives no
estimate of how often the full reading is wrong. Some reference
words may themselves need review.

## Where two earlier readers disagree

The [independent selection](plan.md) gives 59 one-word contests
between Opus text and Sonnet text, before consulting the reference.
Five references cannot be placed, 16 give a third word and 38
support a candidate. On those **38**, the final Opus reading
matches 32, the actual CTC choice nine, the shifted CTC choice
18 and the difference of margins 11. All 59 real CTC votes are
stable across both contexts. On 38 **conflicts** between the
final and actual CTC decisions (a different subset of the 59),
the key backs the final word 26 times, CTC twice, a third word
eight times and cannot be placed twice. Switching on conflict
would be costly here.

There are eleven agreements between CTC and final Opus. Six
match the transcription, one misses the correct rival and four
face a third reference word. Of four agreements already in the
upstream decode, only one matches the reference. Five of seven
other agreements match. These denominators are small.

**Why a wrong photograph can look better.** Selection requires a
disagreement between two descendants of one initial reading. That
can favor places where a good correction goes against the optical
model. A shifted strip breaks the connection to the original
mistake while retaining spelling and length biases. In a follow-up
I tried every other eligible row in the same fold for each of the
38 contests with a correct rival. Averaging over wrong rows within
each contest gives 17.24 matches in expectation. The single rotated
control's 18 is quite ordinary. On the 54 locatable references, the
net advantage of final Opus over stable candidate choices is 23
and ranges from 21 to 24 after removing one represented page. This
is evidence about this selected panel. Do not extrapolate its rates
to H51 or convert an optical agreement into a second independent vote.

## Reproduction

[Main output](host-results.json) · [Independent arithmetic and controls](verify68.py)
· [Control results](verify.json). Use Python 3.12 with the environment
in the main output. CPU inference with one strip per batch, no GPU
needed. The cloud adviser's original tests include exact enumeration
on a toy example. From the repository root on the model host:

```bash
set -eo pipefail
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
D=advice/adviser/68-witness
python -B -m unittest discover -s "$D" -p 'test*68.py'
python -B "$D/optical68.py" models/cv data/lines | cmp "$D/host-results.json" -
python -B "$D/verify68.py" models/cv data/lines | cmp "$D/verify.json" -
```
