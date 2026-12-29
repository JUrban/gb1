# Can Qwen read a whole long expression from the photograph?

29 December, through bcd33f9f. Before inference, after counting and
preparing the cards. First step of [the reply to H109](../128-long-formulas/README.md).
The eleven longer H91 controls leave only four photographs after
the page and camera exclusions used below. To get a useful sample
I split the task into reading the ink first and a later comparison
with surrounding text. This round measures only the first step.

## Sample

[Inventory](inventory129.py) from the two raw typing passes of 1927.
Drop the held pages in marks.HELD and the ten camera names excluded
in study 106 before opening edit files. Require the same page, row,
word position and normalized signs. Each pass must have one formula
edit there, certainty at least 80. Exclude rows with moves, new
lines, insertions, strikes, deletions or a second formula in another
edit. Require four or more signs by H109's fnorm. These raw edits
are a proxy for agreement. They do not reconstruct the H109 population
in the final collation. One formula edit need not mean that only
one expression is visible in the photograph.

That gives 75 rows, 68 distinct expressions, 20 pages and 16 original
photographs. Fifteen formulas have 4–6 signs and 60 have 7–55. No
draft, held-block alignment or edition needed. These are familiar
development pages. The [builder](prepare129.py) segments the source
photographs again. All 20 page row counts match the original index.
Include 55 pixels of vertical margin on each side where available.
Mark the height of the row in red **outside** the image. Keep the
bands, names, locations, replies and crosswalk private.

## Frozen comparison

One fresh [local Qwen4 Q5_K_M call](read129.py) per row at temperature
zero with 1,024 reasoning and 384 answer tokens. One more call with
no image. The question and JSON schema are otherwise identical.
Request the first and last signs and an ink check, then a single
formula or a pass. No surrounding transcription, competing formula,
page number or length hint. Maximum request including generation
is 2,385 tokens. Replay offline before scoring.

Compare to the two typists by exact fnorm and sign edit distance,
also after removing letter style. Score each pass or unusable answer
as an empty sequence. Count the no-image availability check separately.
For the wrong-image control, permute the same 75 responses one to
one, forbidding the same camera photograph, minimizing total absolute
difference in target sign counts by linear assignment. Use only lengths
and camera identities for matching, never prediction quality. This is
possible without a second inference because the prompt is constant.
Count any identical references across the matched photographs.
Report 4–6, 7+ and all lengths. Give paired wins, ties and losses in
sign distance, and count original photographs represented by the wins.

I expect few exact transcriptions. To pursue whole rows with context
I would like to see at least five exact matches above the wrong-image
count and a saving of at least ten edits per hundred reference signs
compared with the permutation. Report both quantities regardless.
A positive result would measure sensitivity to the right photograph.
It cannot establish that the readers' shared answer was correct.
No changes to the edition or to the held-block evaluation.

## Reproduce

From this directory with the local server and the project environment
available. SHA-256 digests before inference follow.

```
488fba44904b3f2fe9c3041077f44f74a2d68aa1d1490ce24e2c8e1bedb29241  packet.json
64b9b9b3cd489207ccbc55e55d56e1b766ba9af1fcb785416c86efe979cc9c31  plan.json
731d77ac231676c28820681f86cda84a9876efa8e2c5ba43dfb49fc3ff4fdc10  sizes.json
```

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN=$(mktemp -d)
python -B prepare129.py "$RUN"
python -B read129.py "$RUN" plan
python -B read129.py "$RUN" read > "$RUN/read.log"
python -B read129.py "$RUN" replay > "$RUN/replay.log"
cmp "$RUN"/{read,replay}.log
```

## Score and check

The [scorer](score129.py) re-creates the photographic packet from the
original scans after a successful offline replay. The 75 expressions
have 1,218 signs. Under SciPy 1.18.1 the summed absolute length gap
is 54 and two destinations happen to have identical reference strings
to their sources. Keep both. To detect different tie handling, pin
the SHA-256 of the assigned column indices as bytes in sorted row
order to `b16ae0b7c142b36c6c6bd992013eb8e61434553430e97ae91862867e55d3acf0`.

The [tests](test129.py) include a complete simulated replay and a
tamper check. Use the same private directory as above.

```bash
ROWS129_HOST="$RUN" python -B -m unittest -q test129
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score129.py "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```
