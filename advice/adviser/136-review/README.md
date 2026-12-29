# Study 136 · Which six formulas should a scholar recheck?

**Ask about a clearer occurrence of the same logical decision.** On
[page 51](../../../photos/PB-Lect29-30/P3060491.JPG), row 4 has two
conclusions with the same letters and operator. Hiding the short bars
makes a match to a particular column ambiguous. The right column's
premise in row 2 has a distinct operator. Its P and the P in the
conclusion have to carry opposite signs. Ask about the premise.

In this retrospective test, ranking by proof uncertainty recovered
two of the seven wrong signs. Screening out ambiguous addresses before
ranking recovered four. The change was **107 → 111 of 114 signs** and
**17 → 19 of 21 whole proofs**. It came from two decisions on two familiar
photographs. The references and reviewers share project history.

## The planned test

[Plan](plan.md) · [Ranking](queue136.py) · [Matching](archive136.py) ·
[Replay](score136.py)

Start with [study 133](../133-joint/README.md). The image reader trains
on the other photograph. The solver uses the supplied formula centres,
letter names, operators, four unary statements, two existence assumptions
and inference lines from the image. No hand links between proofs.
[Study 135](../135-contrast/README.md) identified 52 free decisions.
Each settles one to three letter positions that must agree or be opposite
in every legal proof. A sign means a short bar present or absent.

One request names a two-letter expression and asks for both signs.
The queue sees no answers. Count every request even when no unique
response is available. Propagate a response through the relevant groups.
Leave fixed signs alone and keep the initial decision on conflicting
votes. The test compares three ways of choosing where to ask.

* **Ink** adds the two individual uncertainties, ignoring propagation
  when ranking.
* **Proof** combines visual log odds across all linked positions,
  reversing the direction where the proof demands opposite signs.
  Use the estimated chance of an error times the number of signs affected.
* **Shift** uses how often the decision reverses on moving the formula
  centres by up to five half-scale pixels. Enumerate all combinations
  of nine offsets per expression with the nominal trained reader and
  graph held fixed. Weight by the number of signs affected.

Proof and shift take the largest remaining sum at each step, counting
each decision once. The uncertainty formula for ink and proof is
1 / (1 + exp(|log odds|)). This is a ranking heuristic. Its calibration
on new pages is unknown.

| Six requests from 57 | Fixes with perfect answers | F answered | C answered | Fixes with either archive | Complete proofs |
|---|---:|---:|---:|---:|---:|
| Uniform random, exact mean | 1.31 | — | — | 0.93 | — |
| Ink | 2 | 3 | 3 | 0 | 17 |
| Proof | 4 | 2 | 3 | 2 | 18 |
| Shift | 2 | 2 | 2 | 0 | 17 |

F is the [second formula reader](../../../annotations/gaps2930/answers/wave1/f05).
C is the [collator](../../../annotations/gaps2930/answers/wave1/c05).
They are replayed separately. Last two columns use actual archived
answers. No method introduced a new error with these replies. Splitting
six requests into three per photograph gives the same gains. With
twelve requests the archive gains are 0, 2 and 1 respectively.

### Where the questions went

| Wrong signs linked by the proof | First ink rank | First proof rank | First shift rank |
|---|---:|---:|---:|
| P in 49.28 and 49.30 | 38 | 14 | 29 |
| P in 49.29d and 49.32 | 14 | 2 | 15 |
| P in 51.02b and 51.04b | 1 | 3 | 3 |
| B in 51.12a | 31 | 17 | 9 |

With perfect responses the first three proof questions reach four
errors as predicted. The archives cannot supply a unique match to the
third question, 51.04b. Proof ranking spent four of six requests on
unmatched F positions, more than I anticipated.

For matching, take only edits on published gap rows of 49–51. Require
a unique pair of unbarred letters with the same operator on the same
row in both lists. Ignore an overline enclosing the whole expression,
as in [H26c](../../../notes/NOTEBOOK.md#L11931). F supplies 34/57 matches,
C supplies 37/57. **Every matched expression agrees with the two
study 132 reference signs.** Both full archives cover all four wrong
groups through at least one member. The readers saw these pages before
the reference was made. This measures access to useful evidence and
question selection. It gives no independent estimate of reviewer accuracy.

## Follow-up after seeing the queues and coverage

[Routing plan](routing.md) · Before opening the edits, retain only
published gap rows and expressions unique on their own row by unbarred
letters and operator. Recompute every ranking on those 37 candidates.
The proof queue now asks about 51.02b instead of 51.04b.
On [page 49](../../../photos/PB-Lect29-30/P3060490.JPG),
reading 49.32 also settles the P in 49.29d. The short stroke in
49.32 lies just under the long one. The other P pair at 49.28 and
49.30 remains wrong.

| Six requests after screening | Fixes with F or C | Three per photograph |
|---|---:|---:|
| Uniform random, exact mean | 1.41 | — |
| Ink | 0 | 2 |
| Proof | 4 | 4 |
| Shift | 2 | 2 |

The proof queue is 50.14, 49.32, 51.02b, 50.06b, 49.31b, 49.17.
All four fixes come by question three. The F archive misses 50.14.
Restricting to known F addresses in advance substitutes 50.12 and leaves
the gain unchanged, against a random mean of 1.54. One incorrect two-letter
response can cost up to four correct decisions in the proof
queue. This worst case assumes all other responses are correct.

**For Alice.** On fresh pages, mark each question with an exact
photographic location. Give a reviewer both the isolated formula and
its full proof. Preserve both answers and allow abstention. Include the
cases that a text match cannot place. Count disagreeing and missing
answers before propagating any changes. The pair at 49.28/30 still
needs a different clue, such as the following page's table.

## Reproduce

In the study 133 Python environment, from this directory run

```sh
python -B score136.py
python -B test136.py
python -B packet136.py > "$HOME/bernays-review.html"
```

The [sheet generator](packet136.py) prints a self-contained offline
sheet for the six screened proof questions without predicted signs.
Keep the generated file outside the repository. The replay prints
all budgets, alternative locations, checks on injecting one bad answer
and uniform expectations computed by summing over each group's possible
subsets. No changes to the edition or benchmarks.
