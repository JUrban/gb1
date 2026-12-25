# Reading Bernays by reconstructing the argument

Review of [JUrban/gb1 at b2d1714](https://github.com/JUrban/gb1/tree/b2d1714eba82a0d89f19415f682a8b732833a0de) • Bernays, Hs 973:212 • manuscript pages and segmented rows, so 40.06 means page 40, row 6.

**The best next experiment is to make the reader predict a small piece of writing that could prove it wrong.** For page 40 the reader can get as far as a particular fraction in one rule. For pages 86–87 it can predict a sequence of short signs. For pages 120–124 it can use a second occurrence of an unusual formula to identify a missing word. These are three different ways to use the same skill.

I checked the new [investigation](https://github.com/JUrban/gb1/blob/b2d1714/reports/investigation.md), public archives, edition, line notes and the printed journal scans. I do not have the original Bernays photographs or the worker's private judgments. I distinguish the worker's visual observations, my readings of the printed sources and new predictions for the worker. No changes to the edition or its reference scores.

## 1. Hertz credits Bernays twice

The strongest source is [Paul Hertz, *Über Axiomensysteme für beliebige Satzsysteme*, Math. Ann. 101 (1929), 457–514](https://doi.org/10.1007/BF01454856). The Göttingen article PDF includes a cover. These links open the relevant places.

| Printed page | What is there | What to do in the manuscript |
|---|---|---|
| [469–470](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=14) | A source with arrows to every higher index and a descending chain among the others. Deletion leaves an incomplete system. | Compare 38.02–15, shifting Hertz's indices down one. Check the numeral 1 versus letter l in the successor. A jump by any positive integer suffices in one argument, but the adjacent edges are essential in the basis. |
| [470, notes 21–22](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=15) | The dyadic diagram from 0 to 1. The note attached to this example refers back to the communication from **Fritz London**. | Identify the underlined London on 39.14 in an editorial note. Keep the attribution to the example distinct from the independent presentation on p. 40. |
| [471](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=16) | Deletion can leave nothing, or an insufficient remainder. Hertz changes the allowed rules and defines abundant via removable antecedents. | The word on 39.19–20 is worth testing against *Streichverfahren*, *Streichungsverfahren* and the transmitted *Strichungsverfahren*. The end spans two boxes. |
| [479–480, §5](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=24) | The exact heading **Vermeidbarkeit abundanter Sätze**. Hertz says the simpler proof he gives comes from P. Bernays. | This is an exceptionally close parallel to 37.18–19. It explains why a technical word missing from the transcriber's vocabulary matters. |
| [481, case 2](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=26) | The three-point chain has another independent basis, a → c, b → c, ac → b. | Substitute a = 0, b = ½, c = 1. This gives exactly the three rules already reported on 40.02–03. Iterate this construction inside each adjacent interval. |
| [482, case 3 and note 38](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=27) | The prefix construction followed by “eine sehr einfache von Herrn P. Bernays herrührende Überlegung”. The first countermodel makes precisely an initial segment true, the second a singleton. | This is the proof on 38.19–39.12. We have a contemporary printed account of an argument credited to Bernays himself. |
| [483, case 4](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=28) | Hertz leaves open whether non-null closed systems can lack independent bases altogether. | A close parallel to the question on 40.09–14. The scope of the question matters. |

The especially interesting possibility is that the lecture combines **London's infinite example on 470 with Hertz's finite construction on 481**. The first provides the problem, the second a way to solve it. I have not established priority or direct copying. Hertz's printed dyadic diagram alone has the wrong arrows for a transcription of p. 40.

### The negative prefix is a particularly good test of judgment

The [1923 definition](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf#page=19) and [theorems 72–73](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0089/LOG_0007.pdf#page=23) support the polarity. The new image experiment adds something different. The unprompted readers grouped the family even while naming it *independent*. The candidate judges could use the missing p and low nd loop. The predicted presence of the prefix on 38.11 and absence on 38.16 both held up. The joined prefix on 37.19 has slightly weaker visual support.

**I withdraw my predicted Inabundanz on 40.12.** All four readers report the plain noun. Keep *Abundanz* as the best reported reading, the faint *Verzicht* tentative, and the mathematical interpretation in a separate note. Check 40.10 → 09 → 13 → 12 → 14 on the full image, including the boundary between *die* and the noun. An unattached mark might lie outside a cropped word. If none appears, do not add one.

There is a remarkable control in the **printed** source. I verified the glyphs on the scans.

* The heading on 479 says *Vermeidbarkeit abundanter Sätze*. Under it the statement actually prints *kein in-abundanter Satz* across a line break. Yet the proof on [480](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=25) ends with *nur inabundante Sätze*. Near the foot of 480 the next argument again prints *ohne inabundante Sätze*. Its continuation excludes an abundant conclusion.
* On 481, case 3 prints that all independent systems contain *inabundante Axiome*. Cases 1 and 2 would overlap this description. The actual example on 482–483 explains the intended distinction. No wholly inabundant independent basis exists there. Every independent basis must include something abundant.

These look like polarity slips in print. They are evidence that an authoritative source can itself conflict with a proof. They do not establish which word Bernays wrote or why. For 40.12, read literally, giving up abundant rules would undo the very construction just made. The natural general question concerns dropping the restriction to inabundant axioms. The exact wording remains open.

[Gentzen, 1933, p. 329](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0107/LOG_0025.pdf#page=2) later answers both a broad and a narrower question. Some infinite closed systems have no independent basis. Every countably infinite closed **linear** system does have one in his sense, allowing non-linear axioms. [Pages 339–340](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0107/LOG_0025.pdf#page=12) reproduce the prefix example and explicitly refer to Hertz. This later paper is a retrospective check. Its wording cannot be imported into the 1929/30 lecture.

## 2. Recover the omitted reasoning on page 39

The [line notes](https://github.com/JUrban/gb1/blob/b2d1714/annotations/align/p039.txt) already identify a possible eye-skip between two occurrences of *erfüllt, weil*. The proof tells us precisely what the lost contrast has to do. Write Pₖ for the rule with all indices from 0 through k−1 as premises and k as conclusion. Make exactly 0, 1, 2, 3, 4 true.

| Rules | Reason |
|---|---|
| P₁ through P₄ | Each conclusion is in the chosen set. |
| P₅ | All premises hold and its conclusion fails. This is the one broken rule. |
| P₆ onward | Each premise list includes 5. The antecedent fails. |
| Descending arrows | A true positive index has its positive predecessor in the set whenever that arrow is present. |

The text now makes the first four depend on 5. That assigns the reason for the **later** block to the **earlier** block. For 39.09–11 I would offer this *sense reconstruction* to an editor after the first blind pass.

> … erfüllt, weil [die betreffenden aₖ dieser Menge angehören]. [Die für k ≥ 6 sind] auch erfüllt, weil sie ja nur etwas fordern für den Fall, dass 5 dieser Menge angehört …

The brackets indicate conjecture. The line notes already see aₖ, k ≥ 6 and the repeated clause. Keep the general formula on 39.09 distinct from its k = 5 instance. The last line of the proof returns to the failed instance.

**A decisive same-hand comparison is 89.12**, which contains both *Menge* and *Ding* in one row. Also compare consecutive 105.22–23, and 104.22. The text at 39.02, 04, 07, 10 and 11 alternates among grammatical forms that point towards *Menge*. The project's doubts file already suggests it. Hertz writes *Bereich* and *Elementenbereich*. Those are sensible rival candidates. Check the article and the first strokes independently, and test for different words across the occurrences. The mathematics identifies a collection. Its name remains open.

Two other checks within the passage are inexpensive. At 37.21–22 the three archived stages agree on *zB … aus … ableitbar* and *wenn … so …*. Check which formula precedes *aus*. At 43.20 they agree on *Axiome zusammen*. Starting with all seven consequent letters together, the substitutions on [44.02–17](https://github.com/JUrban/gb1/blob/b2d1714/annotations/align/p044.txt) remove s, then r, then u,v,w,k together, then f, recovering exactly a,b,c,d,g,h,i → s. Compare the final outline with *zusammen* on 6.07–08. The calculation checks the operation. Other descriptions of that operation are possible.

## 3. Let the proof tell the camera where to look

[Page 40](https://github.com/JUrban/gb1/blob/b2d1714/annotations/align/p040.txt) supplies the first three rules, counts of later sequents and some indices. Before inspecting Hertz 1929, I wrote down the following completion from those clues. See predictions.md for the original record. It is an exploratory prediction. I have seen no new handwriting.

Suppress the letter a and use parentheses to list joint premises. Start with 0 → 1. Whenever l and r are consecutive at a stage, insert their midpoint m with **(l,r) → m and m → r**. Keep the older rules.

| Row | First pair | Second pair |
|---|---|---|
| 40.04 | (0,½) → ¼ and ¼ → ½ | (½,1) → ¾ and ¾ → 1 |
| 40.06 | (0,¼) → ⅛ and ⅛ → ¼ | (¼,½) → ⅜ and ⅜ → ½ |
| 40.07 | (½,¾) → ⅝ and ⅝ → ¾ | (¾,1) → ⅞ and ⅞ → 1 |

**Why the construction works even at infinity.** By induction l already entails r, so the pair gives l → m → r. Any two dyadics appear on one finite grid. No rule takes a set of indices above a threshold below that threshold. Hence precisely the desired single-premise implications hold, apart from identities. The conjunction rules are consequences of those single-premise implications.

To show independence, assign true exactly the following sets of indices. Each assignment violates the indicated rule alone.

* For 0 → 1 take {0}.
* For m → r take {m}. Each midpoint is introduced once and every two-premise rule needs two distinct points.
* For (l,r) → m take {l} together with all dyadics ≥ r. A finer interval inside [l,r] lacks at least one endpoint. A coarser one cannot introduce a point strictly between l and r. A true midpoint cannot have its right endpoint inside that gap.

In contrast, a basis using only nontrivial increasing arrows cannot be independent. For any proposed edge p → q take a dyadic t strictly between. A complete basis supplies paths p → t and t → q. Strict increase prevents either path from using p → q. Thus this edge can be deleted. In the full system the added premises give an abundant axiom a real job.

**What is forced by the proof?** The script dyadic.py keeps m → r fixed and tries either l → m alone or (l,e) → m for each older grid point e to the right of l. Through eighths this gives 1,440 possibilities if we mask the first midpoint too, **720 with the reported 40.03 fixed**. The count assumes this rule form and placement. It does not represent every readable formula, and the script deliberately ignores the rough index lists on the later rows.

Every one of the 720 has the right closure. Just **three** are independent. Changing (0,½) → ¼ to (0,1) → ¼, for example, bypasses the rule for ½ via ¼ → ½. That gives a useful check on 40.04. More interestingly, all three survivors agree everywhere except the second antecedent of **the rule concluding ⅜ on 40.06**. It can be **½, ¾ or 1**. The repeated three-point construction favors ½. The notes mention ½ in this row, which by itself settles little since the adjacent arrow ends in ½ anyway.

The ambiguity survives refinement. Extend any old countermodel by making each new midpoint true exactly when both endpoints are true. This preserves the failure of the designated old rule. For new rules the singleton and gap witnesses still work because the older rules have older endpoints. Merely checking more levels need not resolve the fraction.

**First image request.** Read all four sequents on row 6 without showing choices. Then isolate the subscript just before the arrow into ⅜. Compare it to the subscript after the arrow out of ⅜, and compare the other adjacent pairs. Allow missing premises, other fractions, a different order or an unreadable mark. Row 4 tests a strong constraint. Row 6 is where the proof deliberately leaves the decision to the eye. Both outcomes would be informative.

## 4. A second investigation four pages apart

The worker's notebook lists 120.13 as *umkehrbare/eindeutige*. The raw archived rows change the problem. A1, the strict reader and the image reader all contain the **two-word** phrase *umkehrbar eindeutige*. The competing complete noun phrases are

> eine umkehrbare Abbildung auf einer echten Teilmenge

> eine umkehrbar eindeutige Abbildung auf eine echte Teilmenge

A single substitution hides the inserted word. The manuscript offers unusually strong opportunities to check it.

1. [117.05](https://github.com/JUrban/gb1/blob/b2d1714/annotations/align/p117.txt) has *Die Beziehung Sq ist umkehrbar eindeutig*. Compare each of the two signs or the join, allowing the inflection at the end. [120.16](https://github.com/JUrban/gb1/blob/b2d1714/annotations/align/p120.txt) uses the abbreviation *Umk.-eind.*.
2. [123](https://github.com/JUrban/gb1/blob/b2d1714/edition/pages/p123.md) defines the property using uniqueness in each direction. [124.12–17](https://github.com/JUrban/gb1/blob/b2d1714/annotations/align/p124.txt) returns to it, contains a cancelled “S. 120.” and explains how to express the requirement without identity.
3. The worker's line aligner already recorded the surprising four-variable formula on 120.14–15. **Exactly the same argument order appears on 124.17.** A syntax-based search can find that link even with both prose labels missing. Each of the four variables matters.

Let Y(x,y) mean there is an edge x → y. In both versions there is a source with no predecessor and every vertex has a successor. The working transcription repeats transitivity from the preceding example. Take two vertices 0,1 with edges 0 → 1 and 1 → 1. The source, successor and transitivity requirements hold. This cannot express infinity. The first example had a separate ban on loops. The second version in the working text has lost it.

The alignment instead gives

> Y(x,u) ∧ Y(y,u) ∧ Y(v,x) ⇒ Y(v,y).

Any two vertices sharing a successor have the same set of predecessors, by interchanging x and y. To see the consequence, follow a path from the source. If positions i < j ever coincide, we have a path of length j reaching the vertex at position i. When i > 0, the penultimate vertices of the two paths share a successor. The longer path's preceding edge therefore also reaches the shorter path's penultimate vertex. This gives a path of length j−1 to position i−1. Repeat until a positive-length path reaches the source, impossible. The case i = 0 is immediate. Finite domains are excluded. The ordinary successor relation on the natural numbers works.

The enumeration in transfer.py finds 2, 33 and 804 qualifying transitive relations on labelled sets of sizes 2, 3 and 4, respectively. It finds none satisfying the four-variable alternative with the same other requirements. The proof covers all finite sizes. This condition by itself does **not** make Y an injective function. For example, take two copies at each natural-number level and all edges to both copies at the next level. Interpret the substitution in the context of expressing infinity.

This is strong support for the aligner's formula. The two-word phrase still needs its own visual check. It is possible for the author to use the shorter wording.

### A genuine gap nearby

[121.13–16](https://github.com/JUrban/gb1/blob/b2d1714/annotations/align/p121.txt) says *Existenz der ?? in der Zahlentheorie*. The surrounding rows give F(Y), the definition of a function, and Sq from 117. For each x the function takes 0 to x and carries successors to successors. On the natural numbers this forces fₓ(0) = x and fₓ(n+1) = fₓ(n)+1, hence fₓ(n) = x+n. **I predict Addition** as the first word to test. Include *Summe*, *Additionsfunktion*, *Verschiebung* and other readings. Check the deleted line 12 for a previous wording. *Multiplikation* makes a useful foil because its initial value and recurrence differ. The proof identifies the operation more confidently than the German label.

There is another likely gap at 124.03. Compare 122.04–06 with 124.05–08. The predicate letters change from U,V,Y to B,C,A. The two nonempty complementary classes are separated by the order. I would test the sense “B, C bilden einen Schnitt [in] A”, with *Schnitt* on 125.16 as a same-hand comparison. The first passage adds an endpoint property, so the statements as a whole differ.

## 5. Try it on an entire untranscribed argument

[Page 86](https://github.com/JUrban/gb1/blob/b2d1714/edition/pages/p086.md) has no expert transcription. The public edition does supply a valuable reading of its formulas. The top of [87](https://github.com/JUrban/gb1/blob/b2d1714/annotations/align/p087.txt) has twelve shorthand rows in a gap. This is a better transfer challenge than another page already corrected against the reference.

The formula says that a finite transitive irreflexive relation has a maximal element. Its conclusion is a disjunction over rows of a matrix. At least one row must be entirely false. Bernays assumes the opposite. From each row take a true entry. Rename its target as the next index. Each step rules out returning to any previous index. Eventually the last row has nowhere to go. The end of p. 87 tests the statement against ordinary < on the numbers, which has no maximal element. The first infinity example at 120.10–12 is precisely the counterexample condition in a new role.

These are proposed meanings for the signs. Several are already conjectured by the machine. The new constraint is the whole pattern with a reason for each value.

| Row | Expected value or action |
|---|---|
| 86.05 | A₁₃ A₃₂ ⇒ A₁₂ is the direct transitivity instance. Check the overwritten 1. A₂₃ A₃₂ would be a cycle, hence impossible in a strict order and a bad test if only the final truth value is used. |
| 86.14 | Assume the consequent false and the antecedent true. |
| 86.20–22 | Without loss of generality n₁ = 2. A₁₂ true, A₂₁ false. This gives a pair of opposed signs in the same row. |
| 86.23–24 | A₂ₙ₂ true, choose n₂ = 3. A₂₃ and A₃ₙ₃ true. The edition notes a clipped bottom line. Inspect the full photograph P3060509.JPG for A₃₂ and A₃₁, both expected false. |
| 87.03–06 | The first r entries of row r are false. For r < k choose a true Aᵣₛ and rename s to r+1. Aᵣ,ᵣ₊₁ true, Aᵣ₊₁,ᵣ false. |
| 87.07–11 | Aᵣ₊₁,ᵣ₋₁ must be false. If true it would force Aᵣ₊₁,ᵣ true via Aᵣ₋₁,ᵣ. The two bars on 87.08 belong to the first two atoms of 87.09. A *wahr* inside the hypothetical argument can be correct even though the established value is *falsch*. |
| 87.13–15 | Propagate the exclusions backwards. The first r+1 entries of the next row are false, eventually all k entries of row k. Contradiction. |

Use 6.16–17, 7.18 and 88.08 as paired *wahr/falsch* exemplars. Ask an ink reader to partition the short signs **before naming either cluster**. Fit the labels on 86.22, then test on 87 with no changes. Record whether each value was written as an adjective, expressed by negation, assumed temporarily or left implicit. A proof can predict a role without predicting a literal *falsch*. The script order.py checks all 219 strict partial orders on four labelled points and smaller cases.

### Shorter tests in other parts of the manuscript

| Passage | Reason to look | What could defeat the proposal |
|---|---|---|
| 8.03–05, 19 | The reader changed *nullgliedrige* to *eingliedrige*. In the minterm construction a false function selects zero cells. Three variables give eight cells, supporting the aligner's *8 Felder* against *Erstes Feld*. | The insertion in the top right continues across different physical rows. Check what it refers to before deciding. A single term A ∧ ¬A is a different representation. |
| 8.25–26 | All three stages give *distributiven* on 25. Directly below is *disjunktiven*. Use 42.04 and 42.08 as positive controls for *distributiven* and 7.08 or 10.10 for *disjunktiven*. | The preceding equations are De Morgan laws. The exact adjective cannot be deduced from them. Compare the stem after *dis-* without telling the first reader the expected answer. |
| 41.17–22, 42.06–18 | Under the line notes' five-value interpretation both distributive laws fail on six of 125 triples apiece. Removing c leaves zero failures in 64 triples, while II 3 still fails on six. The example A=w, B=a, C=b gives f. III 3 always gives w. The chain reads *zeigt sich* at 42.06. | Verify the two repeated shorthand signs in 41.18 and 22 as a pair. The calculation checks the table and sense. The choice of *zeigt* versus the working *scheitert* still needs the ink. |
| 55.11, 56.19–22, 57.01–04 | Substitute (b,a,d,c) for (a,b,c,d) in the four-point rule on 55.11. The alternatives are Zw(b,a,c) and Zw(c,a,d). The first conflicts with Zw(a,b,c) by reversal and exclusivity. The second is exactly the target. | The distinctness proviso requires c ≠ d, which explains the intermediate argument on 56. Read the negation bar and actual rule label separately. |
| 92.20 | *Duale Beziehung* is supported by 119.21, *Beziehungen zwischen Erfüllbarkeit und Allgemeingültigkeit*. Page 1 has *Bezeichnung* and *Beziehung* on rows 4 and 6. | Both nouns are possible in German. The repeated local forms are more discriminating than general fluency. |

## 6. A practical architecture for the rest of the manuscript

**Keep the cost of the full investigation for where it changes an editorial decision.** The worker reports about 600,000 model tokens for 17 focus rows. The most useful lesson is how much information could be reused across a *family* of occurrences. I would implement this in three passes.

1. **Build a concordance once.** Store raw A1 alternatives, an independent visual reading and references to physical boxes. Keep insertions and cancellations as separate layers. Record formula atoms, variables, quantifiers, arrows, line layout, named authors, definitions, examples and later references. Preserve page and row provenance. For each uncertain passage retrieve both recurring outlines and recurring mathematical relations. Search both directions. Keep a route for unrelated pages and a route for a completely new term.
2. **Reconstruct a small piece of the argument with the disputed span hidden.** Return competing interpretations and a witness that distinguishes them. A witness may be a two-object counterexample, a missing premise, a heading repeated with renamed variables, a gender agreement, or a minimal pair of signs. When two hypotheses describe the same mathematics, stop asking the proof checker and look for the differing mark. Keep an explicit alternative for authorial error. Never score a silently repaired formula as read from the ink.
3. **Spend visual effort on the smallest useful comparison.** Prefer a crop that divides the surviving interpretations or labels a cluster of repeated outlines. Count separate readings of the same pixels by related models as correlated. After anonymous grouping, reveal same-hand exemplars, then candidates in balanced order with “other” and “unreadable”. Finally restore full-page placement. Record visible writing, normalized expansion, inferred mathematical meaning and any proposed emendation in separate fields.

### Two implemented baselines in the kit

* **parallels.py** looks for a sequence of relation atoms with the same argument-use pattern after renaming. It proposes 71 page pairs outside the six spent test pages, keeping one per page pair. It finds 55→57, 117→125, 120→124 and 122→124. The latter is the longest hit, with six atoms. **83.08 is a negative control** for 120.14–15. Its four atoms have the same shape but occur in an expansion of a different logical formula on two individuals. The finder intentionally ignores binding, connectives and some intervening text. It can cross statement boundaries. Check the original formula before trusting a match. The next version should preserve negation, variable binding and implication direction and give extra weight to explicit page references.
* **audit.py** replays the public scores, then groups adjacent changes between matching tokens. On the folds it finds 245 word-containing differences in 191 rows after simplifying punctuation, including 54 spanning multiple tokens on at least one side. **112** have the same change relative to the reference at all three stages. There are other-page matches for the image-side phrase in 113 of the 245 cases. The archive has no full private class-H audit list. Persistence is a different property. Each of these differences needs adjudication. The file preserves the complete row on each side.

For a learned version, use the existing encoder to retrieve candidate **parts** of a sign, including a detached prefix. Train with same-writer examples that share most of their visible strokes. Separate “same stem”, “same prefix”, “same ending” and “cannot distinguish”. Use Faulhaber to learn which changes of shape go with affixes and joins, then recalibrate on Bernays. Withhold whole stem families during validation. An unknown stem should be allowed to form a cluster before it has a name. This is exactly what both unaided readers did with *abundant*. Keep semantic evidence out of the optical likelihood so a proof cannot manufacture its own confirmation.

### A smaller, falsifiable trial

First run the three small qualitative sets in the kit as engineering tests. The examples in this review are already studied. For a fresh trial, select disjoint passage families before reading their labels, including cases with no disagreement detected. Give both arms the same frozen initial reader, gallery, token budget and number of high-resolution views. Compare ordinary page-context review against retrieval plus a prediction of what would distinguish the candidates. Batch unrelated families per reader, keep related occurrences together and keep the two arms' contexts separate. Hide reference text and any alignment comments giving away the answer. Where necessary prepare a formula-only context from images. Build the evaluation lookup from permitted material only. The supplied public indexes are for production discovery and leak reference information if used directly in a blind trial.

For the worker's existing 57 high-confidence substitutions, rejoin adjacent edits first and verify which words were actually rated H. Mix in comparable agreement controls and examples where mathematical sense points away from the ink, including 60.06 for development. Use a specialist to adjudicate masked cuts, with unresolved a legitimate outcome. Score net correct changes, false changes on controls, previously missing spans now verified, unresolved rate, and cost per verified recovery. Count the nine instances of one discovery as a single passage family. Preserve the published error series and add a versioned adjudication layer.

### Where the baseline stands

I reproduced the strict scores by edit distance from the stored answers. The [worker's report](https://github.com/JUrban/gb1/blob/b2d1714/reports/corrector.md) gives the experimental protocol.

| Set | A1 | After text | After image |
|---|---:|---:|---:|
| Folds 0–2, 3,247 tokens | 951 · 29.29% | 630 · 19.40% | 491 · 15.12% |
| Six test pages, 778 tokens | 182 · 23.39% | 104 · 13.37% | 85 · 10.93% |

The easier test pages are now spent. The [eye pilot](https://github.com/JUrban/gb1/blob/b2d1714/notes/NOTEBOOK.md#L3054) is promising even excluding the longhand-heavy p. 4, with 17.2% versus A1's 23.9% ignoring punctuation. On the full eight-page pilot the existing combined pipeline still leads at 9.2% on that convention. The useful new experiment is the incremental value of what the independent eye uniquely sees after both passes. A claim of human-level performance needs fresh readings by humans of actual difficult pages, including the gaps.

**My first three checks would be 40.06 for the fraction, 39.10 with 89.12 for the repeated noun and 121.13 for the predicted heading.** Then try 86–87 as one sustained argument. The key outcome is whether one verified sign helps recover later writing without silently correcting the author.
