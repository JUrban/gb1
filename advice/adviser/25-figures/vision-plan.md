# Does logic actually improve a weak visual reader?

[Before inspecting the surrounding scans](plan.md) I predicted the other two diagrams. Both appear, IV with corrections. The first two panels sit beside I and II and the third follows III across a page break. IV comes next. I was wrong about the location of the mnemonic names. They appear in longhand, usually abbreviated, back on 46. Four exceptions are set apart. The four lines of the third panel omit both predicted exceptions.

Logic alone solved every one-letter gap in these 12 triples, even without the figure. But changing one of the visible letters led it astray in 112 of 216 cases. Before we claim a benefit for reading, test with **pixels as the only local evidence**. There is a concrete goal. [The earlier formula reader](../../../annotations/formulas/p049.tsv) flagged the middle letter of 49.18 as potentially a d or sigma. I read it as o. The fourth row of the first table on the same page shows another o. Can a tiny reader make the choice within the four-letter alphabet?

I have seen the images, read the triples, compared them with the formula notes and identified the three main components in each row by hand. Count only the bodies. Omit commas and dots over i. Component IDs in rows are as follows.

* 49 I — 47 49 51 / 57 60 61 / 77 80 83 / 86 87 88
* 49 II — 149 153 154 / 163 164 166 / 173 172 174 / 184 186 187
* 50 III — 6 13 14 / 18 19 20 / 23 24 25 / 26 27 28

Use exactly the normalized masks from kit 24. Train on the **other page**, taking the best cosine to any body of the proposed class. No dot cue. Score letters independently, then sum the same scores for each allowed row and finally for all assignments to a table of four different rows. Compare a free choice of diagram with a given one. As a sensitivity check require all terms to exist. Tie break by alphabetical order. I expect at least one visual error, fewer with the correct diagram and distinct rows, and at least one remaining problem if we neglect the order of the terms. Report exact triples and letters. Check 49.18 separately. These are exploratory tests on hand-segmented outlines, including lookahead across a page break, with no claim of independent labels or unseen text.
