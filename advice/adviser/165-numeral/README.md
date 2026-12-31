# Study 165 · What if both proposed numerals are wrong?

**Let a reader say “neither” and keep that separate from “unsure”.**
In six of eight false alarms on intact controls, the two best proof
readings offered **5 and 9** where the handwriting says **4**. A
reader who rules out both can restore the correct list without
having to name the 4. An unsure reader should be able to pass.

These are **perfect answers supplied by the simulation**. The experiment
measures how useful the question could be. A reader still has to answer
it reliably on new ink.

## Where to ask

Use the original subscripts on [35.19–22](../../../edition/pages/p035.md#L166).
Score the 101 possible readings as in [164](../164-stability/README.md).
Find the first place in manuscript order where the top two readings
differ. Only then look up the answer. Discard incompatible readings
and take the highest scoring one left. A tie for first gets no credit.

The table gives exact readings of all 14 references per 100 simulated
one-premise changes. It averages over 25 crop placements, giving each
change equal weight after averaging over the available examples of
each inserted numeral. Each row starts fresh from the same ink scores.

| One question per simulation | Square crops | Aspect preserved |
|---|---:|---:|
| No question | 95.44 | 96.56 |
| How many digits at the disagreement? | 95.72 | 96.56 |
| Is the leading numeral right? | 97.88 | 99.20 |
| Which proposed numeral, or neither? | **99.60** | **99.92** |
| What numeral is written there? | 99.72 | 99.92 |
| Name the numeral at a random position | 95.81 | 96.84 |
| Name it at the best position chosen with the key | 99.96 | 100.00 |

The random row averages all 14 possible positions. The last row
credits a page if any single position could settle it. The count
question here uses the same position as the other questions at the
disagreement. Study 164 chose its position by comparing lengths
against the valid proof.

A correct yes/no reply can recover only the first two ranks.
Rejecting the leading numeral admits the runner-up by construction.
A correct full answer also fixed 1.84 and 0.72 cases per 100 from
further down. After seeing the intact errors I added the **neither**
option. It rules out *both* proposed numerals at this position.
On square crops, “neither” applied 2.04 times per 100 and restored
1.72 readings. With aspect preserved the corresponding figures were
0.80 and 0.72. Passing would recover none of those cases.

## One handwritten 4 explains the control result

The two [intact controls](../159-slip/README.md#how-often-would-we-invent-a-slip)
put a 6 from either line 19 or 21 into line 20 and remove its 9.
Each row below occurs twice, once for each 6. All eight failures
concern the **same** 4 at the start of line 22. The other 92 settings
read every reference correctly.

| Box shift in pixels | Resizing | First | Second | Rank of correct page | Score gap |
|---|---|---:|---:|---:|---:|
| −2, −2 | Square | 5 | 9 | 3 | 0.02899 |
| −1, −2 | Square | 5 | 9 | 3 | 0.02948 |
| −2, −2 | Keep aspect | 9 | 5 | 3 | 0.04307 |
| −1, −2 | Keep aspect | 9 | 4 | 2 | 0.02004 |

A correct yes/no reply brings 92/100 to 94/100. Allowing neither
or asking for the full numeral gives 100/100. The actual manuscript
exception on 35.20 stays correct in all 50 settings with every
perfect answer. It still reads **2, 7, 8, 9**, although the proof
needs 2, 6, 7, 8. No real reader was scored on the simulated changes.

## How easily can an answer do harm?

For yes/no, let `g` be the gain from perfect replies and `c` the
number of queried cases correct after those replies. A wrong reply
always excludes the key. If each reply is flipped with probability
`e`, expected net gain is `g − e × c`. The last column instead flips
every reply on one physical source mark and takes the worst score.
These calculations concern the 100 changes.

| Ask when | Resizing | Questions /100 | Perfect yes/no | Perfect numeral | Break-even error for yes/no | Worst yes/no score with one mark flipped |
|---|---|---:|---:|---:|---:|---:|
| Always | Square | 100 | 97.88 | 99.72 | 2.49% | 85.04 |
| Always | Keep aspect | 100 | 99.20 | 99.92 | 2.66% | 83.80 |
| Gap ≤ 0.01 | Square | 2.56 | 96.16 | 96.92 | 40.91% | 95.80 |
| Gap ≤ 0.01 | Keep aspect | 4.08 | 97.28 | 97.44 | 18.37% | 94.44 |

The gap is the difference in summed similarity of the two leading
pages. The fixed 0.01 cutoff **misses all eight intact errors**.
Asking every time, eight different source crops account for the
yes/no gains with square crops and five with aspect preserved. In
both settings the most costly mark to misjudge consistently is the
3 of 35.21. The same arithmetic for the three possible replies gives
break-even error rates of 4.18% and 3.36% when always asking. These
are sensitivity calculations on repeated uses of a few marks.

**For Alice.** The first-disagreement question merits a small blind
test. Show the ink before the proof, randomize the order of the two
proposals and distinguish “neither” from a pass. Include the 4 and
3, other single digits, and cases where the leading reading is right.
Count newly spoiled correct pages as well as repairs. Keep the doubt
marks as in [H113](../../../notes/NOTEBOOK.md#L22601).

## Reproduce

Based on `7dc8fa00`, worker through `f99f1a49`. [Plan](plan.md) at
`43c2b477`, [primary analysis](numeral165.py) at `f9c05be5`.
[Neither](neither165.py) is a follow-up. Use the development
photograph and [164's environment](../164-stability/README.md#reproduce).
From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B numeral165.py
python -B neither165.py
python -B test165.py -v
```

No ties occurred for first or second place. Tests check the key against the
source of each crop, weighting, artificial ties, the unaided scores,
answer flips and direct reranking with 159's independent row search
at three placements under both normalizations. The source numbers
printed by the scripts are zero-based positions in the original
14 references. No change to the edition or benchmarks.
