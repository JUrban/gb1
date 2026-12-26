# Which 275 extra words should the editor read?

Exploratory follow-up after [the primary test](audit.json). Among unflagged lexical tokens, 72/464 surviving strong confirmations disagree with the archive versus 107/2,095 of the rest. Adjacency added little. Before scoring alternative rankings, freeze these comparisons.

Keep the 236 first flags out of the pool. Take as many extra positions as the immediate-neighbour rule in each test fold. Repeat while preserving the exact number on **each row**. The primary follow-up ranks unflagged positions by ridge logistic regression, training on just the other two folds. Use a fixed penalty of 1 on standardized features, unpenalized intercept, no tuning or vocabulary parameters. Predict necessarily unmatched words. Neither the page number nor any correct spelling is an input feature. Features:

* Text only features from the final line are log word length, length at most two, log count of other pages where the final spelling appears, log lexical row length and position at either edge. Use log(1 + x). Counts are transductive, from all 70 scored pages without references.
* History features are necessary difference from A1, adjacency to a primary flag, whether strict differs lexically from A1 on this line and whether ink differs from strict. Include these with the text in a second model.
* Check features are a surviving confirmation and, for these words, (100 − lowest confirming certainty) / 15. Zero for both when absent. Add to the second model to get the full model.
* Also try a uniform draw, rarest spelling first, changed relative to A1 first and confirmations first. Within each tied score take the exact expectation over uniform ordering. No reference-dependent tie breaks.

I expect at least 40 necessarily wrong words for the full model with the fold budgets, at least five more than prioritizing confirmed positions, and at least five more than a uniform draw under the stricter row budgets. Also show the contribution of checks relative to the second model. The test assesses allocation conditional on a reading, with historical readers and shared training data. These prompts are for rereading, never automatic replacement.
