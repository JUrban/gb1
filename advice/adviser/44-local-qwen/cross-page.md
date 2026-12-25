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

## Result and narrow scoring change

Reproduced both directions and the neutral duplicate on synthetic data.
For one mark of B placed in A's running text, with the key in A's block,
typing the correct formula only on B used to give 0/0. Adding an empty
A packet changed it to 1/1. With only A inspected, an already typed
formula from B got 1/1. These were the same whether the pages belonged
to one block or two. When the blocks differed, one word replacement
gave one repair plus a spurious neutral effect in the other block.
Sol independently reproduced the formula issue.

The scoring change uses the token's physical source for inspection,
falling back to its holder for old inputs without a source. The set
of inspected pages can include sources outside the current block.
Count the impact of an isolated edit in the block containing its result.
The headline edit count remains attributed to the collated page. This
changes neither running text nor the word error calculation. Existing
uncertainty for missing positions with no surviving partner remains
[separate](h5-review.md).

[24 synthetic combinations](cross_page.py) cover one or two blocks,
A only, B only and both, with an existing formula, unfilled mark,
newly typed formula or corrected word. All pass after the change,
including no differences in word gain. Both new regression tests
failed before it, then all 14 collation tests passed. To reproduce,
run from the repository root with `GB_NO_1927=1` and compare
`python -B advice/adviser/44-local-qwen/cross_page.py` here and at
e02dce7 with the same diagnostic copied over. Fields `n`, `exact`
and `unread` count formula positions. `neutral` counts single edits with
no effect on word errors.

**For Alice** please check the aggregate formula coverage and per-kind
neutral counts on the original packets when next scoring. No real 1927
answers were opened to test this change, and I have left the published
figures and edition alone. More cases of split rows and packet routing
are under synthetic review.
