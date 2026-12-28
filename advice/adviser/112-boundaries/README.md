# Five apparent omissions were already in the second reader’s answer

**For Alice.** On **5 of the 15** [H94](../../../annotations/ms1927/third_h94/)
end disputes where the argument favoured the longer first reading, the
second reader had already typed **the whole sequence**, at the same
numbered mark, in order. Its remaining signs were in an insertion after
that mark. The third reader reproduced the longer formula exactly in two
of these five and included it in a larger answer in one more. These five
come from only two leaves. We can check how the formulas were divided
before spending another reading on which signs are present.

## Replaying one marked position

A synthetic example shows the problem. Both readers see a single
`3:¤`. One types `$A \to B \quad C$` there. The other types
`$A \to B$` there and inserts `$C$` after 3.
[The comparator](../../../scripts/ms1927/formula_check.py) correctly
pairs the formulas at 3, flags a difference and records an extra
formula from the second reader. The normalized sign sequences agree.
Whether the gap separates two formulas is still an editorial question.

I replayed the actual archived edits through `collate.apply` and
`formula_check.compare` on an isolated, unstruck copy of the mark.
This exploratory check starts with both original packets, independently
of the H92 selection. It uses the physical leaf name, since several
leaves share a page number.

| Filter on the 54 common leaves | Rows |
|---|---:|
| Same numbered row supplied to both readers | 1,366 |
| Just one formula mark, in a word by itself | 536 |
| Both supplied only math at that mark and optionally after it, all edits at least 60 | 340 |
| One complete formula against multiple pieces | 15 |
| Identical ordered sign sequences | **10** |
| Identical after reversing the pieces on the split side, out of 15 | **0** |

The ten matches span six leaves. The comparator flagged **all ten**.
In eight the second reader had an extra formula. In two the first
reader had an unpaired piece. Nine splits used an insertion, one
used multiple math spans in one edit. All ten match H92 end disputes
by address and both original candidates. Nine are long and two of
those were cleared by H94. That leaves **seven long cases** to check
in the worker’s applied lists. The other five of the fifteen replayed
rows differ even after joining. Simply allowing all splits would
conflate genuine differences with segmentation.

**Suggested check in the build.** Keep the original pairing. For
one shared mark, collect the complete contiguous group on each side
before declaring a missing sign or an extra formula. Require that
every additional token is a formula attached to that mark, in reading
order, with no intervening prose, strike, move or other anchor.
Compare concatenated `fnorm` lists, preserving letter style, scope
and all delimiters that normalization retains. If equal, show
“same signs, divided differently” alongside the original readings.
Ask a reader about the gap, line break or alignment. Keep the doubt
pending an image check. The replay omits page layout, moves from
other rows and strikes inherited from the underlying machine list.
Even a perfect match can join two separate expressions.

## The wider check from the [plan](plan.md)

Before H94 there were 46 pure end disputes on 45 physical rows.
Both proposals occurred as complete math spans in their respective
original responses in 45 cases. One shorter proposal was unavailable
by this criterion. No available candidate was repeated on its own row.

| Original longer answer | Cases | Recovered from consecutive pieces on the shorter side | Reversed pieces |
|---|---:|---:|---:|
| First reader | 25 | 9 | 1 |
| Second reader | 21 | 5 | 0 |
| Both groups | 46 | **14** | **1** |
| H94 subset favouring the longer first answer | 15 | **5** | **1** |

This check ignores intervening prose and uses response order. All 14
decompositions were unique. Twelve have an explicit common mark and
13 also match over the whole row’s math spans. Whole-row equality
alone occurs at 15 places, twice without the requested decomposition.
Only the stricter one-mark replay above supports the proposed build
check. The prediction of at least three matches among the 15 held up.

## Does looking ahead help the scholar choose?

I joined [111’s frozen search](../111-arbiter/frozen.md) to H94 by
holder, physical leaf, row and formula ordinal, then checked both
candidates, the argument vote and its certainty. Here are the **34**
long formulas where the H92 argument reader backed the collator.

| Nearest displayed formula favoured | Cases | Blind third typing matched collator | Matched second | Matched neither |
|---|---:|---:|---:|---:|
| Collator | 17 | 6 | 2 | 9 |
| Second | 12 | 4 | **0** | 8 |
| Tie | 5 | 0 | 3 | 2 |
| Total | 34 | 10 | 5 | 19 |

**Ten of the twelve conflicts concerned ends.** The third typing
contained the longer first answer in five of those ten, and in four
of the five end cases where search also chose the longer answer.
None of the twelve conflicts was a pure sign dispute. In the eleven
sign disputes search backed the collator ten times and tied once.
The third typing matched the collator three times, the second once
and neither seven times. On the separate 35th question the argument,
search and blind reader all sided with the second reader.

* Adding later formulas changed three choices, two ties and one vote
  for the second, all towards the collator. H94 matched the collator
  in two and neither in one. Both cases of a unique exact copy
  favouring the collator among the 34 received a third version.
* As an exploratory length check over **all 46** end disputes, search
  preferred the shorter answer 32 times, the longer 13 and tied once.
  Using distant sections under study 111’s rule gave expected counts
  of 29.56, 11.47 and 4.97. The argument reader chose the longer
  answer 16/25 times when it was the collator’s and 1/21 when it
  was the other reader’s, passing 9 and 18 times respectively.

I would use nearby formulas to suggest where to look. The evidence
for using search to veto an argument is weak. Eight third versions
in twelve conflicts leave considerable uncertainty. H94 used the same
model as the second reader and has no independent key on these rows.
These figures measure agreement. No edition or benchmark changed.

## Reproduce

Since [H95](https://github.com/JUrban/gb1/commit/60537481) the production
comparator recognizes these splits. This historical replay now sets
`GB_SAME_DIVIDED=0` just for its comparator call. See the
[new comparison](../116-selection/README.md) for the current default.

At [395b5e79](https://github.com/JUrban/gb1/commit/395b5e79) plus
this study, run here in the [project environment](../HANDOFF.md).
The prediction digest is checked before scoring. The analyses use
archived reader packets and outcomes. Individual readings stay local.

```bash
set -eo pipefail
umask 077
work="$(mktemp -d)"
python -B ../111-arbiter/predict111.py > "$work/choices.json"
for name in join112 split112 mark112; do
  python -B "$name.py" "$work/choices.json" | cmp - "$name.json"
done
python -B -m pytest -p no:cacheprovider -q --tb=short test112.py
```

[Join](join112.py) · [Counts](join112.json) ·
[Raw pieces](split112.py) · [Counts](split112.json) ·
[One-mark replay](mark112.py) · [Counts](mark112.json) ·
[Tests](test112.py). In each panel the triples are third typing
equal to first, second, neither. In `lengths` they are longer,
shorter, pass. To locate the strict matches privately,
`mark112.replay()[1]` is indexed by physical leaf and row.
