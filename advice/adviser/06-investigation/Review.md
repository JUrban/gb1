# A reader that can investigate its own mistakes

Review of [JUrban/gb1, 70916d3 to b6b440c](https://github.com/JUrban/gb1/compare/70916d3...b6b440c) · For the Bernays team

I would keep the raw optical reading, promote the text corrector to the baseline for further experiments and give the next reader three capabilities. It should be able to look up a contemporary definition, test a mathematical claim and point to another piece of handwriting that could resolve the disagreement. These capabilities are worth testing even on words every model accepts.

The most promising discovery in this review is a passage where a measured error may be a genuine scholarly contribution. The original source images are on the worker's side. All suggestions below remain outside the diplomatic text pending visual review.

## 1. Read the paper Bernays was teaching

In the [working transcription, p. 37](https://github.com/JUrban/gb1/blob/b6b440c/PB-MathLog27-30.tex#L2621-L2629) we find *Evidente Sätze*, a puzzling *in ab … wendnts?*, and the sentence

> Satz von der Vermeidbarkeit evidenter Sätze beim Beweis von evidenten? Sätzen.

The worker's archived Opus and Sonnet outputs both suggest *abundant* and *inabundant*. The raw traces quoted in the change logs include *ajundente*, *abuldent*, *in abbendente* and *inejendente*. Two readers of the same trace can make the same mistake. What evidence could distinguish a convincing expansion from a lucky story?

I located and checked the scanned original of Paul Hertz, [Über Axiomensysteme für beliebige Satzsysteme, Teil II. Sätze höheren Grades](https://doi.org/10.1007/BF01448090), *Mathematische Annalen* 89 (1923), 76–102. The [Göttingen article PDF](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf) has one cover page. Here are the decisive locations, checked visually.

| Printed page | Article PDF page | What Hertz says and why it matters |
|---|---:|---|
| [78](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf#page=4) | 4 | If a alone entails b, adding c to the conditions on b is superfluous. Hertz explicitly calls such statements *abundant*. |
| [82](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf#page=8) | 8 | Definitions 9, 13 and 14 connect the direction of containment and immediate inference. This resolves the apparent reversal in the definition on p. 93. |
| [93](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf#page=19) | 19 | Section 4, *Abundanz*, definition 57 explicitly gives both *abundant* and *inabundant* relative to a closed system. |
| [97](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf#page=23) | 23 | Definition 71 excludes abundant statements from a proof of the second kind. Theorems 72–73 establish existence of the corresponding proofs of inabundant, non-tautological statements under stated assumptions. |

On p. 37 Bernays's text describes adding a condition to the antecedent. The later example says that A → B has this property because B already holds. Both match Hertz's definition. The proposed reading also gives the theorem a coherent contrast between the steps to avoid and the conclusion to prove.

**Candidate for an editorial note**

> Satz von der Vermeidbarkeit **abundanter** Sätze beim Beweis von **inabundanten** Sätzen.

The worker already supplied the wording. The additional evidence here is the primary-source definition, theorem and a prediction outside the original example. The exact wording and inflection still need the manuscript. This is a strong reason to refer the passage to an expert. It does not license a global replacement of *evident*.

### Make this a predictive test

Keep [pp. 38–40](https://github.com/JUrban/gb1/blob/b6b440c/PB-MathLog27-30.tex#L2631-L2683) out of the first comparison of p. 37. Before showing proposed words to a visual reader, ask them to group the anonymous crops by common stem and possible prefix. Keep one or more natural decoys. Then test the following predictions.

* On p. 38, row 11, compare the single outline that the transcription divides into *in ab wendnts* with p. 37, row 17. Try *inabundantes* before *Axiomsystem*. On p. 38, row 16, after *bei Zulassung*, predict the opposite polarity, *abundanter*. Compare against the p. 37 positive forms.
* On p. 40 the [existing project note](https://github.com/JUrban/gb1/blob/b6b440c/notes/transcription_doubts.md#L79-L82) proposes *Verzicht auf die Evidenz*. I would test **durch Verzicht auf die Inabundanz**. Giving up the demand for inabundance fits the preceding construction. This is a new, more speculative hypothesis. Examine rows 10, 9, 13 and 12 in physical reading order, including the separately segmented insertion. Compare against *Evidenz*, other roots and “unclear”. Hertz himself uses *Inabundanz* in the proof of theorem 73.
* Use p. 35 row 4, *evidente Implikationsformel*, as a control. Do not teach the judge to prefer *abund-* wherever it is offered.

The decisive observation would be a repeatable distinction in the handwriting on a previously withheld occurrence. The archive documents what the readers said about p. 37. It contains no answer for these p. 38–40 checks. The present test is exploratory because I also read the published alignment notes and surrounding text.

## 2. Let the reader try to prove the sentence

### Page 16, row 10

The [reference](https://github.com/JUrban/gb1/blob/b6b440c/PB-MathLog27-30.tex#L1930-L1946) says *Notwendigkeit der dritten Formel*. A1 already reads *Entbehrlichkeit*, which both Opus outputs retain. The first two formulas are K and S. The third is

```
(A → (B → C)) → (B → (A → C)).
```

I constructed a 19-line Hilbert derivation using only instances of the first two and modus ponens. The kit contains a program checking the structure of every axiom and inference and the full proof. In a short mathematical argument, set X = A → (B → C), Y = A → B, Z = A → C. S gives X → (Y → Z), and K gives B → Y. Under X and B one obtains Z, and discharging the assumptions gives the third formula. The explicit proof handles the discharges internally.

Thus the third axiom is dispensable under those rules. The heading could still be asking about its necessity, or Bernays might have written a slip. **The proof tells us to look again.** The relevant [word locations](https://github.com/JUrban/gb1/blob/b6b440c/transcription/occurrences.tsv#L1501) already exist.

| Role | Candidate | Page, row, word | Box in the project's page image |
|---|---|---|---|
| Disputed | both | 16, 10, 00 | 338,1469,498,1638 |
| Same-hand positive | Entbehrlichkeit | 9, 03, 02 | 469,309,658,471 |
| Same-hand alternative | Notwendigkeit | 52, 03, 00 | 248,325,454,500 |
| Related stem | entbehrlich | 28, 04, 06 | inspect the end of row 4 |

The p. 52 alignment is approximate. Use generous margins and uncut rows. Compare the beginnings separately from the shared suffix. These are exploratory study references, unsuitable as blind fold evidence if they fall in the evaluation split.

### Page 39, a genuine transcription gap

The [alignment](https://github.com/JUrban/gb1/blob/b6b440c/annotations/align/p039.txt#L1-L17) suggests the transcriber skipped from one *erfüllt, weil* to another. The reader can recover what the missing argument has to do without claiming its words.

Write Pₖ for the rule a₀,…,aₖ₋₁ → aₖ, with downward rules aₖ₊₁ → aₖ for k ≥ 1. Give truth precisely to a₀,…,a₄. Then P₁ through P₄ have true conclusions, P₅ alone fails, P₆ and later hold because their antecedents contain a₅, and every downward rule holds. This predicts a **change of explanation** between the two occurrences of *erfüllt, weil*. The [published gap proposal](https://github.com/JUrban/gb1/blob/b6b440c/edition/pages/p039.md#L53-L66) and the human notes give actual places to check.

The kit verifies this interpretation on every assignment for finite truncations with 2 through 12 as the last index. It checks equivalence to the presentation with direct a₀ → aₖ rules and the independence witnesses for each replacement rule. This is my formalization. It supplies neither a literal reading of the missing line nor a checked transcription of the formulas.

### A necessary negative control on p. 60

On seeing A(a) → (Ex)A(x), I predicted *Seinszeichen* where the reader had *Allzeichen*. When I opened the [reference at line 3182](https://github.com/JUrban/gb1/blob/b6b440c/PB-MathLog27-30.tex#L3182), it retained *All-zeichen* and the editorial footnote said “Clearly Seinszeichen is meant.” The mathematical diagnosis matched the note. As a literal correction my proposal failed. A useful reader should preserve both facts.

## 3. What the scores actually support

I independently reconstructed the scored rows from the TeX and alignments, checked the archived responses against the score tables and recomputed word edit distance. All 540 Opus rows matched. All 75 expected Opus page files were present, of which 70 pages had scored rows. Both available Sonnet folds also reconciled. The worker's [published comparison](https://github.com/JUrban/gb1/blob/b6b440c/reports/corrector.md) holds.

| Stage | Errors / 3,247 | WER | Change in errors by fold |
|---|---:|---:|---|
| A1 first | 951 | 29.29% | — |
| Opus strict | 630 | 19.40% | −122, −99, −100 |
| Opus best, including conjectures | 603 | 18.57% | −14, −10, −3 |
| My additional text reading | 594 | 18.29% | −3, −4, −2 |
| Then an exploratory consultation of transcribed formulas | 576 | 17.74% | −4, −10, −4 |

**The first three rows reproduce the worker's results. The last two are a diagnostic.** I saw the notebook and some examples in prior reviews. I used the published list of scored rows. For the first pass I displayed Opus best and any disagreement with strict, without the reference column, A1 raw traces, images or change declarations. I saved 46 changes before consulting formulas. I then displayed filtered formula spans from the TeX on rows where Opus had already predicted a formula, and saved 17 further changes. Only then did I display the score references. The kit includes both frozen lists. The supplied formula content and alignment are privileged information. There was no matched extra-pass control. Do not publish 17.74% as blind recognition performance.

* The strict gain held in **all 15 neighbouring-page groups**. A paired bootstrap resampling five groups within each fold, 20,000 draws, gives a descriptive 95% interval of −12.54 to −7.59 WER points. These intervals do not include model or reader rerun variation. On the 475 never-seen tokens, the worker's aligned, punctuation-insensitive measure reproduces 204 → 348 → 352 correct.
* The extra text reading helped 21 rows, hurt 19 and left six tied. Its net nine edits have an interval crossing zero. It recovered 11 aligned letter words absent anywhere in the corresponding A1 first, Opus strict and Opus best rows. One was *Begriffsschrift* from *System von Frege* followed by *aus „Begriff“*. A new line is easier to produce than a genuinely new correct word.
* The formula consultation helped 11 rows, hurt one and tied five. Only five of the 18 net edits survive in a separate letter-only distance. Canonicalizing formula spacing and collapsing adjacent formula marks before evaluating both stages changes the 18 to 14. Test independently transcribed formulas against an equal-budget placebo and score the prose separately.
* Of 368 reference letter positions missed by Opus best using a minimum-edit alignment on letter-only sequences, **316 have a spelling absent anywhere in all three outputs on that line**. Of these, 116 have never been seen, 123 occur 1–9 times in the training text, and 77 occur 10+ times. These figures say nothing about the unused alternatives in the full beam.
* Even choosing the best entire row from A1 first and both Opus outputs with an oracle leaves 574 errors. Across folds 0–1, adding both Sonnet versions leaves 358 of the 385 Opus-best errors under this oracle. **90 of 185 incorrect output letter tokens** on those two folds are aligned to the same spelling in all five readings. This count excludes deleted words. A policy that revisits disagreements alone misses many errors.

Letter-only comparisons discard empty cores and strip all characters outside a–z, ä, ö, ü. They collapse abbreviations, compounds, variables and a few number combinations, so they are diagnostics. They can differ from the frequency table's alignment. The reported 572 token changes in the worker's report are for the best output, as [correct.py changes](https://github.com/JUrban/gb1/blob/b6b440c/scripts/correct.py#L246-L286) shows. Declaration attribution searches for the new spelling anywhere in each declaration. Record actual edit spans before using those labels for training. In the future [API converter](https://github.com/JUrban/gb1/blob/b6b440c/scripts/correct_api.py#L98-L115), an omitted page can become an empty change file. Require exactly one response for every input page and validate row IDs before accepting a run. This did not prevent reconciliation of the published run.

## 4. A very small page model with a concrete target

On [p. 9](https://github.com/JUrban/gb1/blob/b6b440c/annotations/align/p009.txt#L7-L15), four ditto marks on rows 6 and 7 stand for the phrase in row 5. Two marks on rows 11–13 repeat the phrase in row 10. Several lines look quite reasonable in isolation even when they lose the repeated predicate. Given only the five repetition links from the annotations, copying the earlier Opus-best row with formulas represented by ¤ removes **12 of 12 errors on those five lines**. This is an oracle case study selected after inspection. It cannot be added to the other gains.

Give the visual model a small set of explicit actions such as “read these signs”, “copy the phrase above at these x-coordinates”, “insert this marginal word here” and “continue a split word”. The action should point to the source box. Keep the actual marks in the diplomatic layer. A word recognizer should never be trained to spell *Wahrheitsfunktion* from two dots without seeing what they refer to. The [p. 57 segmentation](https://github.com/JUrban/gb1/blob/b6b440c/annotations/align/p057.txt#L11-L12) gives another example. I tried to repair *Erweiterung des Primformel*. The word *Begriffs* already existed in the next image because it hung below the line.

## 5. What I would build next

**Start with independent observations.** One reader sees the raw trace and ink, without polished prose. Another sees a page with the disputed span absent. It identifies the current definition, hypothesis, mathematical role, parallel cases and expected omitted material. A third operation retrieves the exact textbook sign or contemporary source definition only when it would distinguish the live hypotheses. Keep the sources and crop IDs. Reveal the existing answer after the independent proposals.

**Use evidence that could falsify the reading.** Ask what else must be visible if the hypothesis is right. For Hertz, test the negative prefix on a withheld occurrence. For a proof, check the formal implication and allow a genuine authorial slip. For dittos, identify the antecedent and compare column positions. For a proposed suffix, find out whether Bernays writes that distinction in other words. Permit no distinguishable evidence. Return the optical reading, contextual reconstruction and editorial note separately.

**Learn where to look next.** From recorded investigations fit a small model estimating expected edits saved minus edits introduced per action and per unit of cost. Start with a simple table or regularized regression. Include failures, unchanged lines and random checks of apparent consensus. Compare against spending the same budget on the least confident A1 spans. Use page groups for evaluation. An action earns credit for a correct discovery or a verifiable warning, with different metrics for those outcomes.

**Use Faulhaber as a source of exercises.** Choose pairs of real related forms that differ in a prefix, a join or the final sign. Predict which region should discriminate the pair, watch whether masking it removes the difference and require transfer to unseen stem families in Bernays. Include same-sign pairs with different expansions. Couple this local judge to the page reader. Test new optical models by feeding their raw traces through the same frozen corrector and measuring end-to-end rescues and losses. A model with mediocre standalone WER could preserve decisive letters that the reader needs.

The first practical step is the enclosed split-evidence trial. An equally important parallel task is adjudicating the small set of source conflicts. Keep the original WER series intact. Add a separately versioned adjudication set with two independent readers of the images, known disagreement rates and explicit treatment of unresolved signs. That would make “human level” measurable for the actual edition.
