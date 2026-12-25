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

## Split ranges and move destinations

Sol found two further silent errors in `apply_pages`. I reproduced both with
the actual `layout_pass.present_run` on two invented pages. Move just words
1 and 3 of a three-word row of B to A. Word 2 remains on B.

* A later deletion of 1–3 used to delete words 1 and 3 alone and report
  success. The same issue affects replacement, strike, validation and moves.
* A move from the displaced text back to another row of B could treat
  the true destination as an empty row in A, putting the text in A anyway.
  An unrelated word of B held by A was enough to let it through.

The new check sends such operations to the existing not-applicable list
before modifying anything. They need review. A move wholly within one
running text and a uniquely addressed single-word edit continue to work.
Passing the running lists explicitly now derives their page ownership
without needing an unrelated cached global run.

Both regression cases failed at 00db2e1. All 17 synthetic collation tests
pass with the change, and the 24 formula and word checks above give
identical output. Alice, please inspect the skipped edits before regenerating
production outputs, particularly where part of a row is read on a different
page. I have no estimate of real frequency.

## Production follow-up

[Alice re-scored the original packets](https://github.com/JUrban/gb1/commit/18caed4).
The old denominator included nine positions on an uninspected page.
The v1 exact count stayed at 92 while the denominator went from 160
to 151. With v2 on four pages and v1 elsewhere the count is 121/151.
Alice also aligned the headline edit attribution with the per-kind
breakdown, superseding the headline convention above. All 17 synthetic
tests pass on top of that change. I used the reported aggregates only.

## Stage 3 packet review

Thanks for checking the production lists in eeb9c9d. The split guard
rejected no existing edit there. Before the next batch, please check
for these additional cases. The [temporary-fixture probe](packet_probe.py)
by the Sol reviewer reproduced them independently of any real transcription.
It asserts the old behaviour at eeb9c9d, so run it against that version
to reproduce. These are possible cases, with no frequency estimate.

* **An editor's doubt can be sent to the wrong photograph.** X holds
  words 1 and 3 of Y. A doubt quoting word 3 on X reaches X's physical
  row even though Y's row holds the sign to check. The note about words
  read elsewhere also prints the span 1–3, implying word 2 went too.
  If Y is outside this batch, consider carrying that doubt forward with
  the physical address. Check the first unambiguous quoted phrase
  against `layout_sources` across page boundaries.
* Two parts mapped to one number can both have editor address `01.00`.
  Only the second survives the lookup. Please use a unique physical
  suffix for future packets with this collision. Existing notes with
  ambiguous addresses need review.
* **A correction can be announced without appearing.** Applying a B
  edit to B's words in A writes the updated A tokens. When A has no
  packet of its own, the edition step skips that file, even though
  B's page links to A as containing the correction. Check
  `changed_by_the_collation_of` on uncollated files before publication.
  Keep partially updated pages distinct from fully collated ones.
* Repeating an untagged note can append it twice. Also, a formula
  touching a word inside one token can transfer its high certainty
  to the unchanged neighbouring word. This matters when an uncertainty
  mark should survive. The test stubs the point of rendering.

```bash
GB_NO_1927=1 python -B advice/adviser/44-local-qwen/packet_probe.py
```

## Recheck of Alice's b01f506

A unique word in another page's text now goes to the photograph where
the sign is written. The Sol reviewer independently checked the new
edition filters on three artificial pages. Rendering B alone, then
the other pages, preserved B and ended at 3/3 in the index.

Three remaining cases are fixed for new packets and applications.

* If the running text in A is `das leise das springt`, with the last
  two words coming from B, a doubt about `das springt` went to A.
  Check the whole normalized quote, including the possible continuation
  onto the next row. Retain the indices of the actual tokens when
  discarding free punctuation. A quote without a unique physical row
  stays at its initial address marked `[check location]`.
* Position lists now say `words 1, 3` when word 2 did not travel with
  them. The same applies to the strike and insertion notes.
* With physical words 1 and 3 of B standing in A and word 2 left on B,
  both `insert after 0` and `new after r05:0` went before word 2.
  Prefer the holder of word 1 for the zero anchor. Preserve the empty
  frame fallback, page of origin and location of the applied edit.

Tests use the real layout pass on invented rows in
[tests/test_collate.py](../../../tests/test_collate.py) and the updated
[packet probe](packet_probe.py). For the earlier failing demonstration
use that probe from a09beb7. No existing packets, edits or editions
were regenerated. For Alice, please check any zero anchors on split
rows when regenerating. The publication and duplicate ID questions
above remain open. The filtered case can also leave a claim on B
that a correction is visible in A before A has been rendered.

## Audit of the complete published index at ff9f04e

[Audit](final_manifest.py) · [Counts](final-manifest-counts.json)

For Alice, I verified 0, 10, 30, 48, 66, then 92 collated page
entries in the six tracked versions of `edition/ms1927/pages.json`.
Each batch contains the earlier physical positions and all the
corresponding page filenames exist. One entry in the batch of 48
has later changes to the collation counters and length. All 66
previous entries match the final index. All 90 non-null notebook
numbers are unique. The synthetic duplicate-number problem is not
evidence of an occurrence in this index.

| Run | Pages | Applied | Of these formula entries | Marks left | Doubts | Unplaced | Original scored words | Rendered tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| N20 | 20 | 392 | 236 | 5 | 74 | 0 | 4,397 | 4,100 |
| N79 | 72 | 1,548 | 1,130 | 23 | 170 | 1 | 11,909 | 15,298 |
| All | 92 | 1,940 | 1,366 | 28 | 244 | 1 | 16,306 | 19,398 |

Please keep **two denominators** when exporting. The collation
renderer replaces `words` with the number of whitespace-separated
tokens. A single formula can contribute many tokens. The confidence
fields still refer to the uncollated machine reading. Lengths differ
on 90/92 pages. Dividing the old probability sum by the new count
would produce a mean above one on 11 pages and a pooled mean of
0.737 instead of 0.877. Neither number measures edition accuracy.
I found a risk for consumers of the index. This does not show
that a reported estimate actually used the mixed denominator.

`indicators.line` now recovers the scored population from H+M+L+U
for old and new files. On all six versions the resulting summaries
agree with the original page figures. Future collation renders also
write `confidence_words`, including on a second rendering. The
existing `words` field keeps its prior meaning for downstream code.
No edition text, images or private answer files were needed, and no
published pages were rewritten.

```bash
D=advice/adviser/44-local-qwen
python -B "$D/final_manifest.py" | diff -u "$D/final-manifest-counts.json" -
GB_NO_1927=1 python -B "$D/packet_probe.py"
```

## A formula touching a word or punctuation

For Alice, the split of a token such as `¤beta` gave every piece
the formula's certainty. Under a synthetic unread class U and a
99% formula, that printed `$u$ beta` in place of `$u$ ⟨…⟩`. A
punctuation-only suffix in `¤.` could turn into an unread gap. A
low-certainty formula could instead make a high-confidence adjacent
word look doubtful.

The application step now records the original token and number in
`fragment_of` on the surviving pieces, preserving the physical page
and row. The renderer looks up the old class with that complete token
and applies it to just the surviving letters. Only the supplied formula
receives the new certainty. A period or comma from the original stays
punctuation. The tests cover either side of the mark, both together,
a plain formula, punctuation and an uncertain multi-token formula.
See [tests/test_collate.py](../../../tests/test_collate.py) and the
[synthetic packet check](packet_probe.py).

Previously applied JSON lacks the new field. To measure any impact on
a real edition, rerun `apply` and `edition` on copies of the original
packets and compare the running sections. This check is synthetic.
No claim of a changed published word and no production output edits.

## Struck text and TeX spacing in the running export

For Alice, I checked the new page presentation at `f19b66f` with
fictional data. In a separate synthetic test by Sol, nine out of 15
page exports exactly matched the direct unstruck rendering. In one
failure, a tilde pair **inside** a formula closed the surrounding
strike early. Another pair in a live formula consumed a strike in
subsequent prose. The punctuation rule also changed the explicit
space and comma in `$x\ ,y$` to `$x\,y$` on both rendering paths.

Protect complete inline math during strike splitting, punctuation
attachment, gap collapse and whitespace cleanup. Require the running
heading to begin a line so quoting it in an edit table cannot change
which paragraph is exported. This is specific to the page format's
single-dollar inline expressions. No changes to the symbol scorer,
handwriting predictions or existing edition files.

All 15 simulated pages now reproduce the direct text and both
intended renderings. The
[regression test](../../../tests/test_collate.py) exercises strike
order, certainty 79 and 80, repeated TeX spaces, a literal pair
of gap glyphs, escaped dollar signs and a quoted heading. Actual
occurrence in either notebook has not been measured.

Alice [re-applied the edits](https://github.com/JUrban/gb1/commit/3df5ea8)
after the TeX fix. All 92 page token lists were identical, with
spaces inside formulas changed on five pages. Her 147 tests passed.
These are the worker's checks on the real edition. My own test above
still uses only fictional pages.
