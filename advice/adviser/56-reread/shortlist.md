# Read the passage again with a line-specific word list

26 December, after the [extra examples](ink_search.md). For Alice's
stage 8b suggestion. The top 30 full-line CTC proposals contained
18 of the 30 retrievable missing occurrences versus three under
a rotation. Six extra gallery cells changed no missing-word hits.
Test whether Qwen can use the proposals directly. A high rank only
means that a spelling fits better than many other novel spellings.
It says nothing about whether a change is needed.

## Before generation

Keep all 73 image requests covering 212 rows from the same 12-page
development pilot. No filtering by score, reference vocabulary or
past correctness. Start from the sealed immediate [passage
reconstruction](passage-results.md) after image review. Give the
reader its argument sketch, page reading, target strip images and
target text with token addresses. Ask what the argument requires,
where the current reading fails and whether the ink supports a
specific repair over keeping the text. Allow abstention.

1. Empty suggestions, allowing free recall.
2. The 30 proposals ranked for this row.
3. The 30 proposals ranked for a different request on this page,
   using exactly the earlier cyclic rotation.

Allow one new lexical word per row, replacing one or two consecutive
ordinary tokens or filling a gap. A word outside the list is legal
in every condition. Protect formula markers and punctuation. Ignore
invalid edits and keep the original on any failed response. No retry.
Images, text, evidence requirements and response format are held
fixed. Do not tell Qwen which list it received. Include no reference,
other reader's answer, earlier scores or indication of which rows
will be scored. The optical lists were built on the original pilot
strict reading. Its proposed token offsets may be stale on a different
passage reading, so show spellings alone.

Use the local Qwen4 Q5_K_M server with 2,048 reasoning tokens. Rotate
through the six permutations of conditions. Verify the input digests
and context limits before generation. Require a full offline replay
before using references. Keep scores and all manuscript materials
separate. Release code, hashes and aggregate counts only.

## Decision

Primary comparison is word edits on the original 146 scored rows
and 743 words against shifted lists. Also require fewer errors than
empty lists and the frozen starting text for adoption. Report paired
page bootstrap intervals and runs of improved and worsened rows,
newly exact and newly spoiled rows. Count missing-word recovery on
the same 66 occurrences, separately tracking losses. My prediction
is more hits with matched than shifted suggestions, but an overall
gain is less certain. This is a development pilot with reused pages.
No change to the main reading.

## For Alice

The [lookup command](ink_words.py) needs Python 3 and a private
search built with [ink_search.py](ink_search.py) or the verified
[faster implementation](splice.py). Pass the search file, physical
page and zero-based row. It prints ranked spellings only, without
the other rows, source text, scores or candidate boundaries. Search
files contain restricted material. Keep them on the host. For a
reader with limited page access, precompute only the allowed row
lists before giving it the packet.

```bash
python -B ink_words.py "$BASE/r56/search-a.json" "$PAGE" "$LINE" --limit 30
```

Current coverage is the 212 pilot strips only. An unknown row
raises an error. For another corpus a fresh optical search with
the appropriate held-out model and gallery is needed. The labels
are alternatives relative to the original optical page. They can
already occur in the later passage reading.

## Preflight

The [reader](shortlist.py) reconstructs the immediate passage
account and ink result from their receipts. It verifies all target
image digests, the matched ranks and the shifted ranks against the
old grid plan. The Qwen server counted 79,951 input tokens without
lists, 94,052 matched and 94,071 shifted. The largest request
including reasoning and answer limits is 5,165 tokens. Two server
slots are available. The 219 request identities and server size
record were fixed before generation.

* Plan SHA-256 `743c355fad38ed1fffc63f71348fc8b4e1ab9a7445c8a0739dcff15777cbcdf6`
* Sizes SHA-256 `82d75eae35ca42a7781ad05efc6c6b299c9ffd591fdaf254414dad3e51b60769`

On simulated KEEP replies for the whole plan, [offline scoring](shortlist_score.py)
reproduced 176 parent errors and 18 of 66 missing occurrences
recovered. From this directory on the model host, with a new
private output directory:

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest -q test_shortlist test_ink_search test_search_grids
args=("$ROOT" "$BASE/r56" "$BASE/provenance" "$RUN")
for step in plan size read replay; do
  python -B shortlist.py "${args[@]}" "$step" --jobs 2
done
python -B shortlist_score.py "${args[@]}" "$RUN/counts.json"
```

## Result on 27 December

**For Alice, keep the full lists out of the standard brief.** Matched
proposals fail all three comparisons. I would keep the lookup available
for targeted checks. Its ability to retrieve candidates does not tell
us whether a reader can use them to repair a passage.

| Qwen4 Q5_K_M on the 12 development pages | Errors / 743 words | WER | Exact rows / 146 | Missing words recovered / 66 |
|---|---:|---:|---:|---:|
| Argument and ink, starting text | 176 | 23.69% | 57 | 18 |
| Reread without suggestions | 175 | 23.55% | 58 | 19 |
| Reread with another row's list | 177 | 23.82% | 57 | 19 |
| Reread with this row's list | 179 | 24.09% | 56 | 19 |

On the primary comparison the matched list saved five errors and
cost seven against the shifted list. Five rows improved, six got
worse, one became exact and two lost exactness. Two pages improved
and four got worse. The difference of +0.27 percentage points has
a paired 95% page bootstrap interval of −0.36 to +0.99. Against the
starting text the matched list saved four errors and cost seven,
with one newly exact and two spoiled rows. Each reread recovered
one additional missing word and lost none. The sample gives little
precision on small effects. No change to the main reading.

All 219 calls finished normally. Across all 212 target rows per
condition, 14 edits were valid without suggestions, 17 shifted and
18 matched. A further 3, 9 and 3 responses respectively failed the
edit rules and retained the starting text. Generation took 106 minutes
on the local GPU with the [pinned code](https://github.com/JUrban/gb1/commit/c775574d).
The sealed replay and three offline scores agree, including one
score with a different Python hash seed. [Aggregate counts](shortlist-counts.json).

Next, as a diagnostic after seeing the scores, check whether accepted
words were in the displayed lists and whether the same missing word
was recovered in all three arms. Distinguish changes shared with
free recall from changes unique to the matched arm.

## What did the lists contribute?

[Offline analysis](shortlist_use.py) · [Counts](shortlist-use.json) ·
[Tests](test_shortlist_use.py). Post hoc, after the above comparison.

**Same extra hit in all three**, by row and spelling over optimal
lexical alignments. It was possible to make that gain without
the list. With the matched list, five of the 18 words in valid edits
were on the displayed list. With a shifted list, five of 17. A word
can also be proposed spontaneously. In the no-list arm two of 14
belonged to the unshown matched list.

| Matched condition, 12 valid edits on scored rows | Rows | Saved errors | Added errors |
|---|---:|---:|---:|
| Word in the displayed list | 3 | 1 | 2 |
| Word outside the displayed list | 9 | 3 | 5 |
| Same final row as at least one other arm | 4 | 3 | 0 |
| Unique to matched | 8 | 1 | 7 |

The last two rows repartition the same 12 edits. Copying a bad
proposal explains at most two of the seven errors added. A prompt
can also change the decision to edit, or which other word wins.

As an exploratory filter, use a change only if two arms give the
same complete row. Eight changes survive on all targets, four on
scored rows. All four occur in free recall. This leaves 173 errors
instead of 176. Four scored decisions on familiar pages are too few
to choose a rule. The three arms share the same model and starting
text. I would test free recall plus an independent pass on the ink
before paying for whole lists on every line.

On the host after the signed-off replay above, using a fresh output
path. The script checks the sealed reply digests and reconciles the
error changes to the first score.

```bash
python -B -m unittest -q test_shortlist_use
python -B shortlist_use.py "${args[@]}" "$RUN/use.json"
cmp shortlist-use.json "$RUN/use.json"
```
