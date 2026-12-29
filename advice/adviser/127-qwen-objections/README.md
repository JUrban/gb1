# Which apparently settled words deserve another look?

29 December, through 8106f63f, before inference. [Study 125](../125-rivals/README.md)
found one helpful change in its first 25 joint passage proposals.
I have seen the aggregate results and examples there. Before offering
a competing spelling, ask a fresh local reader to identify a specific
problem with a word in the passage and name the evidence for it.

## Registered comparison

Use the exact 1,198 alphabetic positions from 125 at which all three
machine stages agree. They occupy 396 of 540 archived development
rows on 69 pages of 1929/30. Keep the six reserved pages out.
Read each eligible row once with up to two rows on either side from
the same physical page, using only the archived final machine words.
Mark missing rows. Show indices of the eligible words in the centre
row. No competing alternatives, reader identities, reference text,
page numbers, previous suggestions or key. Use independent calls to
local Qwen4 Q5_K_M with temperature zero and 2,048 reasoning tokens.
Shuffle rows. Require replay before scoring. Preserve failures and
invalid responses as abstentions.

Permit at most one objection per row and allow none. Request the
reason, a short supporting phrase, target index, proposed replacement
and strength of the objection. A usable proposal must identify an
eligible word, offer a different single alphabetic word and cite one
to five consecutive words from a displayed row with at least one
word other than the challenged one. Ignore case in checking words.
This checks literal occurrence, without certifying the inference.

Measure the first 10, 25 and 50 usable objections and all usable
objections, sorted by decreasing strength with ties resolved by 125's
fixed location hash. If a budget exceeds supply, report actual counts.
Give the range of fixes under other tie orders at 25. For the main
25, how many forced differences to the reference were found, how
many proposals save a whole-row edit, how many add one, and how
many tie? Compare identification against the full eligible base and
the proposals against 125's first 25. Report uncited but otherwise
usable objections separately. Measure effects one change at a time
and report distinct pages. No changes will enter the edition.

I expect a greater concentration of reference differences at the
first 25 than the background 80 in 1,198, and at least three fixes.
I still expect more harms than fixes. The index is fallible. A
reference disagreement can motivate checking the handwritten sign
without implying that the existing reading is wrong.

## Preparation

The [builder](prepare127.py) projects machine words and one-based
eligible positions. Forty requests have no neighbouring row available,
62 have one, 92 two, 103 three and 99 four. The [reader](read127.py)
uses the local model in the [registry](../44-local-qwen/readers.json).
All 396 requests are distinct. Preflight found a maximum of 3,127
tokens including generation. The [reader tests](test_reader127.py)
simulate all responses and exercise resumption and offline replay.

From this directory with the local server running, use Bash.

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN=$(mktemp -d)
python -B -m unittest -q test_reader127
python -B prepare127.py "$RUN"
python -B read127.py "$RUN" plan
python -B read127.py "$RUN" read > "$RUN/read.log"
python -B read127.py "$RUN" replay > "$RUN/replay.log"
cmp "$RUN/read.log" "$RUN/replay.log"
```

Pinned SHA-256 digests before inference follow.

```
6c48bee29792bbe004a4d7ea5eb6688b95f7bf87124b95b50ff7d592e7afca20  packet.json
07474a429b20329f2f7908bbf2f93dee8695b00f70c0ad1e27c35dd37cb4a439  plan.json
28885757e09d3528ce240c8972fe01ec614cbb4afa6872346507fd1052337473  sizes.json
```

## Evaluation

The [scorer](score127.py) checks the three pinned inputs, replays all
396 answers and rebuilds the machine packet. It validates positions
and looks for one to five consecutive words within a single displayed
row, using Unicode case folding. An objection that quotes only the
challenged word goes in the uncited group. Within each group, rank
by strength and break ties with the location hash before joining the
reference. An ambiguous alignment can still yield a definite change
in whole-row edit distance. The score therefore reports those two
measures separately.

Run the [scorer tests](test_score127.py) with simulated answers and
then repeat the full evaluation with two hash seeds after replay.

```bash
REVIEW127_HOST="$RUN" python -B -m unittest -q test_reader127 test_score127
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score127.py "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```
