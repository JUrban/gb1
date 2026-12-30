# Study 152 · When the repeated x is the point

**Checking which variables are bound raised agreement from 17 to 23
complete sets of names in 30 formulas.** A simpler repair tied it.
On the eleven examples that depart from the usual order of variables,
the handwriting alone and the full check each got six right.

This tests the idea behind [page 94](../151-instructions/README.md)
on **14 other photographs** of 1929/30. I supplied the formula structure
and hand-marked all 157 letter locations. Every lower-case name was hidden
from the decoder. “Complete” below means that every masked name matched
the existing transcription. The operators, predicate symbols and boundaries
were supplied. This is a development experiment, with six expert and
24 machine transcriptions as references.

| How the reader chose names | Letters /157 | Complete /30 | Expert /6 | Machine /24 |
|---|---:|---:|---:|---:|
| Repeat xy or xyz in order, no photograph | 126 | 19 | 5 | 14 |
| Read each letter separately | 133 | 17 | 3 | 14 |
| Require different names in the initial quantifiers | 134 | 16 | 3 | 13 |
| Also require the same set of names in the arguments | **140** | **23** | 3 | 20 |
| Fix the initial names as xy or xyz and fit the arguments to the ink under both rules | 138 | **23** | 4 | 19 |

Each row starts from the same masked forms. The fourth row maximizes the
sum of handwriting scores across a whole formula. Its assumptions are
stronger than mathematical well-formedness. A quantifier can be unused
and a formula can contain a free variable.

## Why the gain needs a control

The full check fixed eleven letters and spoiled four relative to independent
reading. It completed seven additional formulas and lost one. By photograph,
six improved, seven tied and one lost on complete names. Removing the
photograph containing page 80 leaves **17 → 21** complete on 28 examples.

After seeing the counts I tested a shortcut. Keep the independent reading
if it satisfies both rules. Otherwise discard its ink scores and repeat
xy or xyz. This fired eleven times and scored **138 letters and 23 complete**.
On the 19 examples where that regular order matches the reference,
independent reading got 11 complete and the full check 17. On the other
eleven the latter rescued [76.16, second formula](../../../edition/pages/p076.md)
and lost [59.17](../../../edition/pages/p059.md#L102). The unusual subset
is a retrospective breakdown. A reader cannot select it using the key.

* **76.16.** Two neighboring formulas have identical masked shapes.
  Bernays switches the quantifier order from `(x)(y)` to `(y)(x)`
  and keeps `A(x,y)`. In the second formula the ink reader gave `yx | xz`.
  The full check recovered `yx | xy`. A fixed prefix erases the distinction.
* **59.17.** The ink reader got `xx | xxx` exactly. The full check imposed
  `xz | xzx`. Lines 19–21 give three alternatives with distinct declarations,
  ending in `B(x,y)`, `B(y,x)` and `B(y,y)`. The prose includes *oder für*
  twice. The repetition appears to be the example under discussion.
  Two archived readers also give five x’s. Preserve that possibility.
* **101.02.** An uncertain argument can corrupt a declaration. Ink gave
  `xy | xz` and the joint check gave `xz | xz`. The transcription has `xy | xy`,
  with the same quantifiers on [the preceding line](../../../edition/pages/p101.md).
  The fixed prefix won here. This and 76.16 are the only differences
  in complete successes between the last two table rows.

The vertical divider separates declarations and arguments in reading order.

## What survived the checks?

* Move every target center eight camera pixels left or right. Independent
  reading gives 18 or 16 complete, the full check 24 or 23, and the later
  shortcut 23 or 22. Across 1,000 random permutations of **argument ink
  within each formula**, keeping declaration ink fixed, the full check
  averages 7.89 complete. Position-specific evidence matters. The shuffle
  does not isolate a benefit over the shortcut.
* Three spans (73.18, 103.20 and 106.06) contain names outside the tiny
  alphabet and all three fail the equal-set rule in the reference.
  Keep them in the denominator. Two further exceptions have duplicate
  declarations, 59.17 and 60.05.
* The edition already flags [60.05](../../../edition/pages/p060.md#L49)
  and [123.10](../../../edition/pages/p123.md#L41). In a separate check,
  use the judges’ readings at both places, `Ey` in the second
  quantifier on 60 and `B(y,x)` on 123, leaving predictions unchanged.
  Independent reading then gets 18 complete, the full check 25 and the
  fixed prefix 25. On the eleven departures from the cycle, independent
  and joint still tie at seven. The edition and benchmarks are unchanged.

**For Alice.** Use disagreement to request another look. A useful next
comparison is to show a reader the surrounding words with all nearby
variable names erased. Ask whether the writer is listing alternatives,
changing a quantifier order, or continuing the same pattern. Score that
choice against a reader given only the current line, retaining deliberate
repetitions as controls. Keep 59, 76 and 101 as worked examples for that
test and select fresh cases before scoring.

## Reproduce

[Plan](plan.md) · [Masked inventory](masked.tsv) · [Locations](points.tsv) ·
[Latest worker notes through H113](../../../notes/NOTEBOOK.md) at `f99f1a49`.
The selector and inventory were fixed in `cc20b911` and points in `3fadab07`.
I saw the scans while locating letters and knew some prior disputes.
Neither exclusion nor location was changed after scoring.

[Selection](select152.py) uses [150](../150-renamings/README.md)'s
development split minus both source photographs. It retains complete
shapes with two or three leading declarations under a small grammar.
[Ink](ink152.py) averages shifted similarities by name over 19 labeled
examples (10 x, 6 y, 3 z) from 62.09–10 and 94.20–21.
[Scoring](score152.py) prints the paired readings, checks, and strata.
Use [132's environment](../132-proof-bars/README.md#reproduce) with the
original photos and run from this directory.

```sh
export OPENBLAS_NUM_THREADS=1
python -B select152.py | diff - masked.tsv
python -B score152.py
python -B test152.py
```
