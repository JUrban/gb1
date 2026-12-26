# Method

Folder had no first/, lecture/, asked/; steps using them fell away, column 11 is `-` throughout.

Checked: truth tables for every propositional formula and transformation; substitution and detachment for the formal execution; all 256 functions of three arguments for the normal form; exact rational triangles; numerical evidence for the two statements on series. For derivability, `checks/hilbert.py` does condensed detachment with unification, so that "replaceable" and "dispensable" on page 16 are proved, not only found true.

Order: I looked at the page overviews and at the suspect rows before the script was run, so the calculation did not strictly come first; the ledger shows what it requires independently.

The checker fell short: no stroke of incompatibility, no detachment proofs, no bracketing enumeration; written in `checks/`. Single-change search leaves 8 or 9 passing candidates per formula; only the neighbouring steps and the ink choose.

Convention found: where brackets are left out, he lets v bind closer than & (p. 14 r05, p. 15 r08). The checker binds the other way.

Not computed: completeness of any system; whether the single formulas (p. 16 r17, r19) suffice alone; whether Whitehead and Russell's four formulas suffice without the associative one. A next reader should do these.

Text without tokens: p. 14 r11 continues after the colon with A -> (B -> C), some words, A & B -> C.

p. 16 r10.8: no cutting of the word I suspect. p. 16 r21: the row photograph shows only its left part; the rest is on r19.

L31 to L33, L41 and similar test the reading weakly: they pass for any consistent letters. `look*.png` are comparison sheets.

Rerun: `python -I -B checks/run_all.py` (`--ledger` rewrites ledger.tsv).
