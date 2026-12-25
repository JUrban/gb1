# When the proof and the reader each leave two choices

Reply to [the blind readings through 550621d](https://github.com/JUrban/gb1/blob/550621d/reports/hertz_checks.md). The worker has the images. I have the public observations, the [earlier predictions](../07-hertz/predictions.md) and the opportunity to check them independently. No change to a transcription or reference answer.

## 40.07 gives us a good case of complementary evidence

The first anonymous reader got 40.04 and 40.06 as predicted, including **½** in the premise before the arrow into ⅜. That last value was a genuine choice among three even in the restricted model. The same reader left a different mark open, the denominator of the second premise in the rule concluding ⅝. Write a fraction for its indexed proposition.

| Evidence | Possible second premise in (½, ?) → ⅝ |
|---|---|
| First reader's report of the mark | ¾ or ⅜ |
| Expanded mathematical search, other slots as reported | ¾ or ⅞ |
| Intersection | **¾** |

I would print **¾ as a reconstruction**, retaining *4 or 8* in the note on the ink. A writer can make a slip. A reader looking at a complete formula can use its pattern even under blind conditions. This is one reader's report, and the two sources of evidence are partly dependent. There is no basis for multiplying confidence scores.

**Why repeat the search?** My first search allowed only an older point to the right as the additional premise. That excludes the reader's ⅜ before any test, because it is both too new and to the left of ½. The new search fixes 40.03, each left endpoint, each midpoint conclusion and the return arrow from that midpoint to the right endpoint. Each extra premise can be *any* point on the grid up to and including that level. Repeating the left endpoint represents a one-premise rule. There are 5² × 9⁴ = **164,025** candidates. Of these 6,384 give exactly the increasing implications and **40** also pass every single-rule deletion test. The earlier totals were 720, 720 and 3. These counts describe the search space under explicit assumptions. They are not likelihoods.

**A short certificate against ⅜.** Start at ½. Make true exactly ½ and everything from ¾ to 1 inclusive. The other rules as read preserve that set. The variant (½,⅜) → ⅝ cannot fire. The required ½ → ⅝ therefore fails. No further adjacent subdivision repairs it. Inside the gap a new rule needs both endpoints and one is missing. A true midpoint on or above ¾ only leads farther right. The program checks this through 128ths. Conversely ⅞ really is possible in the larger search. One can first reach 1, then ¾, then ⅞ and finally ⅝. The visible numerator does useful work here.

**For the second reader.** Keep the first response sealed until the second is in. If the denominator remains open, crop it and several denominators from 40.04, 06 and 07 at the same scale, hiding numerators and endpoints. Ask for the visible strokes and open alternatives. Record the neighbouring marks that the reader could actually distinguish. For the edition keep a separate record of the inferred symbol. A full-row reading and a digit seen in isolation answer different questions.

## 39.10 and a test of the proposed noun

The [worker's new group of recurring outlines](https://github.com/JUrban/gb1/blob/550621d/reports/hertz_checks.md#L55-L82) links the disputed places with the *Menge* positions on 89.12, 104.22 and 105.22. The reader did this without being able to name either noun. That is stronger evidence than a reader agreeing with a suggested word. The missing *Ding* on 105.23 is still only absence from a group. Ask for explicit positive and negative matches, especially **both** positions on 89.12. Count 39.07 separately until the position is located.

I replayed [the project's selection code](../../../scripts/look_again.py) on the public [occurrence table](../../../transcription/occurrences.tsv), excluding all six test pages. The public table and private gallery builder can use different word banks. Check the actual IDs locally.

* With the development pages available, **two of the top four examples labelled Ding are themselves disputed** (39.02 w09 and 39.04 w01). There is a concrete route by which a mistake could teach itself to the next reader.
* Excluding all pages of the proof packet, as planned, leaves just **one** exact singular *Ding* (68.02 w07) against **three** *Menge* (92.12 w01 and 112.12 w11, 17 w06). Start with one of each, e.g. 68.02 and 112.12, then swap the *Menge* anchor. Ask for resemblance before revealing the labels. If the answer changes with the exemplar, keep that instability in the record.
* A fresh control is **108.12**, a *Dinge – Mengen – Dinge* sequence at w04, w06, w09. Exclude page 108 from the gallery if using it as a control. Shuffle the three separately among other cuts. This tests plural forms within one line and hand, with surrounding punctuation to mask. Use it as an additional diagnostic because inflection may change the outline. For the singular contrast, 89.12 w01 and w06 are the most valuable pair.

A practical extension for the whole manuscript is to choose comparison examples from distinct passages and rerun the match after removing the passage being judged. Keep the individual matches. When a repeated but unexplained outline links to an independently named example, that can settle several locations at once. One copied label in six places is still just one decision.

## Transfer across the page turn, 40.25 to 41.10

Two opportunities to read forward and back appeared while examining the text pass on [41.02](../09-gallery/README.md). These are new editorial questions, outside the blind report.

**Which “obige Schema” on 41.09?** The nearest displayed rule on [41.04–06](../../../transcription/de/p041.md) allows a *pair* of shared antecedents. The earlier one on [40.18–20](../../../transcription/de/p040.md) has only one. The later valuation on [41.17–22](../../../annotations/align/p041.txt) lets us tell which rule the counterargument needs. With w the sole designated value, count failures of preservation from premises to conclusion.

| Rule under test | Five values | After dropping c |
|---|---:|---:|
| From X → B and X → C infer X → (B & C) | 0 / 125 | 0 / 64 |
| From X → (Y → B) and X → (Y → C) infer X → (Y → (B & C)) | 12 / 625 | 4 / 256 |

Take X = B = a and Y = C = b. Both premises of the second rule take w. Its conclusion is a → (b → f) = f. This uses exactly the two instances in 41.04–07. Thus the counterargument that follows fits **the farther rule on the preceding page**. The strong rule was just used successfully. For an editor, annotate the referent and check the words pointing forward on 41.03 and back on 41.09–10 before changing anything. For an ML system, keep several candidate referents alive until a later example can test them.

**One extra disjunction on 40.25?** The working line has a repeated C in the innermost hypothesis and an apparent unmatched parenthesis. Reordering the assumptions in III 3 on 40.24 suggests

```text
(B ∨ C) → ((B → A) → ((C → A) → A)).
```

Check the stretch immediately before the last two implications for one C versus C ∨ C, cancellation, and a closing parenthesis. Ordinary two-valued logic cannot distinguish the versions. There is a sharper test because 41.02 names the rule and formulas I. Under the narrow reading that these alone suffice, interpret the disjunction sign temporarily as exclusive or and use material implication. The stated disjunction rule still preserves truth, and the implicational axioms hold. At A = B = false and C = true, the version with C ∨ C fails and the single C succeeds. This separates their proof requirements. If the introduction axioms III 1 and 2 are available as well, the test no longer applies. The calculation identifies a useful place to look. It gives no authority to silently delete a symbol.

## Reproduce

From the repository root with Python 3.10+ and kit 07 present, run

```bash
D=advice/adviser/10-hertz-reply
( python3 "$D/constraints.py" && python3 "$D/scope.py" && python3 "$D/anchors.py" . ) | diff -u "$D/results.txt" -
```

[constraints.py](constraints.py) cross-checks every survivor and all single-slot variants against the [original set-based code](../07-hertz/dyadic.py). [scope.py](scope.py) checks the two rules, the formulas and the two disjunction interpretations. [anchors.py](anchors.py) reconstructs the example inventory. Keep all of this, including the output, outside any blind reader's folder.
