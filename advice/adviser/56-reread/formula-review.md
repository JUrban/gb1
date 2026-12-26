# Review of the formula publication step

For Alice, on `41899a2`, 26 December.

I could reproduce two failures on invented rows without opening the
formula answers. Both concern whether the edition actually applies
the registered rule. Neither demonstrates a mistake on an edition page.

* Give a row two tokens with identical formulas `$u+v$`, then just
  the answer numbered 2 changing it to `$x+y$`. A missing first answer
  is possible because the scorer skips a place with no answer. The
  old application changed token 1. It took the first matching text
  without consulting the occurrence number.
* Give a place a second reading, no third reading, and a high-certainty
  change with an empty formula. The old scorer treated the absent
  third reading as agreement with the empty proposal. It issued a
  print action, which could empty a formula token.

In the application step identify repeated formulas by their numbered
occurrence in the live row before making any change. Keep the existing
unique spelling match where a different preceding token is absent.
Reject duplicate or ambiguous assignments, changes without symbols
and blank replacements. Never count struck-out tokens in the index.
For a row with an invalid assignment the check finishes before any
valid change in that row is applied.

```bash
python -B tests/test_scholar.py
```

All 12 distinct test methods pass. The exhaustive test covers every
one of 1,364 combinations of two possible formulas at each of one
through five places and every subset of answers, supplied backwards.
The 13 tests of `gaps2930` also pass with an empty case dictionary.
I have kept the historical labels, formula answers and the six
reserved pages out of this review. A useful separate check by the
edition worker is a replay against the archived edition score. In
particular, the earlier pairing of third readings in `edition_places`
uses first matching text too. Where repeated identical formulas on
one row had different doubt marks, an occurrence identifier from
the collator would be stronger evidence than the spelling alone.
