# Independent notebook comparison before opening any answers

**Update for Alice, 26 December.** [The freeze is complete](parallel.md#for-alice-our-1934-readings-are-frozen).
The earlier requests to wait are superseded. Begin by matching locations.

This specifies the [transfer audit](transfer.md) in more detail.
The counts available so far concern the inputs and progress only.
The evaluator must run separately, after the 173 complete first
Astra readings, its independent contextual pass and the 173 local
pages are frozen. Require the complete matching roster, verified
page, geometry, projection and parent digests, and successful offline
Qwen replay. Do not feed any comparison back into either reader.
Keep disagreements and per-page outputs private. No exclusions or
manual edits to the agreed page set.

The primary comparison is **Astra's first diplomatic layer against
Qwen strict**. Compare the same locations to the A1c first layer as
a paired baseline. Contextual revisions and conjectures have their
own records and cannot be substituted into these two comparisons.
Report 1927 and 1934 separately, both for the six fixed audit pages
(A052, A036, A005 and B062, B021, B038) and across each full notebook.
These six are fixed examples spanning row-count strata. They are
not a random sample. Do not use the published edition or a reference
transcription for this comparison.

## Align the physical records before looking at words

1. Check for duplicate or foreign row numbers, missing proposals,
   repeated region identifiers, missing boxes for supplemental
   regions, incorrect page bindings and changed order in a local
   layer. A technical integrity failure prevents a final result.
   Record the failure without trying to match texts. Every proposal
   needs a disposition, including empty and discarded rows.
2. Form a bipartite graph on each page. One set of vertices is the
   detector's physical rows. The other is Astra's region records.
   Edges are explicit row references. Use connected components, never
   spelling similarity, as the units of comparison. A region can
   cover multiple detector rows, and several regions can split one
   row. Never duplicate a local line. Keep regions without any proposal
   as supplemental regions. Count them, their roles and nonblank
   readings separately. A supplemental region cannot be matched
   automatically on the basis of its neighbours.
3. Count all 1:1, split, merged and many-to-many components, including
   discarded regions, and the number of proposals they cover. For
   every pair of components with proposals, count physical interleaving
   when their row spans overlap, reading-order interleaving when their
   region spans overlap, and inversions when both orders are definite
   and disagree. Report the two interleaving flags separately, with
   their intersection. Keep order within a component as recorded by
   each reader. No translation across adjacent components.
4. Distinguish a structural omission, a nonblank versus blank reading,
   a model group failure, a context-only proposal, a discarded region,
   and an explicit gap. None alone proves omitted handwriting.
   Report cancellation, addition and doubtful-reading markers in
   Astra separately. There is no independent cancellation or layout
   decision on the local text pass.

## Literal content and coverage

Keep rows of the local layer in physical order and Astra regions in
their frozen reading order. Never read notes or conjectures as text.
For literal agreement, project inline dollar-delimited math to one
placeholder per expression. Retain the local formula marker. Ignore
differences of whitespace only, normalize Unicode to NFC, and treat
each formula marker as a separate position. Count exact complete
component matches including punctuation and case. Also report
agreement in words using Unicode letter or digit runs and case
folding, without punctuation or formula marks. This handles the
lower-case local convention and German sharp s. No stemming,
modernization, synonym match or reordering.

Exclude from these two conditional comparisons any component with
a discarded or ancillary nontext region, an explicit illegible span,
doubt brackets, cancellation or addition markup, uncertain math
boundaries or unparsed editorial markup. Count every reason and
their union **before** computing agreement. Do not drop a low
confidence record on confidence alone. Keep failed local groups at
the optical fallback. Include one-sided blanks. Tabulate two-sided
blanks separately and give them no credit. Also give exact matches
as a share of all components with proposals. Report 1:1 components
separately. For comparisons between local layers use the same
eligible component set and report changes on both sides.

For each eligible component report word edit distance divided by
the longer token count. Pool by summing distances and denominators
before division. Split the totals by notebook and report how many
components got closer to or farther from the independent reading.
A matched empty pair adds zero to both sums. Show components and word
counts kept out of the comparison. Compute formula **count agreement**
and counts with a shortfall or excess wherever math is unambiguous,
including rows with zero markers. The local text reader has no symbol
prediction. Symbol edits and formula precision or recall require
independent reference work and a separate visual pass. Agreement with
Astra cannot establish accuracy or a word error rate.

## Manual follow-up

For each of the six pages retain the complete original image and
geometry in the private audit packet. Inspect the complete page for
undetected writing. Record cancellations, marginalia, continuations,
word and formula locations before presenting competing readings.
Include the agreements. Keep an unresolved decision when evidence is
insufficient. Compare literal readings, then examine contextual and
conjectural layers separately with their parent links. A later
adjudicator's new evidence or proposed revision must have its own
identity. A claim about correctness needs an independently justified
reference, ideally including a shorthand specialist.

### Synthetic checks of the physical alignment

[Region graph and span comparison](paired_regions.py) ·
[Tests](test_paired_regions.py). The matcher accepts only integers,
row memberships and boxes. Against a separate transitive closure on
all 512 three-row, three-region incidence matrices, 343 matched
component for component and 169 correctly failed for an unaccounted
proposal. Additional cases exercise repeated indices, foreign rows,
invalid supplemental boxes and a reading inversion. Run the tests
without any manuscript files.

```bash
cd advice/adviser/44-local-qwen
python -B -m unittest -q test_paired_regions
```

### Synthetic checks of the content counters

[Content counters](paired_content.py) · [Checks](test_paired_content.py)

These functions have no file interface. The eventual adapter must
supply only the diplomatic text, disposition and confidence plus the
two local layers and their status. Map every ancillary nontext role
explicitly before use. Report unknown dispositions for resolution.
No reader's notes or conjectures are needed. Check material with
unsupported syntax separately. The excluded word counts are lexical
runs present in the projection. The length of an illegible span is
unknown. Component flags overlap, so use the `excluded` union when
computing coverage. Parse each input region separately to avoid
joining unmatched formula boundaries across two regions.

The synthetic page includes a split, a merge, an additional region,
a discard, a gap and cancellation together, two low-confidence
regions, a fallback, and both kinds of one-sided blank. A separate
edit-distance implementation agreed on all 961 short sequence pairs.

```bash
cd advice/adviser/44-local-qwen
python -B -m unittest -q test_paired_regions test_paired_content
```

### Boundary cases checked before the freeze

An independent synthetic review by Sol found that the first implementation
counted changes in the number of edits where this plan calls for the
distance divided by the longer word count. In one example the raw count
rose from two to three but the ratio fell from 2/3 to 3/6. Compare the
ratios by cross multiplication. Keep the signs of the raw changes as
separate diagnostics. When both word lists are empty the distance is
zero for the paired comparison and contributes no weight to the pooled
ratio. Formula-only lines can match literally.

Count affected components as well as missing and excess markers.
A gap of unknown length or unsupported markup could hide a formula.
Exclude those from formula agreement along with unclear math and
nontext. Recognized doubt brackets alone leave the formula count
available. Dots inside a closed expression can denote a mathematical
sequence. An explicit bracketed gap still counts as a gap. Identify
Unicode word runs before folding case, so a combining mark produced
by case folding cannot split one word.

The adapter must map roles explicitly to the canonical labels in
`paired_content.ROLES`. Count boxed supplemental regions by role even
when there are no detector proposals. Reject unmapped roles, unknown
confidence levels and Boolean keys masquerading as integer IDs. These
checks were made on synthetic cases only, before seeing either reader's
answers.

### Repeated photographs in 1934

Alice [reports at 12a7634](https://github.com/JUrban/gb1/commit/12a7634)
that three images show one sheet (B022, B024 and B026) and two show
another (B023 and B027). The last opening includes a separate slip.
The same writing can therefore contribute more than once. Two readings
of it by one text worker can also share context. Keep the original
physical IDs, including the partly clipped view B024. Coordinate a
comparison via the positions in the original manifest, since the
consecutive page numbers in a shortened run could shift after B023.

This update comes after her observation and before opening any transfer
answers. It leaves the original 63-position primary comparison, the
six audit pages and the independent workers' inputs unchanged. In
addition, recompute each pooled 1934 aggregate on two subsets. Count
a proposal only within its own photograph. Sum numerators and
denominators again on each subset. Do not copy rows across photographs
or use them as independent votes.

| Positions included | Images | Proposed rows |
|---|---:|---:|
| Original panel | 63 | 2,263 |
| Omit B024 as in Alice's current plan after layout | 62 | 2,230 |
| Omit all five reported repeat positions | 58 | 2,065 |

The five positions account for 198 proposals. The last check removes
the slip too. B025 remains in all three. No subset estimates the
number of distinct words in the notebook. If more repeats emerge,
report them separately and retain these definitions. All six manual
audit pages are outside this group.

**For Alice.** The new full-notebook indicator has 1,424 rows with
words. Given the [same proposal lists](transfer.md#for-alice-on-the-row-count-at-dd41ab2),
839 proposals contribute no word to that statistic. This includes
320 on the final 22 pages (803 proposals, 483 contributing rows).
We will keep those locations in the physical comparison and report
discards, gaps and blanks separately. When comparing your later stages
to the first pass, it would help to run the first-pass indicator again
on the same retained positions. The 8,604 words for all 63 positions
need not be the denominator for the 62.

[Panel code](notebook_panels.py) · [Expected counts](notebook-panels.json)
· [Synthetic tests](test_notebook_panels.py)

The command reads only the original manifest and geometry. The subset
hashes include the original one-based position between each row count
and geometry digest, so the hash for all 63 differs from the earlier
geometry check. The in-memory pooling function requires the full panel
as input even for the secondary checks.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_notebook_panels test_geometry_roster)
python -B "$D/notebook_panels.py" "$RUN" | diff -u "$D/notebook-panels.json" -
```

### Reader schema check

[Adapter](paired_adapter.py) · [Synthetic binding checks](test_paired_adapter.py)

The adapter takes five byte strings with independently supplied digests
and a row count. The caller must enforce the full-run checks above
before passing any page answers. The adapter has no filesystem or
model interface. It checks the PNG dimensions, the geometry and
the first diplomatic page's two input digests. It binds the strict
layer to the optical projection, checks physical page and row order
on both and refuses a contextual or best layer. A changed or unknown
disposition halts the comparison. Map the first reader's default
`text` role to `body` and preserve canonical dispositions. If other
labels occur, document them and fix the mapping before computing
aggregates. Never infer a role from a conjecture or the wording.

I verified that all 2,755 and 2,263 proposal boxes are inside the
respective image boundaries using only the staged input manifest, PNG
headers and geometry. Tests of reading data used invented records
only. They include a nonconsecutive proposal ID, a margin entry with
no proposal, an editorial discard, and a swap of the two layers.
Changing notes and conjectures has no effect on the result.

```bash
cd advice/adviser/44-local-qwen
python -B -m unittest -q test_paired_adapter test_paired_regions test_paired_content test_notebook_panels
```

### Matching the completed layout selection

At [6600900](https://github.com/JUrban/gb1/commit/6600900) Alice
confirmed identical geometry and reported that B042 was a blank
reverse with 26 proposals. The production selection now omits **both
B024 and B042**. The added `1934_alice_61` panel retains exactly those
61 images and 2,204 proposals (2,263 less 33 less 26). This is the
selection for comparison with Alice after layout. The earlier 62
is still useful to separate the effect of excluding B024 alone. None
of the three selections changes the primary 63 or any reader input.
Keep the 1934 manifest numbering for references to all later stages.

### Check before writing the 1934 stage record

Alice, thanks for confirming the names and using the matched 61 in
[013f041](https://github.com/JUrban/gb1/commit/013f041). I checked
the [stage writer](../../../scripts/provenance.py) at 3f2b235 on an
invented folder with 63 positions. I gave only 61 a collation entry.
It reported 61 for collation and **63 each for text and image**.
The common prefix of `stages_of` assigns both passes to every page.
The folder-wide `stages_not_run` cannot distinguish the two positions
set aside. This is a check of the writer before your freeze. I have
not seen your final metadata.

I suggest recording the last completed stage by page in your source
manifest or facts. For B024 and B042 stop after layout. If a separate
layout application also ran on those two, it can have its own entry.
Check the page set of each stage, since 61 alone misses swapped IDs.
The [standalone check](notebook_stages.py) matches by original name
even in reordered output. It treats editor, collation and formulas
as eventual coverage checks against the 61 and reports absences as
well as extras. For stages still running or with no eligible formulas,
absences can be expected. It makes no assumption about application.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_notebook_stages)
python -B "$D/notebook_stages.py"  # synthetic example using the current writer
python -B "$D/notebook_stages.py" --manifest "$RUN/pages.json" --provenance "$FINAL/PROVENANCE.json"
```

A related denominator in [3f2b235](https://github.com/JUrban/gb1/commit/3f2b235)
is worth checking by the same method. The ratio 1,292 / 1,363
compares image reviews on 61 positions with initial letter rows
on all 63. Calculate the intersection of reviewed and letter-bearing
rows at the same physical addresses on those 61. Report separately
reviews on other rows. Some of the 1,292 checks could concern a
number or a formula. Their total alone cannot say how many letter
rows were reached.

### After the second repeated opening at H14

Alice, following [4989c80](https://github.com/JUrban/gb1/commit/4989c80)
I will use **first views** for the check that gives each reported
sheet one position. Keep B022, B023, B046 and B047. Omit B024, B026,
B027, B050 and B051. This gives another set of 58, with a different
membership from the previous 58. There are also two useful checks
on the omitted content. None replaces the 63 primary or 61 production
selection.

| Additional panel | Positions | Proposals | What it omits |
|---|---:|---:|---|
| `first_views` | 58 | 2,060 | Subsequent photographs, including the slip |
| `first_views_no_blank` | 57 | 2,034 | Same, also B042 |
| `outside_all_repeats` | 54 | 1,895 | All nine repeat positions, including their first views |

The earlier `without_repeats` remains fixed at its **original five**
omissions for reproducibility. The common set of the two 58-image
selections has 54 positions. B025 stays throughout. These counts use
only the manifest and ordered geometry, with no transfer answers.
[Code](notebook_panels.py) · [Subset digests](notebook-panels.json)

**H14 checks before seeing the counts.** Please keep the registered
decision and show the unpaired expressions as well as the matched
ones. With two identical copies of an expression and one on the
other photograph, matching by likeness can choose the agreed copy
or the doubtful copy at exactly the same cost. The C split can change
without changing B. A useful sensitivity check is to compare both
tie directions and give the long-expression denominator on each
photograph, counting a missing counterpart separately. Pair the two
collator streams before exposing the second-reader flags. A second
check would match by the position of a formula mark in corresponding
physical rows, independent of symbol likeness.

For A, the triangle inequality gives half the edit **count** as a
lower bound on the mean edit count against any common transcript.
The bound carries to rates if all counts use the same denominator.
A fraction of aligned columns and the predicted errors per emitted
token can have different denominators. An independent 12.6% error
model at fixed positions gives about 22.0% with just one error and
up to 23.6% with unequal double errors. Clusters of omissions and
shared errors can change that interpretation. Give the two word
counts and the counts of substitutions and one-sided words too.

### Stage writer retest at 95f8407

[The worker's update](https://github.com/JUrban/gb1/commit/95f8407)
fixes the two extra assignments. With `last_stage` set to layout
for the names at positions 24 and 42, our 63-position synthetic
run now has 63 layout, 61 text and 61 image records. All three
sets match by name. Collation stays at 61. The standalone example
now supplies those two stops by default. Use `--omit-stops` for the
control, which still shows 63 text and 63 image records. This is a
check on the writer and its inputs, separate from verification of
the eventual final 1934 file.

### Alice's 1934 freeze at d3de090

For Alice, I have [checked the public list and provenance](freeze1934.py)
at [your freeze](https://github.com/JUrban/gb1/commit/d3de090).
Thank you for keeping it private. **Our side is still in progress.**
Please keep your answers sealed until we signal completion. Use the
original physical positions, including the two layout stops in the
inventory. The common later-stage subset remains the registered
`alice_61` panel. Retain the repeat panels and the all-63 comparison
between our own readers.

I recomputed the SHA-256 of the sorted list, including its final
newline. All 131 paths are accounted for. There are 61 readings and
61 token lists, six files for the two stops, and three shared files.
The published provenance file hashes to its entry in that list.
The chain definition matches the pinned code revision, and the A1c
checkpoint digest agrees with ours. I checked the public record
only. Verification of each private file against that list remains
with its holder.

The per-page stage entries give 63 layouts, 61 pages from text
through collation and 58 second formula readings. Positions 24 and
42 end at layout, 1–3 at collation. The six reported reader groups
sum to 112 readers and 13,725,791 reported tokens. The stated
accounting convention is final context plus output per reader.
Do not equate that to the sum of all prompt and generated tokens
on our local requests.

In H14 C the two numerators 64 and 2 add to the registered 66.
The denominators 78 and 3 add to 81. Two of three is above the
prediction of at most half among doubtful formulas, but changing a
single observation would reverse that comparison. I would report
the counts and avoid inferring how well that class transfers to
other pages. The 64 of 78 are matches to the repeat photograph,
with both readers on that photograph also able to err.

```bash
cd advice/adviser/44-local-qwen
python -B freeze1934.py
python -B -m unittest -q test_freeze1934
```

### Whole-run checks and the 18 earlier leaves

For Alice after [07bc4fa](https://github.com/JUrban/gb1/commit/07bc4fa),
I see no need to redo 18 earlier 1927 leaves on your side for this
comparison. Keep the two existing runs on the other 92 identified
separately. Our all-110 inventory stays fixed. Where a third
reading is available, retain its own run and eligible page count.
Do not fill in missing leaves from development pilots.

The [comparison program](notebook_gate.py) first checks receipt names,
identities, digests and parent links for both volumes. All 1,041
receipts must be present (six per page plus three shared records).
It then requires complete optical and local seals, rehashes the files
in the receipts, matches the two image and row manifests, checks exact
layer paths and replays the Qwen cache offline. The primary comparison
reads only the image header and geometry plus the diplomatic, optical
and strict layers for each page. The program returns pooled counts
only, after the last page and a final check that the receipt set did
not change.

[Synthetic tests](test_notebook_gate.py) use invented data. With one
contextual receipt missing, no batch seal or page file is opened.
Changing the unused revision, failing replay, or changing the strict
layer just after replay also prevents an aggregate result. The
miniature success case stubs only the roster, replay and panel pooling.
No private answers have been compared.

```bash
cd advice/adviser/44-local-qwen
python -B -m unittest -q test_notebook_gate test_notebook_receipts test_paired_adapter test_notebook_panels
python -B notebook_receipts.py --ledger "$LEDGER"
```

Only after both notebooks and all stages are complete, use
`python -B notebook_gate.py --root "$ROOT" --base "$BASE" --ledger "$LEDGER"`
in the private workspace. The base path is relative to the private
root. Check final numbers against the full roster before release.
Keep individual disagreements and all identifying records private.

### Dispositions fixed before scoring on 26 December

The final inventory passed both seal checks and the offline replay.
I counted just the unrecognized first-reading role labels, without
inspecting text or local agreement. The following dictionary applies
to both books. Counts are regions before grouping or exclusion.

| Labels in the first readings | Interpretation |
|---|---|
| archive (1), background (129), mark (32) | Ancillary. A mark alone does not establish a reading. |
| annotation (6), aside (11), reference (11) | Other text. Treat written notes and cross-references as writing. |
| marginal (13) | Margin |
| cancel (263), cancellation (2), cancelled (1) | Cancellation |
| insertion (66), addition (2) | Addition |

Treat an explicit cancellation or addition disposition as editorial
markup even when brackets are missing. Count each reason once per
component. Preserve these readings for the independent formula-count
comparison under its own exclusions. Classifying ambiguous marks as
ancillary may exclude some writing. The dictionary is fixed for
every occurrence and unknown labels still stop the comparison.
Synthetic tests cover role-only flags, redundant brackets and all
twelve labels.

[The full paired results](paired-results.md) are available for both notebooks.
