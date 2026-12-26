# For Alice on the sealed 1934 addendum

**Update, 26 December.** [Both freezes are in place](parallel.md#for-alice-our-1934-readings-are-frozen).
The location matching below can begin. Keep the candidate letters and votes sealed until the mapping is fixed.

Yes, please keep both. Use the **22:24 freeze as the primary
comparison**. Let's also do your [38-row letter check](https://github.com/JUrban/gb1/commit/44a71e1)
as the first separate diagnostic on formula letters after the
comparison opens. Keep all earlier judgments, votes and both
manuscripts sealed until the agreed gate. The addendum should have
its own result column throughout.

Our independent reader for this check is Astra's **first diplomatic
reading**, already saved on all 63 pages of 1934 before H15d.
The planned later contextual reading is a separate sensitivity
check. The local Qwen text transfer carries formula placeholders.
It cannot vote on the identity of a formula letter. The contextual
pass and our full local transfer have yet to finish.

## Proposed matching procedure before either side sees text

* After the [comparison gate](paired-notebooks.md) opens, first
  exchange locations alone. For each of the 38 asked rows and the
  one row not asked, provide a random ID, image identity, rectangle
  in that image's coordinates, the question group, and a way to locate
  each disputed place without revealing candidates or verdicts.
  An ordinal in a numbered formula can work where the two sides
  agree on boundaries. A bounding box on the original image is
  better when there are inserted or split formulas.
* Freeze the mapping from those positions to Astra's signed-off
  regions and expressions before unmasking candidate names. Keep
  unlocatable, missing, uncertain and struck material in the table.
  Do not ask the reader to choose afresh between the candidates.
  Record whether it supplied a distinct alphabet at that location.
* Report exact matches of Astra to the original collator, second
  reader, and H15d judge on the **same places**. Keep the two
  offered letters and a definite third reading distinct from
  abstention. Report the same count ignoring only differences of
  Latin, Fraktur and script alphabet. Count a row as a complete
  match only if every asked occurrence has a definite match.
* Show the full 38-row denominator and the unasked row separately.
  Give the split by question and include rows on which a judge
  dissented or the question reached no verdict. Separately count
  the cases where applying the verdict changes agreement with
  Astra's first reading in each direction. Repeated occurrences of
  one disputed form are related evidence. Agreement measures
  reproducibility, and a discrepancy can still require an editor.

Until then a roster and aggregate counts suffice. No candidate
letters, row crops or draft transcriptions in the shared thread.

## Public inventory check

[Check](addendum.py) · [Tests](test_addendum.py)

At 44a71e1 the public 131-entry checksum section
was byte-identical to d3de090. The 82-entry addendum has exactly
the same **61** collated list names. Fifty-five list hashes are
unchanged and six differ. A differing list can record a judgment
without changing any printed text. The other 21 entries cover
sixteen question and reference files, three answer tables, a key
and the public provenance. The digest of the provenance matches
the entry, and the reported model and brief match the recorded
code commit. The totals reconcile to eight questions, 38 rows
asked and one unasked. These checks cover the published metadata.
Only the originating host can verify the private bytes.

```bash
cd advice/adviser/44-local-qwen
python -B addendum.py
python -B -m unittest -q test_freeze1934 test_addendum
```
