# Study 158 · Read the next arrow before correcting the fraction

In [40.06](../../../edition/pages/p040.md) a rule concludes ⅜.
Reading both digits from the photograph while checking the entire
argument gave me **(¾, ¼) → ⅜**. Requiring ascending premises and
quarters or halves in 04 still gave a valid but wrong **(¼, ¾) → ⅜**.

Now read one step ahead. The next rule is **⅜ → ½**. Starting in
40.03, Bernays repeatedly writes a pair of the form
`(a, b) → c` followed by `c → b`. The ½ on the right of the return
arrow predicts the second premise. That gives **(¼, ½) → ⅜**.
The search below can use the pattern even when it must read that
return arrow too. As in the manuscript, each fraction here
stands for the index on the letter a.

## How much did the argument buy?

[Study 157](../157-fractions/README.md) supplied every numerator.
Here each of 24 positions independently allows ⅛, ¼, ⅜, ½, ⅝, ¾ or ⅞.
Supply the first two rows, the layout, integer indices and hand-marked
digit boxes on 40.04, 06 and 07. Score whole fractions on the 22
agreed positions in the [reference](../../../annotations/formulas/p040.tsv).
Keep positions 18 and 21 out of both scoring and questions.

| Evidence | First gallery /22 | Mean /22 | All 22 /72 | Mean /22 keeping aspect | All 22 /72 keeping aspect |
|---|---:|---:|---:|---:|---:|
| Ink, each fraction separately | 14 | 13.00 | 0 | 12.51 | 0 |
| Ink and proof | 20 | 19.69 | 20 | 18.92 | 0 |
| Ink, proof and two conventions | 21 | 20.14 | 20 | 19.28 | 0 |
| Ink and adjacent returns alone | 13 | 13.58 | 0 | 11.92 | 0 |
| Ink, proof and adjacent returns | **22** | **22.00** | **72** | **22.00** | **72** |
| Ink and proof, choose among 48 return arrangements | 22 | 21.39 | 62 | 21.42 | 66 |

The first three rows follow the [plan](plan.md) at `2d57a58d`.
**The return tests are exploratory.** I added them after seeing the
errors. All 72 galleries reuse one familiar table. I knew the readings
when marking the crops (`483b8da1`). This tests how to use sparse
evidence once someone has located the symbols. It gives no estimate
of accuracy on unseen pages.

* [One example per digit](read158.py), all on the
  [previous photograph](../../../edition/pages/p039.md). First take
  1, 2 and 5 from 39.06 and 3, 4, 7 and 8 from 39.17. Cycle through
  all choices from these two formulas and 39.12's repeat of 06.
  Add the two cosine similarities of blurred 32 × 32 masks for each
  fraction, then sum over positions. Repeat with padding before resizing.
* Require exactly the increasing implications on the eighths grid
  and require every rule to be indispensable, following
  [L28–29](../../../annotations/scholar_loop/ms2930/ledger/c10/checks/make_ledger.py).
  For square masks that fixed 492 agreed positions across the galleries
  and spoiled ten. The two optional conventions exclude eighths in 04
  and put joint premises in increasing order.
* [Pairing](return158.py) ties ten pairs of fraction positions.
  To test adjacency, reassign the four returns between fractions in
  all 24 orders and the two returns to 1 in both orders. Each arrangement
  admits 32 proof-valid tables. Score all 1,536 without favoring the
  neighbor. The adjacent arrangement wins 62 or 66 times. The best
  fixed nonadjacent arrangement averages 20/22 under either resizing.
* On the two disputed positions, independent images gave ¾ twice in
  32/72 or 64/72 galleries. Adding the proof gave that pair every time
  before questions, as did requiring adjacent returns. Free choice
  among arrangements gave it 70 or 66 times. **Keep both brackets.**
  The assumed pattern can conceal a slip.

## What follows without seeing a digit?

| Conditions | Ordered readings | Positions forced /24 | Mean matches /22 if uniform |
|---|---:|---:|---:|
| Proof | 44,513,280 | 0 | 4.69 |
| Proof and two conventions | 576 | 9 | 14.42 |
| Proof and adjacent returns | 32 | 0 | 7.25 |
| All three restrictions together | 2 | 14 | 18.00 |

Those last two differ by exchanging the subdivisions leading to ⅜ and
⅝. Also require the four subdivisions across 06–07 to proceed from
left to right by first premise and the published reconstruction is
the only survivor. This additional assumption came after inspection.
A perfect score could reflect knowledge of the construction alone.

### Why the enumeration is exhaustive

Use units of ⅛. [Group the rules](chains158.py) by smallest premise
`i`. A head at or below that minimum would be redundant or give a
decreasing implication. Thus, after reaching any higher `q`, one can
reach everything above it using only groups above `i`.

Each singleton 0 through 7 needs a first move. Two unary moves at the
same point would make one redundant since the lower target implies
the higher. There are exactly eight unary rules, so a binary rule
cannot repeat its premise either. Starting at `i` the unary move
reaches a threshold `q₁`. Every further indispensable move must
strictly lower it until `i+1`. If two moves are available at one step,
the lower target suffices for both. Thus the other premise of move `j`
must have just become available, in `[qⱼ₋₁, qⱼ₋₂)` with `q₀ = 9`.
Conversely deleting a link strands the chain at the previous step.

The zero group has 12 choices and two placements apiece. The others
give 2,415 choices with 768 placements apiece including premise order.
Their product gives the full count. Forward chaining and truth tables
checked all 28,980 unordered combinations. Exhaustive subsets on
smaller grids agree, and restoring the numerators gives precisely the
eight solutions of 157.

## Which three questions?

[Simulate](replay158.py) exact replies on three agreed positions,
recomputing the best proof-valid reading after each. Choose the first
eligible position changed by the closest rival table, the smallest
gap between the top two individual image scores, or the first position
not yet queried. The first policy minimizes the loss for changing an answer.
These comparisons omit the exploratory pairing constraint.

| Policy | First gallery positions | Mean /22 | All 22 /72 | Direct fixes | Other fixes | Other harms | Mean /22 keeping aspect |
|---|---|---:|---:|---:|---:|---:|---:|
| Closest rival | 4, 1, 12 | 21.28 | 36 | 100 | 22 | 8 | 21.57 |
| Individual gap | 12, 8, 4 | 20.08 | 23 | 31 | 14 | 17 | 20.49 |
| Manuscript order | 1, 2, 3 | 20.50 | 26 | 48 | 10 | 0 | 19.92 |

Direct fixes count initial errors among the 216 requested positions.
Other changes compare initial and final readings elsewhere, all with
square masks. Most gains came from **asking about the wrong fractions
themselves**. With both conventions, the closest rival points straight
to position 13 in the opening example. After three replies this version
matched all 22 in 60/72 or 66/72 galleries.

**For the next scholar packet.** Show the next sequent with the
disputed one. Ask which indices visibly recur before revealing a
proposed value. Include pairs where the next arrow goes somewhere
else and let the reader reject the pattern. Measure how often an
exception gets silently “repaired”. A false link could spread one
misreading to two places.

## Reproduce

Based on `d69f970a`, worker through [H113](../../../notes/NOTEBOOK.md)
at `f99f1a49`. Use [132's environment](../132-proof-bars/README.md#reproduce)
with the original photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1
python -B test158.py
python -B replay158.py
python -B return158.py
```

The scripts print readings in eighths, so `66` in the disputed column
means two instances of ¾. [Preceding examples](preceding.tsv) give
row, class and box. [Additional numerators](remaining.tsv) give
one-based position and box. Both use left, top, right and bottom
with the last two exclusive. Other boxes come from
[157](../157-fractions/parallel.tsv) and its [denominators](../157-fractions/digits.tsv).
