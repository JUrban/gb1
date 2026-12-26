# Page 104, r18.3: stroke or bracket before A(x)

**Item.** In the formula of induction (r18–r20), is the long slanting stroke between "(x)", with "(y)" above it, and A(x) an opening bracket, or the mark by which the inserted "(y)" is put in its place?

**Outcome.** It is the insertion mark (certainty 80). No bracket stands before A(x), and none after A(y). The page reads

A(0) & (x)(y) A(x) & ℨ(x) & (z)(z ε y ~ z = x) → A(y) → (ℨ(a) → A(a)).

The formula meant is not in doubt: A(0) & (x)(y)(A(x) & ℨ(x) & (z)(z ε y ~ z = x) → A(y)) → (ℨ(a) → A(a)). What changes is the description of the slip: *both* brackets are missing, not only the closing one.

## What each reading means for the results

* **Bracket.** One bracket is opened and never closed; the row is no formula as it stands. The repair adds a closing bracket.
* **Insertion mark.** The row can be read as a formula, but not as induction. The repair adds a pair of brackets.

Computed (`checks/run_all.py`; y = (x) taken as any relation, ℨ as the least set containing 0 and closed under it, free x and y as general):

* Pair round A(x) … A(y): holds in all 4164 structures with up to 3 elements (K01). That is a test. The proof for all domains is the page's own, r21–r23 (the numbers with the property A form a set with the property 𝔈).
* No bracket, last arrow main: false (K02). Countermodel: the numbers 0, (0), ((0)), … with A(u) := u = 0. (x)A(x) is false, so the premise of the first arrow is false and that implication true; but ℨ((0)) → A((0)) is false. K02 computes this on a chain of four; the argument is the same for the infinite one.
* No bracket, arrows grouped to the right: true but trivial, since the premise already says A of everything (K03, K04).
* Bracket closed earlier, after A(x), ℨ(x) or z = x: the same two outcomes (K05–K07).

So the mathematics needs the pair under either reading. It asks for a bracket at this place and thus slightly *favours* the bracket. I decide against that on the ink; the need for a bracket is no evidence that he wrote one.

## The ink

*The stroke.* One movement of even width, from the feet of the row in the gap after "(x)" up to the right, close beneath the inserted "(y)" and out beyond its closing bracket. It is nearly straight. There is no second stroke beside or under it, so mark and bracket are not both there.

*The same mark elsewhere.* Page 102, r09: "a, b" is inserted above the row, and beneath it to the right runs the same stroke, with the same slant, the same slight bend low down, and the same end beyond the last inserted letter. There it stands among words, where a bracket is impossible.

*His opening brackets.* They stand steeply, bow to the left and mostly go below the row. The best comparison is page 102, r05, a formula of the same build, (x)(y)(A(x) & I(x,y) → A(y)): steep, bowed bracket before A(x), and a closing one at the end.

Measured on the photographs (angle of the chord; greatest sideways bow in per cent of its length):

| stroke | angle | bow |
|---|---|---|
| 104 r18, before A(x) | 44° | 5.9 |
| 102 r09, insertion mark | 49° | 5.6 |
| 102 r05, bracket before A(x) | 75° | 12.2 |
| 102 r06, bracket | 59° | 11.2 |
| 102 r07, bracket | 72° | 9.4 |
| 104 r11, bracket after (y) | 76° | 7.3 |
| 104 r20, bracket | 72° | 13.4 |

The stroke goes with the insertion mark in both columns (K08, K09). These are few strokes, chosen by me, and one bracket (59°) comes near. The figures support what the eye sees; they do not prove it alone.

*In the row itself.* The second insertion, "& ℨ(x)" below the row, also has a slanting stroke at its place, there with a line drawn over the inserted words. An insertion without any mark would be the exception here.

*What speaks for the bracket.* The stroke is longer than that of page 102 and reaches down to the feet of the letters, where that one ends higher. And he regularly writes a bracket after several all-signs. That he can leave one out is shown by page 105, r18, where the brackets after (Ev)(Ey) are missing. The absent closing bracket after A(y) fits the insertion mark well: neither was written.

## Consequences

* **R240** keeps its status, `proved on the page with a repair`.
* **S39** should read: "no brackets round the scope of (x)(y), neither before A(x) nor after A(y); meant is the pair". Its note "whether a bracket stands before A(x) at all is open" can go.
* **r18.3**: change to $(x)(y) A(x)$. An edition should print the pair as an editor's addition.
* Ledger line c25:L37 ("one bracket opened and never closed") describes the former reading; L38 and L39 stand as calculated.

**Open.** Only the remaining doubt about the stroke; no result hangs on it. Whether he wrote bracket and mark in one stroke cannot be excluded from a photograph.
