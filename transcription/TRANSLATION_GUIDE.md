# Translation guide (German → English layer of the edition)

Source: `transcription/de/pNNN.md` — the expert's working transcription of
Paul Bernays, *Mathematische Logik*, lecture manuscript, Göttingen 1929/30
(ETH Hs 973:212), one file per manuscript page (or page range).
Target: `transcription/en/` — a file with the same name.

These are a lecturer's private notes: terse, elliptical, often verbless,
sometimes ungrammatical, and the transcription itself is unfinished.  The
translation must show an English reader **what is written**, not what a
polished lecture would have said.

## Rules
1. **Faithful, not smooth.** Translate fragment as fragment.  Do not add
   verbs, connectives, explanations or mathematical content that is not in the
   German.  Do not repair what looks wrong; if the German seems corrupt or you
   had to choose between readings, add a note `{Tr.: …}` right after the
   passage (short, factual).
2. **Same structure.** Keep every paragraph (blank-line separated) in the same
   order; one English paragraph per German paragraph.
3. **Markup is copied, never invented:**
   * `$…$` formulas: copy character by character, do not translate or fix them,
     keep them at the corresponding place in the sentence;
   * `⟨…⟩` (untranscribed gap): copy; never guess what is missing;
   * `[Wort?]` (doubtful reading): translate inside the brackets and keep the
     question mark → `[word?]`;
   * `~~…~~` (struck out in the manuscript): translate inside, keep the tildes;
   * `[…]` without question mark (editorial supplement): translate inside brackets;
   * `_…_` (underlined): translate inside, keep underscores;
   * `{Ed.: …}` (the transcriber's note, usually already English): copy unchanged.
   * `[Fußnote:]` (the author's own footnote follows; placed at the end of the page): `[Footnote:]`.
4. **Terminology** of the Hilbert school, as in the glossary below.  Where the
   English equivalent is debatable, give the German in parentheses at its first
   occurrence in a file, e.g. "k-numerically identical (k-zählig identisch)".
5. German abbreviations: zB → e.g.; dh → i.e.; bzw → resp.; usw → etc.
   Names stay as written (even if misspelled); add `{Tr.: …}` only if needed.
6. No commentary on the mathematics, no summary, no heading; the file contains
   only the translation.

## Glossary
| German | English |
|---|---|
| Aussage | proposition |
| Aussagenkalkül | propositional calculus |
| Prädikatenkalkül | predicate calculus |
| Funktionenkalkül | functional calculus |
| einstelliger Prädikatenkalkül | monadic (one-place) predicate calculus |
| Individuenbereich | domain of individuals |
| Individuenvariable | individual variable |
| Ding / Gegenstand | thing / object |
| Formel, Grundformel, Ausgangsformel | formula, basic formula, initial formula |
| ableitbar, Ableitung, abgeleitet | derivable, derivation, derived |
| beweisbar, Beweis | provable, proof |
| Schluss, Schlussschema, Schlussweise | inference, inference schema, mode of inference |
| Einsetzung / Ersetzung | substitution / replacement |
| Umbenennung | renaming |
| identische Formel, identisch (wahr) | identical formula, identically (true) |
| k-zählig identisch | k-numerically identical (k-zählig identisch) |
| im Endlichen identisch | identical in the finite |
| allgemeingültig, Allgemeingültigkeit | universally valid, universal validity |
| erfüllbar, Erfüllbarkeit | satisfiable, satisfiability |
| widerspruchsfrei, Widerspruchsfreiheit | consistent, consistency |
| widerspruchsvoll | contradictory |
| Vollständigkeit / Unabhängigkeit | completeness / independence |
| Entscheidungsproblem, entscheidbar | decision problem, decidable |
| deduktionsgleich | deductively equal (deduktionsgleich) |
| Allzeichen / Seinszeichen | universal quantifier (Allzeichen) / existential quantifier (Seinszeichen) |
| gebundene / freie Variable | bound / free variable |
| Wahrheitswert, Wertverlauf | truth value, course of values |
| logische Funktion | logical function |
| Menge, Mengenlehre, Teilmenge | set, set theory, subset |
| Umfang (eines Begriffs) | extension (of a concept) |
| Begriff | concept |
| Satz | theorem (or "sentence"/"proposition" where clearly meant) |
| Vorderglied / Hinterglied | antecedent / consequent |
| Konjunktion, Disjunktion, Negation, Implikation | conjunction, disjunction, negation, implication |
| Normalform, pränexe Normalform | normal form, prenex normal form |
| Stufe (erste, zweite) | order (first, second) |
| Zahlenreihe | number series |
| Anzahl | number (cardinal number) |
| abzählbar | denumerable |
| Axiomensystem | axiom system |
| inhaltlich | contentual |
| finit | finitary |
| Beweistheorie | proof theory |
| Kalkül | calculus |
| Zeichen | sign / symbol |
| Deutung | interpretation |
| Verknüpfung | connective / combination |
