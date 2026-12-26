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
