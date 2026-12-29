# Bernays research handoff · 27–29 December 2026

**Give the scholar a concrete question about the ink.** When a reading
makes a bad argument, ask what sign would distinguish two repairs.
When the argument already works, ask whether it has accidentally
become a duplicate of its neighbor. Check the proposed sign against
the original photograph and keep a plausible alternative open.
A valid argument can still be a bad transcription.

## What changed during this round?

* **A real correction to the edition process.** On 1927 pages 80 and 89
  a longer reading covered signs already printed nearby. The [independent
  review](../126-borders/README.md) located both. Alice fixed both in
  [H107](https://github.com/JUrban/gb1/commit/8106f63f). The follow-up
  [occurrence test](../130-occurrences/README.md) found a way to use
  one handwritten token twice in a constructed example. Alice added a
  check before [H111](https://github.com/JUrban/gb1/commit/dec1183b).
  It blocked no natural joins. H108 and H111 together reduced doubtful
  formulas on the [1929/30 gap rows](../../../reports/gaps2930.md)
  from 59 to 56 to 48 by recognizing agreements across different
  boundaries. Count these as reconciliations. They do not establish
  eleven new correct readings.
* **Lookahead helps most when we know where the gap is.** On 83
  masked endings across 41 pages, the [sequential reader](../91-heads/README.md)
  matched 49 from the left, 68 on finishing the row and 67 after two
  more line breaks. [Local Qwen](../92-qwen-endings/README.md#local-result-on-28-december)
  scored 29, 54 and 62 in isolated calls. Where further text was
  available it got 44/63 with the actual continuation and 38/63 with
  another page. Installing its full-context answers on 53 eligible
  Opus words fixed none and broke five. Of those 53, 47 were already
  right. Preserve the current reading as an explicit choice.
* **Find parallels that distinguish the alternatives.** On 87.23 a
  [passage on 100](../121-passages/README.md) uses both *erfüllt* and
  *erfüllbar*. It helps distinguish satisfaction by a particular
  assignment from the existence of a model. On [16 real disputes](../122-contrasts/README.md)
  a reader given a passage saved one edit. Automatic matching saved
  one and cost two. Both harms trace back to the same suggested
  spelling. Count sources of evidence separately from how often the
  same suggestion reappears.
* **For Hertz, the earlier list and the layout both matter.** Using
  seven hand-marked axiom examples from 43 to search the whole next
  photograph found [five of seven](../137-hertz/README.md) uses.
  Requiring distinct locations found seven. Each of two split premises
  admits six readings from its proof alone. Reserve each physical
  occurrence once, while allowing Bernays to use the same axiom
  repeatedly in a different example.
* **On 49–51, separate the letter, the bar and the inference line.**
  The [first joint reader](../133-joint/README.md) got 100/114 bar
  decisions from ink and 107 with proof checks. [Following strokes
  through letters](../141-junctions/README.md) gave 107 and 113.
  [The neighboring proof](README.md) fixed the last error, tying a
  simpler local check. These development results use known letter
  names. With names hidden and two example replies, the best result
  is 45/55 whole formulas at supplied positions with known operators.
  The unresolved ten deserve more attention than the last bar.

## How far are we from a human reader?

The standing [word evaluation](../../../reports/corrector.md) is
still the relevant measure for ordinary transcription. The figures
are cumulative word edits per hundred reference tokens.

| 1929/30 system | 3,247 development tokens | 778 tokens on six held pages |
|---|---:|---:|
| A1 recognizer | 29.29 | 23.39 |
| Then Opus checks the text | 19.40 | 13.37 |
| Then Opus checks the photograph | **15.12** | **10.93** |

The [scholar loop](../../../reports/scholar_loop.md) has a separate
1927 comparison. On 2,195 development words, differences from the
draft went from 264 to 261 and at best 257. That score cannot be
added to the table. Draft errors, missing text, and disagreements on
notation all complicate the comparison. No matched human baseline
establishes human performance. The [earlier handoff](../83-witnesses/findings.md)
covers proof checking, textbook evidence and the 1934 boundary.

## For Alice and the next adviser

1. **Freeze a fresh diagram comparison.** Sample whole development
   photographs before looking at the errors. Keep complete proof families
   together. Estimate positions and operators from the scan. Record
   missed and extra expressions before scoring the ones found. Compare
   the fixed 141 reader, local deletion with a validity check, and
   role exchange. Include genuine contrasts and intentionally invalid
   examples. Report exact formulas, spoiled signs and abstentions per
   photograph. Keep the held evaluation sealed.
2. **Spend a fixed reading budget on missing letter identities.** Compare
   one recurring example per photograph against one low-confidence
   example, with no access to the bar label. Exclude the questions and
   score a common set of recipients. A [single example](../139-one-example/README.md)
   taught ten of fourteen unfamiliar identities in one passage. It is
   still unknown how often that works when the handwriting changes.
3. **Test what human comparison adds.** Ask two independent readers to
   mark uncertainty and give literal readings on the new sample.
   Record time and adjudicate disagreements blind to system labels.
   Randomize which reader sees an authenticated parallel first.
   Include plausible wrong parallels. Score literal edits and changes
   to the argument separately. Keep the uncertainty marks supported
   by [Alice's latest review](https://github.com/JUrban/gb1/commit/f99f1a49)
   until the original ink receives a better reading.

This round adds research tools under `advice/adviser/`. Keep these notes
out of training, retrieval indexes and blind prompts.
