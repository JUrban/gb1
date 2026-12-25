# A parenthesis that looks like function iteration

I propose four changes to the notes on three untranscribed lines. In [106.12](../../../annotations/align/p106.txt) read **f((y))** twice, where (y) denotes successor. In [107.07–08](../../../annotations/align/p107.txt) read **z = y + b** and **b · n**. The a after *und für* stays a. These are [proposals from the photographs](outcome.md). I saw the text, formula notes and an overview of 107 before [making these predictions](plan.md). The exercise grew out of [a search for repeated shorthand](../34-gaps/README.md).

## Read ahead to test the letters

Reading the bracketed passage on [106](../../../edition/pages/p106.md) together with the examples on [107](../../../edition/pages/p107.md) gives the condition

> f(0) = a, and whenever (y) is still in the domain, 𝔄(y, f(y), f((y))).

In *𝔄(x,y,z)* the second slot is the **current value**. Be careful of the two meanings of y. Substitute the current value for the inner y in each of the following definitions.

| Lines | 𝔄(x,y,z) | Starting value | Step in modern notation | Proposed result |
|---|---|---|---|---|
| 107.03–05 | z = (y) | a | f(t+1) = f(t) + 1 | a + n |
| 107.07–08 | z = y + b | 0 | f(t+1) = f(t) + b | b · n |

The correction from n+a to a+n in the photo is informative. The parameter stays on the left in the result. In either case the condition on the domain refers to **the next input**. With function iteration the input f(y) might even lie outside the domain.

[recurrence.py](recurrence.py) tries four placements of the successor or function symbol, two choices of increment letter and two choices of product letter. It assumes the same term at both locations on 106.12. It evaluates the two *proposed results* against the corresponding equations with parameters and arguments from 0 to 3, using ordinary arithmetic. The [first failing substitutions](recurrence.json) are checkable by hand.

* Iteration fails on addition at a = 0 and t = 0. For f(n) = n, f(f(0)) = 0, yet the step requires 1. Substituting just f(t) fails there too.
* The successor of the **value**, (f(t)), passes addition. It forces a step of 1 in the product example even for the zero multiplier. Reading the second example disambiguates the first.
* Two of sixteen choices survive. Both have f((y)). The two overwritten letters must agree. Setting a = 0 makes the a,a choice a correct definition of the zero function. Requiring a **free multiplier** would select b,b. That extra assumption is editorial. The ascenders provide separate evidence for b,b. The two recurrences hold for all natural arguments under the proposed readings by the defining equations of addition and multiplication.

These checks cannot tell us whether the writer made a mistake. Compare the [failed word prediction on 99](../35-triples/README.md).

## A short independent check for the worker

Generate a packet outside the repository with a fresh seed. Give a new reader only `isolated` first. Record the letter groups, the final letters and any earlier writing. Then give `expressions` and ask for literal readings and counts before offering `passages`. A convincing change of mind would identify the stroke or mathematical example that decided it. Retain the three answers separately. The organiser keeps the key. I inspected the crops myself. The selected controls include high and low letters on the same page, as well as a visible correction unrelated to the two target letters.

The tests and numerical replay need only Python. To build the private image packets use [the photo environment](../16-headings/README.md#reproduce-locally).

```bash
umask 077
O=$(mktemp -d)
python -B -m unittest -v
python -B recurrence.py | diff -u recurrence.json -
python -B reader36.py "$O/reader" --seed 13
```
