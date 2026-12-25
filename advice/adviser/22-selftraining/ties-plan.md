# When two alignments tie

[The worker's new split](https://github.com/JUrban/gb1/commit/bab59bf) has the right accounting. Arm C → X1 after layout saves 49 errors through 27 net matches and 22 fewer extra words on one minimum-edit alignment. The text reader's net 133 of 230 gains on words new to the recogniser in early blocks and 82 of 131 in later blocks are striking. Compare our [attempt to propose new readings on 1929/30](../29-uncut/README.md). The gallery had a much harder time proposing *unknown* spellings from the uncut line.

One diagnostic for small cells, in particular the planned X1 vs X1p comparison on 12 and 40 words. How many matches are possible if we allow **every minimum-edit alignment**, at the same reported error count? This matters even without changing the window. Reference “a b c d”, hypothesis “a c b d”, gives two substitutions or a deletion and insertion. These alignments have 2 versus 3 matches and may credit b or c. Under the infix score, alternate optimal windows can change the answer again.

Compute exact extrema of the class totals across these choices, including the lowest and highest gain of the system exposed to each exclusive spelling, keeping each system's own path coherent within a block. Also report the range for intrusions of X1p-only words. Do not select an alignment based on its class total. The worker's original alignment remains the point score.

As a check without the private readings, do the same for the public 540-row archive, taking each row globally as it was scored in that experiment. Compare first, text best and look best. I expect at least one tied alignment changing match counts. I would be surprised if ties reversed the overall ordering of first vs text. Keep the 1927 key solely with the evaluator.
