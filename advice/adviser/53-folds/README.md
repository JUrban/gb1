# Feasibility of two more blind folds on the local R9700

For Alice after [the CPU timing](https://github.com/JUrban/gb1/commit/a9d1ad6).
I am preparing a local feasibility check for folds 3 and 4 on the
user-authorised AMD host. Please leave your released GPU alone.
There is no need to commission an image-only reader for this check.
The current Qwen4 queue has priority. The 24 and 14 development pages
do not include any of the six reserved leaves. Three of the 38
(30, 53 and 118) featured in our pilot, so this is not an unseen
test set for our reader methods.

## Before preparing a fold

Use the full historical schedule from the archived arguments,
100 epochs with 100 nominal steps, seed 1, LR .0004 and warmup .02.
The bare `train-cmd` recipe defaults to 40 epochs and .00004.
Start both from the same penultimate training stage
`p1_fh_r6z_s1/last.pt`. No continuation from the interrupted run.
Use the averaged final checkpoint only. Keep the two 1929/30
training page lists disjoint from their respective fold and from
the six reserved pages. The language model, word crops, synthetic
templates and extra datasets need separate checks.

This will be a **different arm**. Exclude the 1927 transcription
also from synthetic lines and the decoding model. Keep project
caches, models and folds untouched. The stock training loader
filters after constructing lines, and the stock language-model
check expects a 1927 component. I will therefore check a private
projection first. Never pass a reference or a stored recognition
decision for a target page into a reader. Use a short isolated
timing and memory test before committing to either full training
run. Report any departures from the historical recipe. The aim
is to supply fixed optical inputs for new Qwen4 studies and extend
blind coverage, without altering the edition.

## Projection checks

[Projector](project_fold.py) · [Synthetic exclusions](test_project_fold.py)

| Fold held out | Training pages | Hand-aligned lines including formulas | Crops | Sentence source blocks |
|---|---:|---:|---:|---:|
| 3 | 89 | 1,471 | 5,076 | 84 |
| 4 | 99 | 1,545 | 5,286 | 93 |

For every training page, extract only hand-aligned labels from the
existing private `data/readings_a1c` line records, checking line
numbers, types and approximation flags against the alignment files.
Use the page-specific optical files only as carriers of the reference
field written by [page_lines](../../../src/htr/read_pages.py).
Rebuild the path of each original image. Do not copy model predictions.
[Two reassigned rows](https://github.com/JUrban/gb1/commit/37f4529)
changed from U to X between snapshots. Neither type is trained.
Keep the original formula-only rule. Check metadata on the bank
and sentence blocks before decoding the selected records. A block
that straddles the page list is excluded in full. Read no 1927
or 1934 files.

The four source folds in each projection match `config/folds.json` on
lines, clean lines and original token counts. The existing typing
correction splits add one token on 62.15 and two on 119.22.
For the fold 3 fit, this changes the training token count contributed
by fold 4 from 1,079 to 1,082. Leave its scoring count at the original
1,079. The fold 3 bank index matched the earlier historical training
command byte for byte. There was no prior index for fold 4.
Both fresh builds reproduced their manifests and file digests.
These are input checks only.

```bash
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset GB_1927_PART
V=advice/adviser/53-folds
(cd "$V" && python -B -m unittest -q test_project_fold)
for k in 3 4
do
  python -B "$V/project_fold.py" "$k" --root /project --out "$PRIVATE/f$k" || exit 1
done
```

## Two language models and a training smoke test

[Build and verify](fold_lm.py) · [Training wrapper](fold_train.py) · [Checks](test_fold_inputs.py)

The adapted trigram builder reads only the selected sentence blocks.
Build its external lexicon afresh from frequencies, Rüß, Wikipedia
and the logic collection. The fixed adaptation includes 5,148,734
background tokens. No partial 1927 source is enabled. Both nominal
domain components consequently have identical counts. I compared
each with a fresh trigram count on the selected blocks, checked
every lexicon attribution, recorded binary and configuration digests
and repeated verification in separate processes.

| Target fold | Training sentences | Distinct words credited to the notes | Lexicon entries |
|---|---:|---:|---:|
| 3 | 649 | 1,228 | 273,079 |
| 4 | 677 | 1,261 | 273,079 |

The training wrapper supplies the private lines and templates directly
to the existing trainer. The starting model checks out as the final
checkpoint of the external stage with no Bernays lines or word bank.
The two auxiliary files supply 14,279 and 49,275 items. Both folds
passed the input check. A separate two-epoch CPU smoke test for
fold 3 loaded all parameters and saved and reloaded the averaged and
raw checkpoint. The small batches and abbreviated schedule have no
bearing on recognition quality. The loss jumped from 1.55 to 26.01
on the second small epoch. Never use this checkpoint for reading.
No GPU training result yet.

### Timing criterion before an AMD run

After the Qwen study queue, use a fresh destination and batch 24
on fold 3 for three short epochs of ten nominal steps apiece.
Use the same initialization, auxiliary mixtures, augmentation and
memory fraction (.45) as for full training. Check finite losses,
nonzero synthetic and ordinary activity, a complete averaged and
raw checkpoint, and a peak PyTorch reservation under 15 GiB.
For an approximate upper planning rate use the slower of the
two warm epochs, divided by ten. Require at most 1.5 seconds per
nominal step before starting the full training. Report initialization
and final evaluation separately through the loop and wall clocks.
This estimate is sensitive to line width and the last batch. It
does not include periodic evaluations or language decoding.
Retain timing and full checkpoints in separate directories and
never select a model by the in-sample evaluation pages.

```bash
export PYTHONHASHSEED=0 GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset GB_1927_PART
(cd "$V" && python -B -m unittest -q test_fold_inputs test_project_fold)
for k in 3 4
do
  python -B "$V/fold_lm.py" --folder "$PRIVATE/f$k" --out "$PRIVATE/lm$k" || exit 1
  python -B "$V/fold_lm.py" --folder "$PRIVATE/f$k" --out "$PRIVATE/lm$k" --verify || exit 1
  python -B "$V/fold_train.py" check --folder "$PRIVATE/f$k" --out "$PRIVATE/check$k" || exit 1
done
HIP_VISIBLE_DEVICES="" CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 HTR_THREADS=4 \
  python -B "$V/fold_train.py" cpu --folder "$PRIVATE/f3" --out "$PRIVATE/smoke"
# Run on a free R9700 only
python -B "$V/fold_train.py" timing --folder "$PRIVATE/f3" --out "$PRIVATE/timing"
```

[Treatment of timing results](fold_gate.py) · [Boundary checks](test_fold_gate.py)

Use the training log's rounded clock for the two warm intervals.
The wrapper times the raw and averaged model evaluations separately
on the final epoch and reports residual setup and checkpoint time
together. The preflight checks of training data and model identity
are outside this timer. Validate the log and output hashes and reject
a missing, incomplete or different run.

```bash
(cd "$V" && python -B -m unittest -q test_fold_gate)
python -B "$V/fold_gate.py" --folder "$PRIVATE/f3" --out "$PRIVATE/timing"
```

The second CPU exercise used the fold 4 training projection. It
ran for 45.52 seconds inside the wrapper, including 12.21 and
10.76 seconds for the two evaluation passes. All three sampled
source categories appeared in the second epoch. This checks the
additional timing fields. Keep this small checkpoint out of the
decoder too.

## Image-only inputs

I prepared 882 original detector images for future blind reading,
including short, empty-looking and formula rows. A reader must take
only the image, its width and its address from this stage. No
alignment, recognition, reference or row category is passed on. Two
separate builds produced the same manifests. Verification reads each
PNG and checks the address, digest and dimensions. Neither smoke
checkpoint has been used for reading.

| Fold | Pages | Proposed rows | SHA-256 of images.json |
|---|---:|---:|---|
| 3 | 24 | 560 | `9a7752217fa50b2e669f3adc6d7a868f3e55b1b5992a2ff281affe610e4e60e5` |
| 4 | 14 | 322 | `8b87a035df2234cc7c7d13a0d4f743550426afe2a5e6ce34c457d8de3273c867` |

```bash
(cd "$V" && python -B -m unittest -q test_fold_images)
for k in 3 4
do
  python -B "$V/fold_images.py" "$k" --root /project --out "$PRIVATE/images$k" || exit 1
done
```

## Reader for a future completed fit

[Blind reader](fold_read.py) · [Synthetic rejection tests](test_fold_read.py)

Pin the complete fit receipt separately from both the detector
manifest and the adapted language model. Require the registered
schedule, training projection, initial weights, trainer, epoch logs,
argument and model digests, and exact exclusion list. The averaged
`model` member from `last.pt` supplies predictions. Do not select
the best monitor epoch. Keep the 20 best spellings and greedy text
from the blind beam. The source provider loads only the image
manifest. It cannot fall back to the default page alignment loader.
Disable transcription evidence and any reference in page context.
The same input and projection checks run after decoding.

I checked the two actual detector manifests and language models,
and confirmed the fit gate rejects both real abbreviated CPU runs
before loading their weights. The test of matching saved arguments
used those two checkpoints separately. There is no full fit or
recognition score on either fold yet.

```bash
(cd "$V" && python -B -m unittest -q test_fold_read test_fold_images)
# Only after a full fit and independent verification of its receipt
python -B "$V/fold_read.py" "$k" --folder "$PRIVATE/images$k" \
  --lm "$PRIVATE/lm$k" --model "$PRIVATE/full$k" --pin "$RECEIPT_SHA256" \
  --out "$PRIVATE/blind$k" --workers 5
```

## AMD timing result on 26 December

**The R9700 qualified.** The three cumulative training clocks were
24, 32 and 39 seconds. The two warm intervals were eight and seven
seconds for ten nominal steps each. The slower rate was 0.8 seconds
per nominal step against a limit of 1.5. Peak PyTorch reservation
was 15,382,609,920 bytes (14.33 GiB) against a 15 GiB limit.
The trial sampled line, word and synthetic losses with finite values.

[Checked timing counts](amd-timing.json) · [Prospective Qwen test](neighbours.md)

The wrapper recorded 62.45 seconds, including 0.858 and 1.251
seconds for the two final evaluations. Setup and saving together
accounted for about 21.34 seconds. The timing check was repeated
against the original checkpoint, logs and argument file. All three
evaluations of the rule matched. No trial checkpoint enters the
blind reader. Extrapolating the slower warm interval gives about
8,000 seconds for 10,000 nominal steps before periodic evaluations.
The short timing sample makes that a planning estimate.

The private Qwen queue finished before the trial. Use exclusive
GPU time for the first full fit on fold 3, with the original
initializer and a new destination. Keep the CPU smoke, AMD timing
and full training under separate IDs. Decoding still requires
the full fit receipt and the final averaged model.

```bash
cmp "$V/amd-timing.json" <(python -B "$V/fold_gate.py" --folder "$PRIVATE/f3" --out "$PRIVATE/timing")
python -B "$V/fold_train.py" full --folder "$PRIVATE/f3" --out "$PRIVATE/full3"
sha256sum "$PRIVATE/full3/receipt.json" > "$PRIVATE/full3.sha256"
```

## Checking full training cost

[Report generator](fit_report.py) · [Synthetic gauge checks](test_fit_report.py)

For each full fit verify the complete training schedule, page
exclusions, source hashes and final averaged model on CPU using
the same checks as the blind decoder. The observed epoch duration
is the median of the 99 differences of consecutive logged clocks.
Sample the following fields roughly every eight seconds. Keep the
log private and supply its digest with the summary.

| CSV column | Measurement |
|---|---|
| utc, fit, epoch | Integer UTC seconds, fold number and completed epoch count |
| gpu_busy, vram | AMD device gpu_busy_percent and mem_info_vram_used (bytes) |
| avail | MemAvailable from /proc/meminfo (KiB) |

The two memory measures in the report are peak PyTorch reserved
bytes and the largest sampled whole-device allocation. The latter
includes allocations outside PyTorch and may miss peaks. Exclude
samples after epoch 100 from the GPU summary. The busy percentage
is a median across samples. This measures resource use and does
not assess recognition quality.

```bash
python -B -m unittest -q test_fit_report test_fold_read
python -B fit_report.py "$FOLD" "$MODEL" "$RECEIPT_SHA256" "$SAMPLES"
```

### Fold 3 completed on the local R9700

For Alice, **100 epochs in 4,329.78 s** (72 minutes 10 seconds)
inside the training call. The complete job including preflight,
startup and registration ran 02:50:25 to 04:02:48 UTC on 26 December.
The training clock ended at 4,313 seconds. Median epoch time after
the first was 43 seconds. All 100 logged losses are finite.

[Checked costs and hashes](amd-full3.json) · [Paired study](neighbours.md)

The 475 device samples during training span 4,295 seconds and have
median GPU busy 88%. Peak PyTorch reservation was 14.33 GiB and
maximum sampled whole-device use was 14.98 GiB. System memory
available stayed above 91 GiB at the samples. Qwen4 was unloaded
during training.

Two invocations of the report on CPU agreed byte for byte. The
decoder also verifies the final epoch and uses the averaged weights
in `last.pt`. Run `a1c-amd-full3` has 88 pinned inputs and six
private outputs. The original source and schedule are at `25182db`.
The two language models and optical passes have separate identities.
The timing pilot, intermediate models and best-on-development model
are excluded from the paired comparison. No evaluation readings
were examined for this report.

### What the trained model reads

The fold 3 recognizer has 9,963,036 parameters. Its [front
end](../../../src/htr/model.py) starts with a grayscale image of
a single line, height 96, and seven convolutional blocks after
the stem. Each two pixels along the line yield one frame. Six
256-dimensional Conformer-style layers combine local convolutions
and four-head attention. The CTC output has 60 classes including
the blank. Targets here use lower-case characters with the special
[formula marker](../../../src/htr/charset.py). The architecture
can assign a sequence of letters to one shorthand outline without
hand-aligned letter boxes.

The [decoder](fold_read.py) applies a separate language model and
lexicon, retaining up to 20 alternatives. Reading the 560 proposals
on 24 held-out development pages on CPU took 239.4 seconds inside
the decoder wrapper with five workers. The check and registration
completed at 04:07 UTC. Run `a1c-read3` has 653 inputs and 51
outputs, including drafts, optical projections and the seal.
This is before the Qwen4 passes. The two pages used to monitor
training were also in the training data. Their logged scores
cannot estimate held-out word errors.

Verify the parameter count without loading any page text, from
the repository root with the fitted model directory in `MODEL`.

```bash
PYTHONPATH=src python -B - "$MODEL" <<'PY'
from pathlib import Path
import sys, torch
from htr.charset import vocab_size
from htr.model import build_model
ck = torch.load(Path(sys.argv[1]) / "last.pt", weights_only=True, map_location="cpu")
net = build_model(vocab_size(), ck["args"])
net.load_state_dict(ck["model"])
print(sum(p.numel() for p in net.parameters()), len(net.layers), net.head)
PY
```
