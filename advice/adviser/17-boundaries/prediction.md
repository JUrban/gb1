# 22.20 as a test of the word boundary

The manual comparison in [kit 16](../16-headings/grouping.md) matched the outline labelled *vorhaben* to the *vorhanden* of 31.16. An automatic search for the full outline returned the latter at position 1,070 among individual crops (486 among distinct spellings). That is a serious disagreement.

The interval [1260,1407) assigned to 22.20 word 10 cuts off 41 columns of its entry stroke and includes 315 pixels from the end of the preceding outline. The two outlines overlap horizontally. **Who owns each connected component?** In a first check on this example, removing all but the largest component made *vorhanden* the 424th example. Extending the left edge by 20 pixels and again taking the largest made it third. Extending by 40, 60 or 80 made it first, by 100 or 120 it sank far down the list. At that point the neighbour was larger. The query now includes someone else's word.

## Test specified before running on the other words

Keep the entire kit 16 search and all its default gallery crops. Exclude the query page as there. For each of the 4,670 queries compare four possible crops, with the same descriptor and no score fitting.

1. Existing rectangular cut restricted to the row (kit 16).
2. Keep just the largest component inside that cut.
3. Restore the entire component contributing the most ink inside the cut.
4. Restore all components contributing at least 60% **of their own area** to this cut. Abstain and use 1 if none. Use 1 for any unusable variant. The ordinary descriptor removes final components smaller than 12% of the largest by area.

Use the same column boundaries and row membership. First compare alternatives 3 and 4 to 1 in an asymmetric search changing the query only. Separately report results when changing the gallery as well. Count the times the top spelling became right or became wrong against the existing index, irrespective of how convincing an individual example looks. Report both the population and the subset where some component with at least 60% inside the query and at least 20% of its ink inside the crop was clipped by at least 10% of its own area (the 20% uses total ink of the **crop** as denominator). Of the held examples, 22.20 qualifies. Keep it separate from aggregate results.

I expect 3 to recover *vorhanden* for this query but harm multi-piece outlines elsewhere. My quantitative prediction is **at least a 3 percentage point gain** in exact first-spelling matches by 4 against 1 for that clipped subset excluding 22.20, changing just the query. If it fails, do not globally change boundaries. In all cases this is an editorial search experiment using known word locations. These are not measurements of transcription accuracy on new writing.
