# Pages 111 and 112: separation from replacement; the superfluous axioms

**Item.** Derive IV 1) (separation, p. 111 r03–r10) from IV 2) (replacement, r11–r15), and check every construction of p. 112 r06–r10 in one common model.

**Outcome.** Separation follows from replacement, already from its repaired form (second members are sets), with I 1), II and III 1)–6). The constructions of p. 112 are derived from the remaining axioms and were also computed in one finite model.

## How it was established

`checks/fol.py`, a small prover I wrote, accepts a line only if finitely many ground instances of its hypotheses and of its negated conclusion contradict each other by truth functions, equality and one-to-one pairing. `checks/theory.py` has the axioms, `checks/derive.py` the lines. Side conditions ("class of pairs", "partial class") are proved, not assumed. As a control of the prover, 1500 random clause sets with a known model were not called contradictory (K01); that is a test, not a proof of its correctness.

The last run of `checks/run_all.py` printed "13 of 13 pass".

Notation: V = domain of the class of 3) = all things; E = the class of 4); Δ = the class of 3); {a} by III 1).

## 1. Separation from replacement (K02, K03, K07)

Let every y η m satisfy y ε a.

1. a\* := dom(E ∩ (V × {a})). Then x η a\* ↔ x ε a.
2. m is a partial class of a\*, so T := a\* − m exists.
3. *m empty:* the set 0 of I 1) has the same elements.
4. *m not empty:* let c η m and R := (Δ ∩ (m × m)) ∪ (T × {c}). R has exactly the pairs (x,x) with x η m, and (x,c) with x ε a and not x η m.
5. The domain of R has exactly the elements of a; each occurs once as first member; the second members lie in m, so they are sets; the range is m.
6. IV 2) gives a set b with y η m ↔ y ε b. This is r09–r10. ∎

* By step 5 the derivation uses only the harmless case of IV 2), not the faulty one (S45).
* IV 1) itself, 7), 8) and choice are not used.
* The set 0 is needed in step 3. Take one set q with q = {q}, pairs as things of their own, all collections as classes: IV 2) with second members sets holds, IV 1) fails for the empty class (K13). That the other axioms not naming 0 hold there is my argument, not computed.
* The page does not say that IV 1) can be spared; this is a reader's result.

## 2. Replacement as worded (K04, K05)

* If pairs are not sets: R = {0} × ({0} × {0}) and the set (0) satisfy the wording of IV 2), and (0,0) would be a set, against the three kinds of things of p. 108.
* If all things are sets, as after supplement 1), the wording follows from the repaired axiom. That {{x},{0,{y}}} determines x and y is derived too.
* The ledger reader found no restricting clause in the ink of r11, r13, r14. Smallest repair: "and all second members are A-things".

## 3. Page 112, r06–r10 (K06, K08–K11)

ρ(R) := converse of the re-bracketed R; it turns ((x,y),z) into ((y,z),x).

| superfluous | construction |
|---|---|
| union (r06–r07) | V − ((V − m) ∩ (V − n)) |
| range (r08) | domain of the converse |
| 7), pairs (y,z) | dom ρ(R) |
| 7), pairs (x,z) | converse of dom ρρ(R) |
| 8), (x,z) η m | R ∩ ρ(converse(m) × V) |
| 8), (y,z) η m | R ∩ ρρ(m × V) |

Used: intersection, remainder, 3), 5), 6) and the demand of r10. Each is derived for arbitrary m, n, R. The page only claims these; the constructions are readers'.

Common model: hereditarily finite sets, pairs coded as on p. 111 r20; 0 and (0), their 4 pairs and 8 triples; V = these 14 things. Computed: union for 4096 pairs of classes of the first six things; range for 16 + 256 classes; 7) for 256 classes of triples; 8) for 4096 pairs (R, m). V is cut off there: a full model of the pair axioms cannot be finite. For the general statement the derivations count, not this model. The class R of section 1 was formed in coded sets as well, for all non-empty m ⊆ a over eight sets (K12).

## What remains open

* By argument only: rendering the German wording as the formulas of `checks/theory.py`; writing the pair as a function (its existence and uniqueness are axioms II, or supplement 1).
* Not examined: whether the demand of r10 follows in turn from 7) and 8). The page claims only the other direction.
* No reading is at stake. I looked only at the overviews of the two pages, not at the single row photographs.

## Table of results

* **R254**: "stated, tested only" → "stated, proof supplied by a reader".
* **R255**: stays "fails as written".
* **R258**: stays "stated, proof supplied by a reader"; now derived by program.
