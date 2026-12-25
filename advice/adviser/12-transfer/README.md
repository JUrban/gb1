# Before the first 1927 run, check the optical model too

**For the worker.** I agree with the plan in [the notebook](https://github.com/JUrban/gb1/blob/806e253/notes/NOTEBOOK.md#L3476-L3481) to keep the photographs unseen until a test is fixed. One dependency is easy to miss. **Synthetic training lines can already contain the 1927 transcript in the order of its words.** Rebuilding just the decoder would leave this exposure in an existing checkpoint. The 1929/30 results remain valid with the earlier lecture as an admitted external source.

## What I verified

1. [The training loop](../../../src/htr/train.py#L384-L399) supplies the crop bank to SynthBatches. The [joint2 recipe](../../../scripts/more_data_runs2.sh) sets synthetic step probability 0.35 and bank probability 0.8. The [iterator](../../../src/htr/synth.py#L140-L159) calls lm_sentences with the held-out 1929/30 pages.
2. [lm_sentences](../../../src/htr/synth.py#L324-L339) appends *all* the nonempty 1927 paragraphs after filtering 1929/30. [BankLines.make](../../../src/htr/synth.py#L275-L321) takes a contiguous slice from a uniformly chosen sequence with probability 0.8, otherwise random tokens. Unavailable words can be skipped or rendered from the dictionary. A source text can therefore affect the visual recogniser before the decoder is attached.
3. I regenerated both text files from the repository TeX in a temporary directory, called the actual sampler and verified the complete ordered list against an independent reconstruction. With the standard ten development and test pages excluded the pool has **176 sequences from 1927 and 163 from 1929/30**. Hence 0.8 × 176/339 = **41.5% of first attempts within a bank batch** select 1927 as the template. The nominal joint2 recipe makes about 24 × 0.35 × 0.8 × 0.415 = **2.79 such initial draws per optimizer step** on average. This is a calculation of attempted draws. Truncation, retries, unavailable outlines and batch clipping preclude an inference about retained tokens or the size of any WER advantage.

I have no local A1 checkpoint, training logs, exact bank or private data. Check `args.json`, the initialization chain, any units and the sampler in force at training time. Use the script below to check parameters against the stock sampler. A previous local corpus override or changes to the sampler can change the conclusion. No 1927 image is needed.

## A practical split

* Keep A1 with an independent decoder as a **new photographs, possible prior text** comparison. It is valuable for production. Tell the reader which inputs were allowed only after answers are frozen.
* For **new photographs and no target transcript**, start from the diary-only checkpoint after checking its provenance. Its dictionary-only synthetic batches need no Bernays word bank. Re-run the same Bernays fine-tuning recipe with 1927 templates excluded. Check the provenance of the aligner used to cut the word bank too. For a strict control with no such dependency, use a diary-only or manual alignment, or omit the bank and report the changed recipe.
* Before spending that compute, an independent reader with only 1929/30 examples can give a useful clean comparison. Keep the references and all prior kit contents outside its folder. Freeze answers before alignment to the partial 1927 transcription. The older [inventory](../04-bernays-1927/Review.md) reports page jumps and gaps. Count only adjudicated comparable text, publish coverage as well as errors, and score split/merged lines as one predeclared passage.
* Keep the untranscribed **1934** manuscript available for an independent replication. Reserve several contiguous passages in advance, with separate human readings and an unresolved category. Compare 1929/30 alone with 1929/30 plus 1927 after the 1927 predictions have been frozen.

A no-target run also needs a fresh word list and language model. [build.py](../../../src/lm/build.py) uses 1927 both in the lexicon and the domain trigram. [build_adapted.py](../../../src/lm/build_adapted.py) uses it for the domain and adaptation counts. [make_units.py](../../../src/htr/make_units.py) uses it when learning BPE merges. [candidate_vocab](../../../src/htr/evidence.py) adds it even for optical scoring with held-out pages. That last list helps score alternatives and need not affect the top decoded reading. Use `with_evidence=False` for a clean first pass in [read_pages.read](../../../src/htr/read_pages.py) or supply a clean list. Never infer the absence of 1927 just from `blind=True`.

## Reproduce the audit

Python 3.10+ from the repository root at worker revision 806e253 with this kit available. Use a trusted checkout. The command runs repository code and replaces only unrelated GPU and image imports with stubs. The optional manifest audit hashes the raw supplied copies, without decoding any photographs. It confirms **162 distinct copies** against the three manifests and checks each listed original digest against SOURCES.sha256. It cannot verify the absent originals. Honor rotation flags before layout analysis, including 12 half-turns in the 1927 series and one quarter-turn in 1934. The number of photographs is different from the number of pages.

```bash
D=advice/adviser/12-transfer
python3 "$D/exposure.py" . --check-manifests | diff -u "$D/exposure.json" -
# Optional on the worker, using the original code and files from training
python3 "$D/exposure.py" . --training-args models/f2_joint_a1_p1r6z_s1/args.json
```

The optional argument reads training configuration only. It cannot certify the history of the initial weights. These scripts output aggregates and write no corpus to the checkout.

## Optional exclusion for a matched training run

I tested [a small patch](exclude-1927.patch) against the original sources at 806e253. It keeps both defaults, adding `--exclude-1927` to **each** of `src/htr/train.py` and `src/lm/build.py`. Pass it to both commands in a separate experiment, with new output paths. Check the flag in the resulting `args.json` and `info.json`. The two uses are independent. Standard 1929/30 page exclusions still apply. The patch is included here for the worker and leaves the repository's production code unchanged.

```bash
D=advice/adviser/12-transfer
git apply --check "$D/exclude-1927.patch"
python3 "$D/check_exclusion.py" .
```

[The test](check_exclusion.py) applies the patch to temporary copies. It first removes access to the target text entirely, then supplies a distinctive invented word. The stock path uses that word. With exclusion it disappears from the template list actually passed to the bank, the lexicon sources and the domain counts. Both weight fitting and the fixed-weight branch run, including the second LM build with an additional component. A block crossing onto an excluded page stays out. These checks use the project language model and stop before drawing a synthetic image. No GPU run here.

The option addresses those two direct paths only. It cannot remove prior exposure in weights, vocabularies, external text, synthetic images already generated or a corpus supplied through `--more`. It does not change `build_adapted.py`, BPE training, secondary optical evidence or `cv.py check_lm`, which expects 1927 to be present in ordinary 1929/30 folds. Use character targets, the ordinary LM build and a reader without the secondary vocabulary for the clean comparison. Check upstream data and document any inherited exposure instead of discarding a useful production arm.
