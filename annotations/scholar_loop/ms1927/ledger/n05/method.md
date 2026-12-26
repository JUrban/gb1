# Method

The pages hold hardly any formulas; the claims are in words. I turned the definitions (chain, equinumerous, 0-, 1-, next,
F, Phi, finite) into programs that try all maps, relations and predicates on small domains, and tested each step there.
F and Phi were computed from his definitions, not put in. Where a claim passed, I also tested near misses (letters exchanged, a
premise dropped), so that a PASS says something about the reading: the order of letters in F and Phi, "predicate of m",
the chain of m, the corrected y on p. 36 are all required.

Not checkable: the two theorems as wholes (infinite domain, informal totality), two informal premises about thoughts, two
announcements. Theorem 1 has no finite model; I tested its steps on partial one-one maps, which suffices because they do
not use that the map is defined everywhere. For infinite numbers I used a symbolic number w with w less one = w.

Where the checker fell short: `tools/logic.py` has no quantifiers over predicates and no functions, so most checks are
plain Python in `checks/claims.py`. `checks/make_ledger.py` writes `ledger.tsv` from the run (6 seconds).

Ink looked at: p. 34 r12-r19, p. 37 r00-r03, and the overviews of pp. 34, 36, 37. Rows of passing claims were not re-read.

A next reader should compute: a formal derivation (not small models) of the theorem on p. 37 r12-r13, and the
argument of pp. 39-40 together with p. 38 r15-r20.

In the folder: no `asked/` and no `NOTE.md` (allowed by the brief). Nearly all lines of `first/*/changes.tsv` are `keep`; only one
true change concerns a formula token (p. 37 r02.2), so the kind `reading` is nearly empty. The word changes (cases,
"liefert", "selbe") are not sensitive to calculation.
