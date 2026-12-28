# When does looking for another mark help?

After 027a39ae, worker through c0596ba9. On 89.18, the largest eligible
component for the first *ist* looks like a comma. A higher mark is
available. Can a scholar use examples from other photographs to choose a
better mark? Can a mistaken proposal also gain support by the same means?

## What I know before the scores

I extracted candidate components, counted the index labels and eligible
positions, and know the page 89 case. I have not compared the matches.
Use the study 95 component rule for hand-aligned normalized alphabetic
words of length 2–5. Drop flagged doubts and pages 25, 45, 64, 68, 85,
89, 91, 108, 113 and 123. Keep the four page 89 examples in a separate
demonstration, never as training or test cases. Exclude clipped components
and any assigned to two short-word boxes in the same page. Both page
and word positions are supplied. There are 330 boxes with at least two
candidates. I counted 176 with the target in the gallery, on 60 pages.

## Locked comparison

For each query use a vocabulary assembled without its photograph.
One reference per other photograph per word, earliest eligible address.
Use only bare words (written equals normalized), indexed logp at least
−1 and one component. Each allowed word needs four photographs. Use
the first four references in address order, alternating into A and B.
The sets share no examples and no photo within a word. A photo can
contribute different words to both sets. Score whole normalized
components by study 94 cosine similarity, averaged across the examples
of a word. Break ties by largest ink area then candidate order, and
alphabetically for words on one component. Use no text around the target.

1. On all multi-component queries with an available label compare the
   largest component to searching all components and words by mean
   similarity to all four references. Primary alternative: keep the
   largest-component prediction unless A and B independently pick the
   same **other component and word** in a full search. Report exact
   word gains and losses, pages, tied scores, and the upper limit if
   told which candidate to choose among all top-one outputs. Count
   separately cases with and without attached marks in the index.
2. On each same query test a proposed word. Force the proposal to be
   correct in one condition, and in another use its closest visual
   rival by mean similarity of their A examples to one another, with
   no query ink in that choice. Pick the component best supporting
   the proposal in A. Does B independently rank that word first there?
   Compare with B on the largest component. Repeat swapping A and B,
   selecting the rival afresh. Count newly confirmed and lost proposals
   on both sides. This is a simulated challenge. The true target here
   is known by design. Do not treat a prompted hit as blind recognition.

Prediction: agreement on a different component and word will reduce
harms compared with unconstrained search. I would try the agreement
rule for automatic changes only with at least five gains and at least
two gains for every harm. I expect the false proposals to gain some
confirmations too. A better spelling match does not prove the correct
physical word was located. No edits to the edition or benchmarks.
