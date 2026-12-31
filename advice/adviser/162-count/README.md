# Study 162 · Is it one digit or two?

**Keep the digit count as a question for a reader.** I trained a
classifier on nine single digits and artificial pairs made from
them. It counted all 48 two-digit examples correctly but also called
**43 of 87 single digits** pairs. In the proof experiment one
handwritten 9 accounted for six lost readings.

## How much did asking help?

Use [161's simulation](../161-folios/README.md) with the new handwriting
of 10 and 11, original scale and rectangular boxes. Rank 101 possible
pages by the same ink scores, allowing one premise to differ from
the valid proof. Where the winning page and proof differ in **number
of digits**, take the first such position. Get one answer from the
isolated image, keep only compatible candidates and rank again. Keep
the original winner on a pass. Never show the counter the argument.

When 10 replaces 11 on line 22, the unaided search
gets **12/100** pages right. Both trained counters bring this to **98/100**.
Tesseract passes on the new 10 in all 25 shifts, leaving 12/100.
The real exception on 35.20 (50/50), intact controls (92/100) and
opposite exchange (96/100) never trigger the question.
The 100 settings vary crop placement, normalization and which 6
repairs the list on 35.20. The hard exchange uses **the same
handwritten 10** every time.

Now test all 100 **different** one-premise changes at the original
boxes. Give each equal weight after averaging over the two controls
and all occurrences of each inserted number. This explains the half
points. Columns report exact pages out of 100. A correct answer comes
from the simulation key and measures the potential of the question.

| Count source | Square crops | Aspect preserved |
|---|---:|---:|
| No question | 81 | 90 |
| Width as in 161 | 77.5 | 82 |
| Nine handwritten examples | 79.5 | 83.5 |
| Modern examples | 79 | 83 |
| Tesseract | 81 | 90 |
| Correct answer supplied | 87 | 91 |

The search asked in 29 and 28 cases respectively. The nine-example
counter gained 6 and lost 7.5 on square crops. With aspect preserved
it gained 1 and lost 7.5. The modern counter lost 8 in each setting.
Both recovered the full possible gain on the 68 cases where the
number of digits stayed the same at every position. They lost ground
on the 32 where it changed. Tesseract tied the unaided scores. No automatic
counter met the planned requirement to improve both totals.

**Why the 9 matters.** The controls remove the 9 of 35.20, leaving
the one on 35.19 as the sole example of 9 in the lists. Both learned
counters call it two digits. In five simulations replacing the final
10 of `1,5,6,9,10` with 2, 3, 4, 7 or 8 moves the 9 to the end.
The sixth case puts that 9 in `4,9` on 35.22. In all six the unaided
answer was correct. The count then rules it out.

## What the counters could see

One tight binary crop at a time. The nine examples are the definition
indices 1–9 from [35.11–15](../../../edition/pages/p035.md). The
comparison bank contains scikit-learn's 1,797 digit images. Each
Extra Trees model trains on 2,500 stretched singletons and 2,500
synthetic pairs from its own bank. The pairs vary in spacing and
vertical offset. The features include a 16×16 image, width/height,
row and column ink totals and counts of separate runs of ink.
Tesseract receives a single word resized to 96 pixels high, with
only digits enabled. Anything outside one or two digits is a pass.

| Correct counts at center | Width | Nine | Modern | Tesseract |
|---|---:|---:|---:|---:|
| One digit, all 87 | 75 | 44 | 58 | 24 |
| Two digits, all 48 | 35 | 48 | 48 | 10 |
| Matrix singles /16 | 15 | 6 | 11 | 7 |
| Matrix pairs /28 | 26 | 28 | 28 | 9 |

Tesseract passed on 91/135. Of 44 definite responses, 34 were right.
The [matrix crops](marks.md) come from 83, 86 and 93. The rest
are 35's lists and two further 11s, 37 subscripts and 22 fraction
denominators on 38–40, and 16 page numbers. Five matrix boxes reuse
160. All are development material with hand localization. The reader
gets credit for the count even if it misidentifies the digits.

**For Alice.** Give a fresh reader the two 9s from 35 mixed with
single 6, 7 and 8 controls and several 10s and 11s. Ask only for
the digit count, including an option to pass. Freeze the answers before
showing the proof. Check the cost on cases where the count really
changes. As with [H113](../../../notes/NOTEBOOK.md#L22601), keep
uncertainty visible.

## Reproduce

Based on `ce1f39aa`, worker through `f99f1a49`. [Plan](plan.md)
at `7175ee58`, [boxes](matrix.tsv) at `3261ace3`, counters and search
at `8b181f94`. Use [132's environment](../132-proof-bars/README.md#reproduce)
with scikit-learn 1.8.0 and Tesseract 5.5.0. English trained data SHA-256
`7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`.
After a timeout I limited the OCR process to one OpenMP thread and
increased its timeout. The initial isolated counts reproduced exactly.
The additional loss breakdown was added after inspecting failures.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1
python -B trial162.py
python -B test162.py -v
```

The tests cross-check the formula inventory, disjointness of rendered
training sources and queries, shuffled prediction order and the
first-question policy against independent row-based rankings.
Images and OCR inputs stay local.
