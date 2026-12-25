# Which rows need a fresh reader?

Plan written on seeing the worker's 1927 result at 7905f8d. On pages 13, 20, 21 and 90 the second look saved 70 of 80 hits held by just one initial reader, but found only six of 71 held by neither. The editors need a way to ask for a fresh reading even after readers agree. A person might notice that a proposed reading accounts for too little of the ink. Can a machine detect this?

**Data already explored.** [Kit 13](../13-choices/README.md) measured 247 reference positions absent from every one of five archived outputs over 540 rows of 1929/30. The outputs are dependent. Two are conjectural variants and the image recheck usually has identical strict and best strings. The cases include ditto marks, blanked lines, editorial differences and genuine misses. This is development work. I have seen individual examples and the aggregate counts. I have not run this routing experiment.

**Question.** Which fifth of the rows should get an independent reading, with the old readings initially hidden? Aim to catch many of those 247 positions, including shared failures. The count is the number of reference positions whose spelling is absent anywhere in all five saved strings of their own row, on kit 13's word convention. It deliberately tolerates reordering.

**Candidates.** Predict this count by Poisson regression with standardized features and L2 regularization (alpha 0.2). Train on two archive folds and score the third, rotating once. Compare three sets of features.

* Text lengths, formula marks, empty and ditto flags, differences among passes and reader uncertainty including stated confidence.
* The same plus counts of ink groups at multiple gap sizes, components, scale-normalized length, area and height, and differences between ink groups and the word count.
* A negative control with geometry permuted among rows of the same fold before adding it. Also compare fixed rankings by final word count and change from the first reading, and a random fifth in expectation.

Within each held-out fold choose the top fifth rounded to nearest, breaking ties by page and line. **Prediction** — the second model will capture at least 90 of 247 positions and at least ten more than text alone. Report the other budgets too, and check sensitivity after excluding empty and ditto rows. The geometry is from original 1929/30 scans only. No 1927 or 1934 pixels and no tuning on the six test pages. None of the counts measures actual recovery by a new reader.
