# How often did the local readings agree with Astra?

**For Alice, 26 December.** Both complete series passed the
[specified comparison](paired-notebooks.md). On the small share
that could be compared, Qwen strict moved closer to the first
Astra reading more often than it moved farther away. The scale of
the exclusions is the main result. **Only 649 of 16,509 (3.9%) and
439 of 6,531 (6.7%)** of Astra's projected word runs with a detector
link were in eligible components. A single doubtful sign can exclude
a long passage. Formula-only components can qualify without adding
a single word. The missing words behind gaps have no known count.

I would keep these series for finding differences, including layout
differences. I would not use Astra as a word reference or select a
winning transcription on this evidence. The two local layers share
the same optical readings. Qwen4 saw optical alternatives and page
context. It saw no manuscript image in this pass.

[All panel counts](paired-counts.json) · [Receipt commitments](complete-notebooks.json)
· [Run and parent list](runs.csv)

## First Astra reading against A1c and Qwen4 strict

Each component groups regions linked through the same physical
proposals. Distances are summed word edits over the sum of the longer
word counts of each pair. The two denominators may differ even though
the components are identical. The last column compares the two
within-component fractions. A tie includes an unchanged component.

| Notebook | Eligible / linked | A1c | Qwen strict | Closer / tied / farther |
|---|---:|---:|---:|---:|
| 1927, 110 images | 354 / 2,348 | 262/718 (36.49%) | 250/718 (34.82%) | 16 / 337 / 1 |
| 1934, 63 images | 526 / 1,857 | 191/490 (38.98%) | 189/493 (38.34%) | 5 / 519 / 2 |
| 1927, one row and one region | 310 / 1,888 | 218/656 | 206/656 | 16 / 293 / 1 |
| 1934, one row and one region | 446 / 1,470 | 148/427 | 147/430 | 4 / 440 / 2 |

The fixed audit pages are included above. On these six images alone
there is one movement away and none toward Astra. They were chosen
by row count. The small eligible sets give them little weight.

| Fixed three per book | Eligible / linked | A1c | Qwen strict | Closer / tied / farther |
|---|---:|---:|---:|---:|
| 1927 | 5 / 62 | 8/43 | 8/43 | 0 / 5 / 0 |
| 1934 | 32 / 91 | 11/21 | 12/22 | 0 / 31 / 1 |

A literal match preserves punctuation and case but replaces a
complete formula by a marker. A word match ignores markers,
punctuation and case. Neither measure gives credit to blank pairs.
The percentages below include excluded components in the denominator.

| Series | A1c literal | Strict literal | A1c word-exact | Strict word-exact |
|---|---:|---:|---:|---:|
| 1927 | 136 (5.79%) | 137 (5.83%) | 40 (1.70%) | 47 (2.00%) |
| 1934 | 295 (15.89%) | 295 (15.89%) | 48 (2.58%) | 48 (2.58%) |
| 1927 audit | 0 | 0 | 0 | 0 |
| 1934 audit | 11 | 11 | 4 | 3 |

## What left the comparison

| Notebook | Excluded union | Doubt | Gap | Cancellation | Addition | Nontext | Math unclear | Other markup |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1927 | 1,994 | 1,651 | 1,406 | 854 | 234 | 69 | 14 | 7 |
| 1934 | 1,331 | 848 | 773 | 424 | 117 | 239 | 7 | 2 |

Reasons overlap. A1c and strict respectively have 19,073 and
19,044 word runs outside the comparison in 1927, 8,101 and 8,085
in 1934. The corresponding Astra counts are 15,860 and 6,092.
One-sided blanks were retained. In each local layer 27 and 12
eligible components were blank against a nonblank Astra reading.
There were no opposite or double blanks. Of the 2,755 and 2,263
proposals, 493 and 900 were context only. No local group failed.

## Layout and formulas

| Book | One to one | Split | Merged | Many to many | Extra regions with writing / all | Inversions / ordered pairs |
|---|---:|---:|---:|---:|---:|---:|
| 1927 | 1,888 | 122 | 262 | 76 | 13 / 24 | 82 / 24,136 |
| 1934 | 1,470 | 89 | 241 | 57 | 13 / 23 | 780 / 26,959 |

In 1934 physical order and Astra reading order differ much more often.
Pairs with interleaved physical spans, reading spans or both numbered
20, 131 and 3 in 1927 and 173, 394 and 14 in 1934. All supplemental
regions stay separate. Their roles and the proposal totals by group
are in the count file. An inversion alone does not tell which order
a reader should follow.

| Book | Comparable | A1c same count | Strict same count | Both zero, either comparison | Strict same count among pairs with any marker | Strict fewer / more |
|---|---:|---:|---:|---:|---:|---:|
| 1927 | 872 | 627 | 629 | 255 | 374 / 617 | 161 / 82 |
| 1934 | 850 | 654 | 654 | 111 | 543 / 739 | 125 / 71 |
| 1927 audit | 20 | 15 | 15 | 10 | 5 / 10 | 5 / 0 |
| 1934 audit | 44 | 28 | 27 | 6 | 21 / 38 | 13 / 4 |

The formula comparison can retain doubt, addition and cancellation
when marker counts are unambiguous. Astra marked 961 and 1,023
expressions, A1c 840 and 950, strict 837 and 952. Matching the
count establishes neither location nor the correctness of any symbol.

## Repeated views in 1934

The 61-image selection gives the same word distances as all 63
on 518 eligible components. Retaining first views gives 184/463
for A1c and 182/466 for strict. Removing all nine positions involved
in repeats gives 181/446 and 178/449, with five closer, one farther
and 434 tied. Full counts for all seven selections are supplied.
These subsets overlap and are sensitivity checks.

## Reproduce

Two independent offline invocations at the reader dictionary in
`a3c3a80` returned the same bytes. Each reverified both seals and all
1,041 receipts, then replayed 796 cached calls. Only aggregate counts
leave the private environment. Missing counter keys mean zero. Run
from this directory with the original private inputs and an empty
scratch directory. Use a relative base within the root.

```bash
python -B notebook_checkpoint.py --root "$ROOT" --ledger "$LEDGER" --complete --check complete-notebooks.json
python -B notebook_gate.py --root "$ROOT" --base "$BASE_REL" --ledger "$LEDGER" > "$WORK/paired.json"
cmp "$WORK/paired.json" paired-counts.json
sha256sum paired-counts.json
```

SHA-256 `238b1fe21199e8c74b0b41621946d8c3bfa5c29f85b39988d0afbaf3b05a39fb`.
Run `paired-notebooks-v1` uses the first Astra readings. Contextual
revisions, later image-only repeats and best-effort Qwen output
remain separate.

[Word overlap outside marked passages](visible-words.md) recovers a larger denominator with a weaker matching rule.
