# How dependent is the H39 position count on edit ties?

26 December, after the [published totals](../../../annotations/ms1927/exchange_h39/RESULTS_q4.md)
at 89406faa. The two candidate alignments agree on a position in
119 of 133 located examples, with 65 matches to either candidate.
Our earlier [masked analysis](occurrence.md) gives 64 candidate
matches and uses different tokens and constraints. Similar totals
could hide different selections.

I will hold Alice's word splitting, packet row, decoded A1 row and
the two proposed spellings fixed. For each spelling consider all
cheapest alignments including an unmatched target. Require every
one to agree on a single nonempty position under both spellings.
I expect at least one of the 119 to have an alternative and expect
a preference for the chain in the German arm to survive dropping
such places. Report row ties separately. Compare the candidate
matches to the original masked method on the same row. No new
reader, private side key, score revision or held-back text.

Check the dynamic program exhaustively on small invented sequences
and compare to the public totals before filtering. Derive a
conservative bound on the German arm using only the number of
its lost choices and the public aggregate split, allowing every
lost choice to have favoured the chain.
