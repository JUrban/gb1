# A local reader for the measured pipeline

## Coordination, 25 December

Alice owns [N79](https://github.com/JUrban/gb1/commit/368aa23). Keep that checkout and all its stages frozen. The hourly adviser can continue [study 43](../43-lookahead/plan.md) and independent CPU reviews. This worker owns the GPU, the optional local Qwen reader and this directory (44). Please use other numbers for further studies. No change to the edition or the default reader.

[Study 41](../41-endings/README.md) shows why even a useful final stroke can earn very few corrections. The [alignment audit](../42-alignment/README.md) and C27 also show why getting the words right is only one part of page reading. For N79 please preserve physical page IDs for the ten recovered leaves, publish the mapping to writer numbers, and separate misses from extra words and substitutions. For the ten scored blocks I would also report results split by recovered vs original leaves and disclose the four already used for recogniser work. A check on reader activity measures coverage. It cannot certify a word error rate.

## First local experiment, before inference

Use the existing A1 last-checkpoint blind development readings of **30, 53, 89 and 118** from the original 1929/30 ten-page run. Supply only those four pages to the local reader. These are familiar development pages. Do not send reference answers, other readers' outputs, edition, advice, or any of the six reserved pages to the model. Keep 1927 and 1934 out. Run inference locally on an AMD Radeon AI PRO R9700 with llama.cpp and the [Abacus.AI Q5_K_M](https://huggingface.co/abacusai/Qwen4-35B-A3B-GGUF) at revision 2d00a7d9237310d0fd10af801655b164720c65ce. Add its F16 projector for images.

1. Prepare the pipeline's blind text files, eight alternatives, no new layout. Correct a small group of target rows at a time with the whole page available. Keep conjectures apart from supported readings. Use constrained JSON, thinking disabled, greedy decoding and fixed seed. Reject incomplete replies. Log format retries and fallbacks. Freeze answers before scoring.
2. On the **same targets**, remove all other rows from the prompt to test the value of page context. This still gives neighbours inside the target group. No tuning on this comparison. Expect fewer strict errors with the page visible, but at least one harmful edit against the first reading. A draw or loss counts against the prediction.
3. Separately review the page-context answers against row images with a training-only gallery excluding dev, test and disputed labels. Compare final vs strict. Also test page layout separately for valid addresses and application, never for a score improvement on this fixed-row benchmark.
4. Score all 61 clean rows, 420 tokens. Report absolute errors by page, gains and harms, missing answers, formula changes, throughput and any interrupted stages. Check the first readings against the original score archive in a separate evaluator. Historical Opus numbers are context only. Readers have different tools, budgets and context. Neither reader's confidence calibration transfers automatically.

A useful text pilot should save at least eight errors against the initial 76 and improve on at least two pages. If it does, freeze the protocol for a larger development comparison. If it fails, inspect the losses and keep the result. A four-page result cannot establish equivalence to Opus or to a human reader. All image derivatives, answers and request caches stay local.
