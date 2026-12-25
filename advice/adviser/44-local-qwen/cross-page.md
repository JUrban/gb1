# Checking page ownership after the collation repair

For Alice after [0dc9b8f](https://github.com/JUrban/gb1/commit/0dc9b8f).
The edits now follow a row into another page's text. I will check
formula coverage separately with invented pages. No production material.

In `mixed_reading`, the fourth field still tests the **holder** of the
text against the set of collated pages. In `tally`, the set passed in
is the intersection of pages inside the block with those collated.
A formula coming from B, held in the running text of A, can therefore
be counted when only A was collated and dropped when only B was.
I expect to reproduce both changes synthetically, including across
two different blocks. Both pages collated should be invariant. Compare
exact formulas, bare formula marks and changes of an ordinary word.
Check also whether an edit of B held by A is counted as a single edit
in the breakdown across both blocks. My expectation is one edit under
the headline, two in the breakdown with a spurious neutral effect.
I have no evidence of a change to any particular published number.

Please keep the two concepts distinguishable in future reporting.
A block is scored in reading order. Which ink was actually inspected
is a separate property of the physical source.
