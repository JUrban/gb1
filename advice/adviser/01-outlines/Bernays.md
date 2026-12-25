# Reading Bernays one outline at a time

**A research plan for [JUrban/gb1 at 5b2c284](https://github.com/JUrban/gb1/tree/5b2c2845fd504df651f8f14a5869e4e195a492df)**

My first investment would be a second way to propose readings. Let a short span of ink retrieve examples from Bernays’s hand, let several German expansions share that visual evidence, and let the reader mark exactly which distinctions the ink supports. Keep the current line recognizer as a strong independent proposal source and a fallback for new words.

The most interesting question in these pages is **when can Bernays’s spelling be recovered from the outline at all?** For some word families the final stroke appears to carry real information. In others the outline is a good key to the family and a poor key to its grammatical form. The model should be allowed to discover both cases.

## Why this is the next experiment

The [two-hand report](https://github.com/JUrban/gb1/blob/5b2c284/reports/more_data.md) gives the best controlled comparison I found in this revision. The edition still uses the earlier system.

| Six test pages, 778 tokens | Earlier system | With 2,697 Faulhaber lines |
|---|---:|---:|
| Character error after reranking | 15.6% | 14.0% |
| Word error after reranking | 31.2% | 30.7% |
| Best possible WER by selecting one of the 20 lines | 28.0% | 25.1% |
| Recall of seen forms | 76.0% | 77.1% |
| Recall of unseen forms | 26.7% | 30.2% |

The character gain is credible under the report’s line bootstrap. The word gain is four edits, with a reported 95% interval for the difference of −3.3 to +2.1 percentage points. The 25.1% oracle leaves only **5.6 points** for a perfect selector on those lists. It places no limit on a reader able to propose new spans or combine compatible fragments. Also, roughly 146 seen-form tokens versus 60 unseen-form tokens were missed in the two-hand recall accounting. That accounting differs from WER because of insertions, punctuation, and alignment. Even perfect handling of unseen terms would leave a large problem.

The [lab notebook](https://github.com/JUrban/gb1/blob/5b2c284/notes/NOTEBOOK.md#L1246-L1315) already covers more diary data, a third hand, language models for logic, reader keys, wider search, and low-rate fine-tuning. Finish those as controls. The reported initial fine-tuning movement from 0.172 to 0.165 is raw development CER. It has yet to establish a word-level improvement. I would spend the next independent research effort on the representation of the writing.

## What I could test in the public checkout

All probes below exclude the four development and six test pages as query and support samples. The repository has expert text, line assignments, a crop index, and eight contact sheets. The full line images, training-time bank, checkpoints and saved blind candidate lists are absent. I did not retrain the recognizer or rescore the test pages. The following are exploratory measurements, with code and outputs in the companion kit.

### A related form is often visible even when the exact form is withheld

I extracted the ink features of 1,362 eligible examples of 240 spellings from the [published sheets](https://github.com/JUrban/gb1/tree/5b2c284/edition/outlines). I reproduced the [sheet ordering](https://github.com/JUrban/gb1/blob/5b2c284/src/edition/lexicon.py#L132-L154) and checked exemplar IDs and occupied cell counts. I compared simple histograms of ink density and stroke orientation at both normalized and fixed scales. Each spelling gets the distance to its closest example outside the query page. No learned weights, text context or printed labels enter the descriptor.

In the harder task I removed **all examples of the query spelling**, then asked whether a different spelling with a shared stem came back. A stem here is a common prefix of at least four letters after optionally stripping one of `e, en, em, er, es, s, n, ern` from each form. This rule makes mistakes such as linking *anders* to *andere*. It is a reproducible proxy for a family.

| Retrieval task | Queries with support | First choice | In first five |
|---|---:|---:|---:|
| Same spelling on another page | 1,350 | 59.3% | 80.3% |
| Different ending, size and vertical position only | 292 | 2.4% | 14.7% |
| Different ending, normalized shape only | 292 | 57.9% | 74.7% |
| Different ending, shape plus size | 292 | 59.6% | **78.1%** |
| Same task, one random example per available spelling | 292 | 42.0% | 62.6% |

The 228/292 result spans 53 query spellings with a median of 239 candidate spellings. Giving each query spelling equal weight yields 77.7%. Restricting both sides to words without attached punctuation yields 180/231. The one-example result averages 50 random draws. Adding raw vertical position to shape plus size lowered top-five family retrieval to 72.9%. Relative position against a locally estimated writing line deserves a separate test.

**The selection bias matters.** These are frequent, favorably selected, sometimes resized examples from a sheet built over the complete edition. Both cropping and selection used the transcription and a model that had seen training pages. Availability of a relative is known in this test. This is evidence for trying a proposal mechanism. It is not a recognition rate on unseen lines, a comparison with CTC, or a forecast of the gain.

### Which endings can the ink decide?

Two experiments on the same sheets produced a useful contrast. For each family, I first removed the exact spelling as above. Then I supplied the family as the only choices, restored off-page examples of all spellings, and asked for the exact form.

| Family | Other member in top five, exact spelling removed | Exact visual choice within known family |
|---|---:|---:|
| identisch / identische / identischen | 19/19 | 6/19 |
| Formel / Formeln | 9/11 | 8/11 |
| Regel / Regeln | 6/14 | 14/14 |
| Zahl / Zahlen | 1/9 | 7/9 |
| Beziehung / Beziehungen | 15/15 | 15/15 |

These are small, illustrative groups. Poor nearest-neighbor separation does not prove that a trained stenographer would see no difference. For *Regel*, relying exclusively on family retrieval would throw away useful information. For *identisch*, learning separate unrelated classes would waste useful common structure.

I also tried learning **the change in shape when -(e)n is added**. For seven pairs, hold out an entire pair and every page supplying its queries. Learn the mean difference between the two forms from the six other pairs. Project the held-out crops onto that direction. How often does the longer form outrank the shorter one within a pair? Giving each pair equal weight, the rightmost ink window scored 0.776 AUC, the whole normalized outline 0.606, and the left edge 0.347. Only 63 unpunctuated crops are involved. Two pairs had just one longer example. *Beziehung* and *Wahrheitsfunktion* transferred poorly. Flipping the direction labels for entire families gave a result at least this strong in 14 of 128 assignments. This is a lead for a larger test. I would not hard-code a suffix detector.

A complementary text check supplied two or three alternatives and true neighboring text, then used the project’s trigram code trained outside the query page plus the earlier lecture. Scoring the next two tokens as well as the candidate moved *ist/in* from 87 to 105 correct out of 116, *für/nicht* from 59 to 75 of 95, and *identisch* variants from 19 **down to** 16 of 27. The existing decoder already sees later tokens on a surviving path within a line. The practical experiment is to keep ambiguous forms alive long enough to see that evidence, especially across a line break. These cloze results are conditional on perfect neighbors.

### Two ways the effective training set shrinks

I reconstructed the training targets from the TeX and hand alignments using the project’s parser and normalization. Of 1,744 Bernays items, **755 target just `¤`**. Those include 603 `F` lines and another 152 indexed lines. Only **732 clean lines contain any letters**. Of 4,305 alphabetic tokens on clean lines, 1,282 occur on lines that also contain a formula placeholder. Ignoring mathematics would lose valuable prose.

The [synthetic word bank](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/synth.py#L166-L200) excludes approximate lines and drops crops below a global 30th-percentile alignment threshold. I replayed just those two filters on the 6,436 training-page rows of the published occurrence table. The cutoff here was −0.292 per character.

| Occurrences of normalized form | Available forms | At least one clean crop | Also passes score |
|---|---:|---:|---:|
| One | 694 | 532 | **283** |
| Two | 232 | 219 | 145 |
| Three to nine | 316 | 313 | 276 |
| Ten or more | 104 | 104 | **102** |

This proxy uses the edition’s bank, which was cut by a different checkpoint from the training bank. It omits geometric rejection. Forms are grouped by their first alphabetic run, while the actual sampler keys on punctuated tokens. The original lines still train CTC and the dictionary can supply some missing words. The concern is specifically **which forms receive repeated practice in Bernays’s hand**. A low score can mean a poor cut, a bad label, or a good example of a word the network has yet to learn. Today those cases get similar treatment.

### How much of the unfamiliar vocabulary has a clue?

I hid each training page in turn, scoring clean words after stripping surrounding punctuation. I counted a word as new when its spelling was absent from all other training pages, even approximate lines. I also repeated this with fixed groups of five consecutive manuscript page numbers. The counts are token occurrences, with overlapping sources of help.

| Available clue for a new spelling | Page held out | Five-page block held out |
|---|---:|---:|
| New tokens out of 4,305 | 650 | 760 |
| Related spelling elsewhere in training | 184 | 212 |
| Exact spelling in the 1927 text | 150 | 188 |
| Repeats on a different clean line inside the hidden region | 94 | 189 |
| Splits into two known words of at least three letters | 35 | 37 |
| At least one of these clues | **348 (54%)** | **447 (59%)** |

The 1927 text already contributes to the project’s LM. Its new use would be to propose specific expansions of retrieved outlines or passages. Repetition within a hidden block is an oracle opportunity for joint reading, with no free label attached. Around half the novel tokens still need another route. That is why the open-vocabulary path matters.

## The reader I would build

### 1. Find out where promising readings are lost

The [recognizer report](https://github.com/JUrban/gb1/blob/5b2c284/reports/recogniser.md) attributes 38% of its classified errors to splits or merges. Some may be failed recognitions that show up as different token counts. The older exposure analysis found 221 of 292 errors where the word was in the lexicon but absent from the 20 lines. That localizes the failure upstream of the final selector. It does **not** locate it uniquely in the visual encoder. The [decoder](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/decode.py) already applies a character gate, a finite beam, word bonuses, lexical costs and language scores before saving candidates.

Run `search_audit.py` on blind development readings. It asks three questions without retraining.

* How far does the oracle improve when allowed to switch between two hypotheses at a shared, uniquely occurring word? Try pooling candidates from the two writers’ joint model and the earlier system too. This differs from averaging frame probabilities, which can suppress diverse proposals.
* For each changed stretch, replace only that stretch with the reference and sum **all CTC alignments of the whole line**. How often does the repaired line have a higher CTC score yet fail to appear? This identifies cases worth investigating for search, priors or reference problems. The repair need not make all other words right.
* How many otherwise feasible repairs become impossible when new CTC symbols must be among the top five nonblanks and exceed 0.001? Compare with relaxed gates. A wider beam alone cannot fix those cases.

The anchor oracle can join incompatible ink spans. Recheck all actual proposals against full-line CTC and the local pixels. For a clean separation of beam pruning from LM preference, also rescore both strings with the identical frozen LM state and penalties, followed by a much wider decode. If a repair wins the combined exact score yet is absent, investigate search. If both scores crush it, inspect the crop and training target. If a good expansion loses only on the language term, change that term.

### 2. Add a visual word and family index before pruning

**First prototype, no new neural training.** Use the bank from training pages. Around each hypothesized word, take plausible cuts from CTC space peaks and local ink minima. Also allow a missing boundary and an extra boundary. Keep the current line path, including any unknown word. Retrieve by the simple descriptor in `probe.py`, or compare local CNN features. Retrieve five distinct types per span, grouping repeated crops of one type before taking the five. Store several variants per type. Bernays’s bare and joined *für* are a [documented warning](https://github.com/JUrban/gb1/blob/5b2c284/reports/review.md) against selecting a single best example.

For each retrieved spelling allow inflections licensed by a training-only lexicon, the earlier lecture or a German morphology tool. Restrict changes to one uncertain interval in the first version. Add the candidate to the original line, score the *entire* line with the exact CTC routine in [compare.py](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/compare.py), then add language features separately. Retain the current winner as a fallback. Measure correct words recovered **outside** the original 20 and correct words spoiled, under a fixed budget of distinct proposals. Include a same-budget wider CTC search and a shuffled-image index matched by width and frequency. The shuffled control is important because lexical expansion alone might explain a win.

**Train only if the proposal experiment works.** Tap the 2-D CNN before the vertical projection in [model.py](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/model.py). Pool a span to a small spatial grid. Start with a 128-dimensional normalized embedding for the whole outline and a separate 32-dimensional embedding of the ending. Include relative writing-line height, width, original ink darkness, and a flag for whether a join is plausible. Learn similarity using cross-page examples of the same word. Give related forms a softer attraction in the whole-outline space. The ending scorer can push them apart **only where there is repeatable visual evidence**. Keep true homographs out of the hard-negative pool.

Train in episodes with zero, one or several examples of the exact form available. Sometimes remove it entirely but keep a relative. Include visually confusable wrong words, alternative boundaries and partial formula crops. Use out-of-fold crops for evaluation. Feed the local branch cropped pixels or mask outside the interval before feature extraction for the strongest evidence test. The Conformer sees the whole line and even the CNN uses width-dependent normalization. “No external LM” alone cannot establish that the letters came from that patch.

### 3. Learn which forms Bernays distinguishes

Introduce a latent variable for the *written realization*. For example a word might use a full form, a conventional abbreviation, an ending omitted in this context, or a joined form. A written realization may expand to several words. A spelling may have several realizations. Start with a few dozen frequent families. Use pedagogical rules as proposals, then learn the exceptions in this hand.

For a span of ink x and candidate spelling w, use this factorization as a design sketch.

```text
visual(w, x) = log sum over realizations z of
               P(z | w, writer, join) × exp(match(x, z))

path score   = sum of visual and boundary scores
             + weighted full-line CTC score
             + weighted German context score
             + weighted document recurrence score
```

Normalize the variant prior per spelling. Otherwise a word wins merely by having more variants. Treat the combined score as a fitted ranking function because CTC and retrieval see correlated evidence. Calibrate on held-out predictions. In a family with no reliable difference, all expansions sharing the mark receive the same visual score. Label the chosen ending as a contextual expansion. Keep both readings if the evidence remains tied.

The [earlier sign experiment](https://github.com/JUrban/gb1/blob/5b2c284/reports/more_data.md#targets-that-follow-the-script-instead-of-the-spelling) removed only 45 of 1,770 development letters and protected the 200 common words. It tested a deterministic spelling reduction. This proposal learns a many-to-many relation grounded in repeated outlines, including the common short forms. To prevent a collapsed “everything looks alike” solution, require held-out predictive improvement over both an all-shared model and an all-distinct model. Put a shrinkage prior on family-specific differences. Rare families should inherit the evidence from other families with similar final strokes.

### 4. Make word boundaries and formula extent part of inference

Once local proposals help, replace one-interval edits by a **segmental model**. The states are positions along the image. An edge consumes a span and can emit a word, part of a compound, two joined words, a formula region, a ditto mark or a marked deletion. A single word may cover several disconnected components. Keep CTC as an auxiliary loss and open-vocabulary path. Initialize boundaries from the existing forced aligner, then marginalize plausible cuts by dynamic programming instead of treating its Viterbi cut as truth. Prune spans by width quantiles learned on training pages, with an escape route for long formulas.

Why start with formulas? The current one-character target `¤` carries almost no information on where a long expression begins and ends. The [cropper](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/wordbank.py) already makes special allowances for it. Give the network a separate dense prediction of prose, formula, and other ink. Train it initially on trustworthy pure regions plus known pasted spans. Have a reader mark left and right edges of perhaps 50 mixed lines. Score adjacent-word recovery and boundary error explicitly. Add a second input from the unmasked page strip when segmentation loses ink. Use raw color or darkness as evidence, with a mask for the target line, so a nearby insertion can be reconsidered.

The notation itself could supply cheap supervision. [Page 9](https://github.com/JUrban/gb1/blob/5b2c284/annotations/align/p009.txt) assigns *ist dieselbe Wahrheitsfunktion wie* to four ditto marks. Teach a copy operation pointing at an earlier span. Expanding those marks into ordinary text in the optical loss teaches the recognizer that a quote can spell a long word. Similar explicit treatment is appropriate for cancellations, uncertain editorial expansions and formula regions.

## Get more information per label

**Protect rare examples during augmentation.** First run `bank_audit.py --index` on the real training bank. For a low-score singleton compare boundaries under two models and two plausible cuts, look for clipping or surplus ink, and review a small sample without the label visible. Admit reliable examples with lower weight. Use uncertain crops for view consistency, never as clean repeats. Compare with the current threshold and a random matched-size rescue. Sample by type or family for part of the paste batches. Include real spacing and joined neighbors. The [current sampler](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/synth.py) can skip unavailable words in a sentence. Log those skips and keep a separate arm using contiguous, fully available passages.

**Separate target quality from frequency.** In [data.py](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/data.py) every `F` item also receives `approx=True`. The new `--approx-weight` therefore changes the frequency of formula-only examples along with questionable lines. Use independent sampling knobs for exact prose, approximate prose, mixed lines and pure formulas. Log actual drawn frames, targets and gradient norms after the synthetic batch replacement. The 755/1,744 count is a count of available Bernays items, not a measured fraction of optimization. For a known gap use a bounded, penalized wildcard in a CTC graph to absorb unidentified ink while still supervising the words on either side. Check it cannot swallow an inconvenient word on clean controls.

**Use Faulhaber as a teacher of shape.** Compare a frozen shared trunk plus small writer-specific normalization or residual adapters with full joint training and low-rate Bernays fine-tuning, matching Bernays exposures and updates. Tag longhand spans from the diary markup. Transfer repeated short forms, stroke relations and boundaries separately from topic vocabulary. Track cross-writer matches for the *same* word against visually close wrong words. If shared words fail that test, direct feature alignment may be erasing useful writer-specific distinctions. With only two writers, domain, topic and hand are confounded. Leave a third writer out to test transfer if compatible material is available.

**Put printed material to work without trusting pseudo-transcripts.** Ruess rescaling was neutral. Use the dictionary as a set of paired retrieval exercises with several possible renderings. Train a small mapping on shared printed and handwritten types, evaluate it on disjoint types, and accept a dictionary candidate only when it improves over width- and frequency-matched decoys. Use keyed printed passages after checking alignment against a wrong-chapter control. For the unkeyed books, learn local stroke continuation or cross-view matching of the same patch with physically plausible distortions. Never make a heavily guessed line into a ground-truth training example.

## Four higher-risk experiments

### Find parallel passages by their mathematics

Use the succession of formula shapes as an index into the 1927 lecture. Replace variable names with placeholders, retain negation, quantifier and connective patterns, and record display versus inline placement. Retrieve a short parallel section by local sequence alignment. Compare to a length-matched wrong section and a prose-only search. Supply distinctive terms from the retrieved passage to the visual matcher. In blind mode use only automatically detected formula features or a separately supplied same-information formula track. Never use the target page’s TeX as a search query. The earlier lecture may have a different proof or opposite conclusion. A win is a previously missing word with independent ink support. A copied but wrong negation is a serious failure.

### Let a page explain its own unknown symbols

A mathematician often defines a term once and writes it repeatedly in a short section. Construct a graph of mutual visual neighbors across nearby lines. Associate each cluster with a distribution over written families and give every occurrence its own grammatical expansion. Allow an outlier state. Pool weak evidence across distinct occurrences, discount duplicated contexts, and require local visual support at each position. In the five-page probe, 189/760 novel tokens recurred on another clean line. Compare against merely adding a cache of recently predicted words and against randomly shuffling visual links. A cluster with no reliable expansion can still be an excellent question for a human.

### Learn to write just enough to read

Try inverse graphics on 30–50 discriminative families. Represent an outline by a small graph of curves, joins, loops, relative vertical displacement and local width. Infer several plausible pen paths at crossings. Learn a writer-specific deformation model from real matched forms. **Test a counterfactual** by taking a stem, adding or hiding a candidate ending, and checking whether the predicted change matches an unseen real pair more often than a wrong ending does. Only then generate training examples. If the test fails, use the curves as an auxiliary representation and abandon rendered labels.

The [external renderer mentioned in the notebook](https://github.com/cordjastram/shorthand-ocr/blob/main/src/dek_rules/gabelsberger_symbols.py#L436-L458) needs validation. For example its listed *die* uses a simple four-point path, while several Bernays examples in [sheet 1](https://github.com/JUrban/gb1/blob/5b2c284/edition/outlines/sheet_01.jpg) show a loop. Validate topology and confusable pairs with a reader before trusting its German-to-ink mapping. More photorealistic paper cannot repair a wrong sign.

### Turn corrections into tiny experiments

Offer a stenographer a set of related crops and one short question, for example “Can you see a final stroke that distinguishes the plural here?” Permit *same outline*, *different*, *bad cut*, *unclear* and *several valid expansions*. Select the next question by expected number of affected uncertain occurrences times uncertainty about the reusable distinction, divided by review time. Include random controls and measure whether an answer improves **other pages**. Compare spending an hour on those comparisons, the rare-crop queue and straight transcription. Report both the autonomous reader and the assisted reader with a fixed time budget.

## How to decide whether it works

The following are proposed engineering gates. They make it possible to abandon an attractive idea early. They are not predictions of accuracy.

| Order | Experiment | Decision rule |
|---|---|---|
| 0 | Run the bank and search audits on existing blind development files. Measure candidate coverage before and after each gate. | Prioritize a search fix if many optically competitive repairs are missing. If most have negligible local support, inspect boundaries and train the span reader. |
| 1 | Freeze CTC. Compare wider search, retrieved exact words, family expansion, and shuffled retrieval with equal proposal budgets. | Continue if true retrieval recovers missing content words on several page groups beyond both controls. A two-point improvement in the line oracle is a useful screening target. |
| 2 | Change only the bank policy. Then vary formula sampling separately. | Require better rare-word recall and stable frequent-word precision. A lower training loss or diary CER is insufficient. |
| 3 | Train the local branch and compare tied, separate and learned realization models. | Require improved unseen-form recall at equal proposal count and better final WER. Drop the ending head if it cannot transfer to withheld families. |
| 4 | Add latent boundaries, then page recurrence or formula retrieval one at a time. | Attribute gains to split/merge, mixed-formula or repeated-term subsets. Stop if confident false expansions rise. |

**Protect the comparison.** Use the four development pages for debugging only. For serious selection use grouped folds within the original training pages, keeping adjacent pages and multi-page TeX blocks together. Include a harder contiguous-topic holdout. Evaluate the same folds across variants with multiple seeds for finalists. Rebuild the word bank, language model, truecasing, synthetic text, calibrator and any Bernays-trained initialization within each fold. A shared Faulhaber-only start is cheaper if its training and alignment ancestry is independent of the excluded observations. Check teacher provenance as well. A fresh fine-tune over an old Bernays checkpoint is not a clean fold. Keep the six test pages out of this work, honoring the notebook’s reserved comparison. Use paired page or section resampling, show individual page results and retain absolute edit counts.

**Three code details to control before diagnosing small effects.**

* [BankLines](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/synth.py) takes explicit excluded lines. Holding a page out of the sentence source alone does not filter all crops loaded from an existing bank. Physically rebuild the fold bank and assert exclusion.
* [Truecasing](https://github.com/JUrban/gb1/blob/5b2c284/src/edition/machine.py#L44-L80) can read all transcription blocks and cache one table. [Rescoring](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/rescore.py) uses it. Scope that table by fold and audit the existing cache’s provenance. This is a potential leakage path, with no measured effect on the published result. Tune with the same blind preceding context used at evaluation.
* [Calibration](https://github.com/JUrban/gb1/blob/5b2c284/src/htr/calibrate.py#L67-L80) checks whether the proposed token occurs **anywhere** in the raw line. Make that agreement position-specific. A token repeats somewhere in 159 clean training lines, including punctuation and formulas. Compare negative log-likelihood and high-confidence errors after refitting.

**Define human level on this material.** The working TeX contains doubts, expansions and possible slips. The 99.8% second-pass alignment agreement measures placement of existing tokens. It is not human transcription accuracy. For a pilot, sample 60–100 fresh lines across ordinary prose, mixed formulas, dense notes and genuine gaps. Lock the model first. Have two competent Gabelsberger readers transcribe independently, blind to the working TeX and model, with the same page context, dictionary access, time allowance and abstention policy. Use independent adjudication, preserving multiple defensible expansions. Keep that sample out of subsequent training. If gaps are oversampled, report strata and reweight to the intended deployment mix.

Score diplomatic marks where supplied, normalized German word error, missed or invented content words, and error on negation, quantifiers and formula boundaries. Report coverage at 98% and 99% precision with uncertainty, counting omissions and abstentions against coverage. Compare each reader and model to the adjudicated acceptable readings. Show how often the model’s first three evidence-backed alternatives contain a defensible reading and how long correction takes. A pilot estimates the size and variation of the human gap. Agree on a noninferiority margin and power a fresh comparison before claiming parity. If experts disagree on surface spelling but agree on the signs, publish both levels.

## What I would do first on the original machine

Run the two audits, then try **one local edit per line with a frozen recognizer**. If the added candidates fail even with a reference oracle on realistic predicted cuts, compare to reference-aligned crops once for diagnosis. A large difference points to segmentation. Failure on both suggests the bank or representation. Strong candidate recall with poor final selection points to calibration and language modeling. Those outcomes lead to different investments, and none requires training a much larger model first.

### Reading behind the design

* [Heil and Nauwerck, Handwritten Stenography Recognition and the LION Dataset](https://arxiv.org/abs/2308.07799) tests stenography-aware targets and synthetic training on Swedish Melin. Its positive result motivates an experiment. Its error rates are not a Bernays benchmark.
* [Sudholt and Fink, PHOCNet](https://arxiv.org/abs/1604.00187) gives the word-spotting precedent for retrieving visual attributes. Here the proposed attributes describe realizations and joins as well as character sequences.
* [Kong, Dyer and Smith, Segmental Recurrent Neural Networks](https://arxiv.org/abs/1511.06018) gives a framework for joint scoring of a segmentation and its labels.
* [Star Temporal Classification](https://arxiv.org/abs/2201.12208) motivates learning from incomplete targets. Limiting the unknown span to annotated trouble spots is a proposed adaptation.
