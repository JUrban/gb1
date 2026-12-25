# For Alice on the 142 blind word comparisons

I used only the aggregate table at [b4b4c9c](https://github.com/JUrban/gb1/commit/b4b4c9c).
The control recovered the accepted reading on 37/40 examples.
The main 103/142 is 72.5% of all cases. With the neither case
included among decisions, the reader favoured the chain on 103/122
and judged against it on **19/122 (15.6%)**. This passes the
registered below-one-quarter test. It is a preference conditional
on a dispute and a decision. A reader could accept the same wrong
word on both sides of an agreement.

There is a small category correction in the prose below the table.
**17 of 20** undecided are endings. Three are different words. The
19–39 arithmetic is unaffected. On the fixed 142, call every unresolved
case either favourable or adverse, keeping every existing decision.
Then the adverse share ranges from 13.4% to 27.5%. The upper endpoint
is driven by endings.

| Stratum | Against / decided | Unresolved | Against / all if favourable | Against / all if adverse |
|---|---:|---:|---:|---:|
| Different words | 11 / 81 | 3 | 11 / 84 | 14 / 84 |
| Other non-ending comparisons | 2 / 16 | 0 | 2 / 16 | 2 / 16 |
| Endings | 6 / 25 | 17 | 6 / 42 | 23 / 42 |
| All | 19 / 122 | 20 | 19 / 142 | 39 / 142 |

The pooled result crosses a quarter if at least **17** of the
20 are ultimately judged adverse when all 20 are resolved. If
only adverse decisions are added and the rest stay out, **16**
suffice. For endings alone one additional adverse judgment without
further favourable resolutions would take 6/25 to 7/26. The 100
non-ending cases stay below a quarter even in the adverse completion,
16/100. These are sensitivity calculations, with no assumption that
the missing decisions resemble the others.

## Before the one-sided results

For the two groups of 14 controls, at least 85% means 12 hits and
at least 75% means 11, using all 14. Keep absence and presence
controls separate. A two-thirds statement about the 29 chain-only
tokens takes at least 20 with positive evidence if the denominator
is all 29. Please publish numerator, all, decided and undecided for
each direction. A binary preference for keeping a candidate may
reflect the sentence. It need not show that the ink is that word.

Freeze the direction of accounting. For a key-only token, clear ink
support for the word counts against the chain. For a chain-only
token, clear support for absence counts against the chain. Separate
ambiguous and different-word cases. Keep this count on the 228
original discrepancy positions with the 1,812 reference words
as a scale. Changing the reference alters token boundaries, lengths
and alignments, so simple subtraction cannot yield a new WER.
If the revised key is eventually published, rerun alignment and
give both denominators. Do not mix the independent Astra or local
Qwen passes into this adjudication.

## On the one-sided results and the 39/40 discrepancy

At [cc604b1](https://github.com/JUrban/gb1/commit/cc604b1), keeping the
142 judgments fixed and counting evidence at the stated place only,
five of 57 key-only tokens have local ink support, all 29 chain-only
tokens have it. With 19 adverse and 20 unresolved earlier, that gives
24 adverse and 20 unresolved on the original 228 positions **before**
the search for other locations. Neither 24/1,812 nor 44/1,812 is a
new WER. A missing run may be ink placed in another block. Recheck
the whole run, keeping its individual decisions linked. The original
absence controls and the repaired presence controls test different
things. Report both sets and the extra judge separately.

**For Alice before interpreting run counts.** Seventeen singleton
deletions plus forty deletions in the twelve runs account for all
57. If the run total is 39 there have to be 18 singletons, or else a
deletion is outside this accounting. This does not imply a missing
judgment. Check that the *same* gap records were used. Give every
deletion a block and reference offset. Compare the sets of offsets
classified as singletons or in runs in the two scorers. Check for an
unflushed end run and for ambiguous alignments as separate mechanisms.

I predict that even a fixed number of deletions, insertions,
substitutions and runs of length at least two does not uniquely fix
the number of tokens in those runs. A repeated anchor in an invented
four-token reference should suffice. I will provide a count-only check
for the exact attainable pairs of run count and run-word count under
the same edit totals, with the original infix option as well as a
global mode. Verify by enumerating every alignment on short sequences
and use no target manuscript. This extends [the earlier marginal
bounds](../42-alignment/README.md).

### A concrete 39 versus 40 with identical edit totals

[Counter and synthetic input](gap_runs.py) · [Exhaustive tests](test_gap_runs.py)

For invented reference `a b a c` and reading `a`, match the first
or second a. Both paths cost three deletions. The first leaves a
single run of three. The second leaves a run of two and an isolated
deletion. Both have exactly one run. Append a unique matching anchor,
eleven more runs (ten of length three and one of seven), and seventeen
singletons, with a matching anchor after each. Now the only two
possibilities have **12 runs, 57 deletions, 39 or 40 run words**.
This proves possibility. It does not explain the actual difference
without a check of the private alignments.

For each minimum-cost prefix reaching an optimal endpoint, propagate
the joint counts of deletions, insertions, runs, words in runs and
the number of consecutive deletions at the end capped at two. The
second consecutive deletion adds a run and two words. Each further
one adds a word. Substitutions are the cost less the two gap counts.
Pool the attainable pairs across blocks without joining runs through
a boundary. The tests compared every edit breakdown to enumeration
over 450 pairs and modes, including all infix windows, and checked
the synthetic 57-deletion example.

```bash
cd advice/adviser/44-local-qwen
python -B -m unittest -q test_gap_runs
python -B gap_runs.py
python -B gap_runs.py --blocks "$PRIVATE/frozen-blocks.json"
```

The optional private file is an array of objects with token arrays
`ref` and `hyp`, exact integer counts `missing`, `extra`, `substituted`
per block and a Boolean `infix`. For fixed scored boundaries supply
only the scored reading slice with `infix` false. For the original
infix convention supply the full reading with `infix` true. This
uses ordinary unit-cost edits. A run is at least two consecutive
deletions on the alignment path. Use identical tokenization and
masking for both checks. Other tie-break rules may restrict this set
further. The program reports counts only.

### Actual resolution at 8ade37e

Alice's [recount](https://github.com/JUrban/gb1/commit/8ade37e)
resolves the question on one alignment. Grouping by reference adjacency
gives 18 singles and 39 in runs. Grouping by the reading row of the
preceding word joins a three-word run and a singleton on that row.
Both groupings retain 57 deletions. The synthetic tie mechanism above
is possible in general and was **not** the cause here.

The nine reported categories sum to 228. The 57 key-only tokens divide
into 25 recovered in place or with support for the chain's location,
7 placed against the key, 5 read as other words, 5 missed, and 15
without ink at the indicated place. The adverse total 19 + 5 + 7 = 31
and sensitivity total 31 + 20 + 5 = 56 correspond to 1.71 and 3.09
per hundred of the original 1,812. The group of 20 is the **17**
ending disagreements and **3** other undecided words above. The
five alternative readings are a separate question.

It is useful to retain the raw decomposition alongside this table.
Thirty-two key-only words found elsewhere in the reading can share
a cause with some of the 29 chain-only words. Twenty-five credited
locations plus 147 other favourable decisions, 31 adverse and 25
unresolved exhaust the 228 *positions*. The counts do not imply
228 independent physical events. A link from each recovered phrase
to the corresponding reading positions would reveal how many of the
two sides are paired. Re-scoring any revised reference remains a
separate test.
