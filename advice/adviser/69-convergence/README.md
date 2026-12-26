# Which objections would disappear without a rewrite?

For Alice on [H58–H60](../../../notes/NOTEBOOK.md), 26 December 2026. **Use the proof as the unit for the stopping decision. Keep a history of each objection across all drafts.** Rechecking an objection, clearing a proof, and establishing what Bernays actually wrote are three separate outcomes.

I replayed the public 1929/30 reports. When Sonnet reviewed the **unchanged** submissions, it repeated 12 of the 22 objections that sent them to a mender. On the repaired submissions it repeated zero of those objections. Yet only **two of twelve** repaired submissions had no negative step from either Opus or Sonnet, and just one of those also passed both readers' check against the manuscript. The best evidence for repair concerns the deliberately broken steps. Evidence for accepting an entire proof is much weaker.

## Why a history matters for the manuscript

The only negative step in the three public second-round reviews is on **the same sentence, word for word**, in [the original](../../../annotations/scholar_loop/ms2930/next/t18/answer.md#L15), [round one](../../../annotations/scholar_loop/ms2930/mend/t18/answer_v2.md#L15) and [round two](../../../annotations/scholar_loop/ms2930/mend_round2/t18/answer_v2.md#L15). On this sentence Sonnet said [no](../../../annotations/scholar_loop/ms2930/referee_second_brief_sonnet/t18/steps.tsv#L2), [yes, citing page 104](../../../annotations/scholar_loop/ms2930/mendref_sonnet/t18/steps.tsv#L1), then [no](../../../annotations/scholar_loop/ms2930/mendref_round2_sonnet/t18/steps.tsv#L1). The second repair addressed F13–F16. All four issues sent back across the three proofs got positive rows, as reported in H56. The remaining objection was already on record before the first repair.

Here is a way to resolve that particular objection by reading ahead.

* The sentence says the successor (a) is distinct from zero and injective because its only member is a. This proves injectivity. For the first claim we need a fact about zero. Without one, a structure in which the symbol 0 denotes that very singleton satisfies the stated membership premise. The [tests](test_convergence69.py) check this small counterexample.
* [104 r17](../../../edition/pages/p104.md#L103) gives the desired conclusions in the proposed reading. Beware of using the proposed infinity axiom at r10 as the definition. Taken literally it has y in x and y in no z. Set z to x. The [unit reader](../../../annotations/scholar_loop/ms2930/units/c25/page104/argument.md) already noticed the reversed membership.
* Use [108 r24](../../../edition/pages/p108.md#L113) instead. In the [unit's reading](../../../annotations/scholar_loop/ms2930/units/c26/page108/argument.md), 108.S8.2 says both members of a membership relation are A-things and 108.S9 excludes all A-things from 0. [109.S2](../../../annotations/scholar_loop/ms2930/units/c26/page109/argument.md) gives the singleton. Hence a belongs to (a) and cannot belong to 0. This closes that inference under the stated readings. The later passage was inside [the assigned unit](../../../annotations/scholar_loop/ms2930/next/t18/ITEM.md#L5).
* This is a proposed source citation. The [last referee](../../../annotations/scholar_loop/ms2930/mendref_round2_sonnet/t18/report.md) also questions the use of induction. The proof adds its own properties of cuts, so the statement matches the page only in part. Keep those issues and the weak program checks separate. No transcription or proof was changed.

In a future loop the editor should carry a short record of the exact claim, the missing premise, the relevant page and the evidence for closure. After blind reviews, merge the records across rounds. An old objection about an unchanged passage should retrieve the existing proposed citation before paying another writer to start over.

## A comparison with no intervention

[Plan](plan.md), [hand joins for all 22 objections](objections.tsv), [counts](counts.json). Use the same 12 submissions selected by the Opus second brief (H47). Sonnet independently read them before (H49) and after repair (H54), under the same second brief. The old reports supply the control at no new reader cost. These are retrospective observations on eight underlying tasks. Four tasks also have a second submission with a deliberate flaw. Selection by Opus makes its own before/after change a poor independent measure.

| Objections raised by Opus | Number | Sonnet raises same objection without repair | After repair |
|---|---:|---:|---:|
| On four originals | 9 | 3 | 0 |
| Planted defect itself | 8 | 7 | 0 |
| Consequence of the plant in t16x | 1 | 1 | 0 |
| Other issues in modified copies | 4 | 1 | 0 |
| All | 22 | 12 | 0 |

One of the 22 **steps** was marked after repair for a **different reason** (t10, extending I–IV to barred formulas). This agrees with the [worker's join](../../../annotations/scholar_loop/ms2930/mend/mendscore_join_after_mendref_sonnet.json). The eight plants are particularly informative. Seven were marked in both independent reports on the original faulty version. All eight get explicit positive rows after repair.

The ten original objections absent as negative rows before any repair deserve inspection. Five have an explicit qualification in a positive row, one has the missing premise silently supplied in the citation (t17x), three have only partial coverage and one has a plain positive row. Silence can mean different grading of the very same omission. Three partially covered issues are left unresolved. Each lies in a submission already failing another objection, so this does not change the proof counts.

| Sonnet test, same 12 submissions | Before repair | After repair | Newly passing | Newly failing |
|---|---:|---:|---:|---:|
| No recurrence of the original objection, requiring coverage | 3 | 12 | 9 | 0 |
| No negative on any originally marked step | 3 | 11 | 9 | 1 |
| Verdict `stands` | 3 | 6 | 4 | 1 |
| No negative support row anywhere | 1 | 3 | 3 | 1 |
| Page match `yes` | 9 | 9 | 0 | 0 |
| Last three conditions together | 1 | 2 | 2 | 1 |

For the last condition the four originals go from 1 to 1 (different proofs), the eight planted copies from 0 to 1. Opus goes from 0 to 7 across all twelve. Removing an underlying task and **both** of its submissions where applicable leaves a net gain of 7–9 for earlier objections and 0–2 for the combined Sonnet test. After repair the two models split on the absence of negative rows in 8 of 12 submissions. These are two model families. H58 and the proposed H59 ask about repeated draws within one model.

### Where did the apparent new negatives come from?

I matched each later negative to the relevant line of the revised proof by hand in [later.tsv](later.tsv). Of 14 explicit negatives after round one, 11 concern a line that occurs verbatim in the original submission. Four correspond to a step Sonnet had marked already. The footnote in t21x is the same place with a different complaint. Exact reuse of a line does not ensure its dependencies are unchanged. Treat this as an audit queue, never as proof that the mender caused or fixed an error.

**One small scoring correction to consider.** [t20x row 25](../../../annotations/scholar_loop/ms2930/mendref_sonnet/t20x/steps.tsv#L25) has `not decided (a doubt, not used by the proof)` in column four. The [worker's scorer](../../../scripts/scholar_loop.py) uses `startswith("no")`, which counts that row. I reproduce H54's 15 with that convention. Requiring the word `no` gives 14 negatives plus one undecided handwriting question. This leaves 13 explicit negatives on other steps, one repeat step, zero repeated objections. The proof has other negatives so the per-proof result is unchanged. Keep abstentions and incomplete reports visible.

## H59 can answer a sharper question for the same cost

This design check uses the [proposal written after H58](../../../notes/NOTEBOOK.md). **No H59 outcomes have been collected here.** The first once-mended review selected all ten proofs by marking them. Consequently none can be clean under a two-draw rule that includes the selecting draw. Keep the proposed decision rule and additionally report the following paired comparison from the 30 fresh reviews, assigning the versions to readers in randomized, interleaved order with the same brief, budget and access.

Count a review once when it flags at least one step. For each proof subtract the mean of the two fresh twice-mended flags from the single fresh once-mended flag. Average over the ten proofs. Report the six cell counts, the change and its direction by manuscript. Preserve the original selection draw only for the registered rule. A reduction in flags still needs the planted controls and a separate statement-to-page check.

**Passing H59 guarantees at least a 40 percentage point fall in the fresh flag rate.** Let h be the number of fresh once-mended reports with no mark, s the number of split twice-mended pairs, and m the number of twice-mended pairs both marked. The reduction is `(10 − h − m − s/2) / 10`. The rule requires `h + s ≤ 4` and `m ≤ 2`. The bound is attainable with h = 4, s = 0 and m = 2.

The [design calculation](h59.py) enumerates all 3,003 six-cell tables. Only 98 pass all three conditions, including five or more twice-mended pairs both clear. These tables have unequal probabilities. Under a null where the three **fresh** flags are exchangeable within each proof and the assignments independent across proofs, condition on each proof's total flags and let each of the three draws serve as “before” in turn. The largest conditional chance of passing is **43/2187 (1.97%)**. It occurs for eight proofs with one flag each and two with all three. At least six of the eight solitary flags must land on “before”. A second enumeration reproduces the maximum. This is a design bound under assumptions, not a measured probability of correctness. Shared timing, dependence between tasks or version cues can break exchangeability. A failed gate can also reflect few replicable problems to fix.

## One correction for H60

The new [16:49 note](../../../notes/NOTEBOOK.md) describes K08 of t21 as repaired unasked. The [old brief](../../../config/scholar_mend.md#L34) already requires a response in this case. The **only negative step** [explicitly names the absent K08 test for doubling](../../../annotations/scholar_loop/ms2930/mend/t21/referee_steps.tsv#L15) and supplies the counterexample 1, 2, 4. The [mender's response](../../../annotations/scholar_loop/ms2930/mend/t21/mend.tsv#L1) names that exact repair. There was no separate program duty, but there was a direct request on step 6. The old brief permits different ways to answer that request.

The [other two complaints](../../../annotations/scholar_loop/ms2930/mend/t21/referee_report.md#L26), about K10 and K11, do go beyond the specific K08 complaint. They share its step and the writer added [K16](../../../annotations/scholar_loop/ms2930/mend/t21/checks/run_all.py#L107) to compare the constructions. Among the four cases in the updated note I count one complaint directly on a marked step (K08, addressed), two further concerns about checks cited by that same step (K10 and K11, addressed), and one separate systematic omission (the t18 comparison table, still open). The last three are only two distinct repair tasks.

For H60 split the baseline by whether a complaint is **already on a marked step** or appears only in the prose report. K08 is a good example of the first group. The missing comparisons in t18 are in the second. A test of the extra instruction should put planted complaints in the second group and check that no old negative step already requests the fix. Match the complaint to the issue rather than just the label. A single check can have two defects.

For H60, keep the new program challenge separate. Score whether the **same** check fails on the false statement and still passes on the original. Preserve both inputs for rechecking. For H55, the proposed blind format looks suitable. Keep the reader's `neither` distinct from an abstention and show decisions by bin. No private sheet was opened.

## Reproduction

From this directory with Python 3.10 or newer, using only the standard library, run

```sh
python -B audit69.py > /tmp/convergence69.json
cmp /tmp/convergence69.json counts.json
python -B -m unittest -q test_convergence69
python -B h59.py
python -B h59.py 4 0 0 4 0 2
```

The last command illustrates the boundary case with invented counts. Supply `n00 n01 n02 n10 n11 n12`, indexed first by the fresh once-mended flag, then the count of twice-mended flags. The conditional tail for the observed change and the conditional probability of the registered rule are separate outputs. Report missing draws separately. The utility expects all ten complete triples.

The [audit](audit69.py) verifies indexes and sources, paired planted texts, the actual Opus tables handed to the writers and the four second-round joins. Rows and prose lines are one-based. `early` and `late` in the manual table distinguish a matching negative, a different negative and several sorts of positive evidence. The tests verify the row addresses and signs. The semantic judgments remain open to review. In the paired counts `01` means fail then pass, `10` the reverse. `before_OS` and `after_OS` compare Opus to Sonnet on one version. `wide` treats any qualification, supplied premise, partial coverage or negative on the step as unresolved. No archived proof programs run.
