# Which letters should the scholar send back to the scan?

**For Alice after H71.** Save the witnesses to each step before throwing them away to get a yes or no. On the uncancelled argument [above R287](../../../edition/pages/p122.md), this cheap check on **two points** flags the 20 single x/y changes that can alter a conclusion. Checking only whether the final formula has a model on each finite size catches ten. **Also test pairs where the ink is disputed.** Six letters are harmless singly, yet 11 of their 15 pairs matter.

The first place I would send back is **122 r09, first argument under the second bar** (09c). On the chain 0 < 1, the candidates for *first element* change from {0} to {0,1} if Y(y,x) becomes Y(x,x). There is still a candidate either way. On the negative integers with a last element and no first, that tiny difference lets an infinite order pass the proposed finiteness test. The [earlier reader](../../../annotations/scholar_loop/ms2930/units/c29/page122/changes.tsv) actually reports **y written over x** here. The long descender is visible. I cannot date the two strokes. All three optical measures favor y at baseline.

[Plan and timing](plan.md) · [Finite results](finite.txt) · [Two-point differences](trace.txt) · [Photo checks](vision.txt) · [Generate reader packets](#two-packets-for-fresh-judges)

## What changed at which stage?

[R286](../../../annotations/scholar_loop/ms2930/sweep/results_amended.tsv) describes three existence claims. Take the [ledger's L64, L69 and L71](../../../annotations/scholar_loop/ms2930/ledger/c29/ledger.tsv) and ask for a strict total order Y in which each nontrivial cut is a jump. In order, the three versions add nothing, require a later point for every point, or require a last and a first point. On nonempty domains with all subsets available these define at most countable, countably infinite and finite respectively. The [page reader's S2–S5](../../../annotations/scholar_loop/ms2930/units/c29/page122/argument.md) give the argument. The missing closing bracket on r06 is taken as understood.

Keep the quantifiers. Within scopes with exactly x and y as individual variables, change one occurrence of x to y or vice versa at equality or in a predicate. This excludes the formal expansion of *Trans.*, which adds z. Letters a,b,… number these places left to right in each row. Thus r05 is `U(a) & V(b) → Y(c,d)` followed by `V(e) & Y(f,g) → V(h)`, each universally quantified. No other signs are tested.

| First difference seen | Sites | Count | Reason |
|---|---|---:|---|
| Existence on two points | 03c–f, 06a–f | 10 | Cannot order two points or cannot realize the jump |
| Which relations work on two points | 03a,b | 2 | Totality is lost, including on the empty relation |
| Which splits qualify | 05c,d | 2 | No split can meet the premise |
| Which points have a later point | 07a,b | 2 | No point has one under the changed formula |
| Which points are endpoints | 09a–d | 4 | Every point qualifies at one end |
| No change in the three claims | 05a,b,e–h | 6 | The other half of r05 still enforces the right splits |

[Finite evaluator](pivots82.py) walks the actual parsed ledger, changes individual arguments, and retains one bit per relation Y on sizes 1–4. U and V each range over the entire power set. The base relation counts for L64 and L71 are 1, 2, 6, 24. L69 accepts none. Reducing each count to zero or positive detects ten changes. Keeping the full sets of relations detects twelve, including 03a,b. The counts also detect those two here, rising to 3, 19 and 219 at sizes 2–4 for L64 and L71. [Local check](trace82.py) instead records which of the three strict partial orders on two points pass r03, which nonempty complementary splits satisfy r04–05 **jointly**, whether the jump on r06 works there, and the sets of x just inside the outer quantifiers on r07 and r09. It compares these records to the unaltered argument. Checking the two r05 implications in isolation would overstate their importance.

The local check was designed after inspecting the finite results. The page and the proof informed the choice of intermediate steps. This is a way to nominate places for inspection. It can overflag. Reversing **both** arguments on r07 changes the witnesses from {0} to {1} but still defines countably infinite domains, by reversing the order. And a successful check on two points gives no general guarantee about larger domains.

The same idea applies to [R287](../81-cuts/README.md). Give a two-cycle the split U = {0}, V = {1}. Both sources 0 and 1 yield a crossing for `xyxy`. Only source 0 works for `xyxx`. The existence test passes twice. This lets a small example **locate** the risk even when only an infinite example can **refute** the final claim. [Tests](test82.py) also reconstruct the two [H71](../../../annotations/letter_check/p122) shuffles and answers. Both judges have seven controls right and read xyxy twice.

## Why the differences persist

* **r03.** Replacing one argument of either comparison makes that comparison reflexive and false. Applying the other comparison in both orders to distinct elements contradicts asymmetry. Changing the equality instead makes it automatic. The empty relation then admits no nonempty ordered split, and satisfies both endpoint conditions on any nonempty domain, even an uncountable one. With no change, every finite size already works for L64 and L71. Irreflexivity and transitivity alone rule out L69 on finite domains.
* **r05.** For complementary nonempty U,V in a total order, all of U precedes all of V exactly when V is upward closed. Either implication alone is enough. Each of a,b,e,f,g,h flipped alone makes one implication automatic. Changing c or d requires an irreflexive relation to contain a loop for a pair across the split. No split qualifies, so the jump requirement disappears. Even the real unit interval with its endpoints then passes L71.
* **r06.** On a genuine split the two requested points have upper set V and lower set U respectively. Diagonalizing either Y gives an empty set. Changing V(y) to V(x) in the first half forces x outside V by testing y=x, and then x has no later point despite V lying above it. The second half is dual. Every nontrivial linear order has a split, by cutting just after the smaller of any two distinct elements.
* **r07 and r09.** A diagonal positive comparison is always false, eliminating even the natural numbers at r07. Under the bar it is always true. Removing the last-point test at r09 admits the naturals, removing the first-point test admits their reverse. Both orders have a jump at every nonempty cut. On every finite order the endpoints already exist.

**Pairs exceeded my prediction of ten by one.** Eight combinations of one of a,b with one of e,f,g,h on r05 remove both restrictions. Even a reversed split then needs a jump in the wrong direction, impossible on two points. Three more pairs (ab, eh, fg) reverse one restriction and leave the other forward. No split qualifies and L71 admits the unit interval. The other four pairs leave the first restriction operative and the second automatic. This exhausts the fifteen pairs among the six singly redundant sites.

## What the handwriting adds

[Centers](places82.py) were placed by eye with the formulas known. [Program](vision82.py) uses only the ten *shown* H71 signs as donors. It compares the largest connected component in a 50 × 80 window by height or by nearest normalized shape, repeating [study 81](../81-cuts/signs81.py) over three thresholds and nine shifts. The targets use the provisional ledger reading. The controls are binders. These are disagreements with a reading, with no independent ground truth.

| Method | Controls at baseline | Arguments at baseline | Arguments across 27 settings | Baseline misses on arguments |
|---|---:|---:|---:|---|
| Height | 15/16 | 24/26 | 24–25 | 05e, 06d |
| Chamfer | 16/16 | 25/26 | 22–25 | 05h |
| Cosine | 15/16 | 25/26 | 19–25 | 05h |

**The three disputed sites tell us what to inspect.** At 06d the x touches adjacent ink and height favors y in all 27 settings. The two shape measures favor x throughout. The y alternative would make the jump impossible. At 05h both shape measures give x throughout while height gives y. At 05e the baseline height gives y while both shape measures give x. Neither r05 edit alone changes the conclusion, but taking **both** would reverse closure. This combination is a stress test assembled from different methods. No baseline method made both errors together. The methods share the same components and cannot be counted as independent votes.

## Two packets for fresh judges

[Builder](packet82.py) uses the original photo and [Alice's H71 builder](../../../scripts/letter_check.py). Each packet has the same ten labeled examples, eight hidden binder controls (four of each letter) and thirteen questions. It adjusts the local brief for commas and equality. The smallest horizontal spacing between centers in overlapping row bands is 39 pixels. Pooling all 42 unlabelled windows at width 90 gives 13 overlapping pairs. At width 64 and with the pairs separated between packets, no query window overlaps any other window in its packet. Neighboring strokes can still be visible. I checked all 84 generated item images against the requested crops, two orderings of the same 42 signs. **No new judge has answered.**

Run from this folder with project dependencies and original photos. I used Python 3.12, OpenCV 5.1.0 and NumPy 2.3.5. The first two programs need only Python and the repository.

```bash
set -eo pipefail
python -B pivots82.py | cmp - finite.txt
python -B trace82.py | cmp - trace.txt
python -B vision82.py | cmp - vision.txt
python -B test82.py -q
python -B packet82.py
OUT=$(mktemp -d -p ../../../.. r286.XXXXXX)/packets
python -B packet82.py --build "$OUT"
```

If running the trial, use fresh sessions for each of A/opus, A/sonnet, B/opus and B/sonnet. Give each only its own folder, keeping the host files, other packet and this study outside. After collecting answers run `python -B ../../../scripts/letter_check.py score "$OUT/A"` and likewise for B. Report controls, abstentions, and the two groups of singly consequential and redundant places separately. Binder controls may be easier than crowded arguments. This tests reading at supplied locations. To test selection, first ask a different reader for the decisive addresses without this list, score the coverage of the twenty plus the r05 interactions, then compare to another page.
