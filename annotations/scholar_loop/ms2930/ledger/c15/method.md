# Method

`checks/pc.py` reads the formulas of pages 60–62 (and the quantifier formulas of 59) directly from `text.md`, so what is
tested is the text as it stands. It checks derivations line by line: propositional consequence, detachment, instances
of the two initial formulas, both schemata with their condition on a, substitution, renaming, and the formation rule
of page 63 (no doubled binder, no free x). `tools/logic.py` looks for countermodels. Derivability is therefore shown by
derivations; "no countermodel up to n" only accompanies it.

Fell short: `tools/logic.py` has no quantifier rules, no reader for his quantifiers, and no figures 0, 1; `pc.py` supplies
these. The removal of the special role of a and x (62, r13–r20) was run on one sample formula, for ∀ and ∃; it is no
proof for arbitrary formulas. The remark on Π (59) cannot be computed. The unread or doubtful shorthand was not looked at.

No formalisation was corrected after a FAIL. Six claims fail: two causes are repaired by the ink (60 r05, r19), three are
slips on the paper (60 r06, r13–r14; 61 r16). Ink opened: overviews of all four pages; enlarged 60 r05, r13, r14, r17, r19 and 61 r16.
For 60 r06 the finding on record was taken over.

Next: run the general step with page 66 in the same folder; prove it by induction on formulas.

Folder: page 62 r04 holds a placeholder text, not a reading; the derivation needs no formula there. The slip on 60
r13–r14 is known to `lecture/` and `first/` but is not in the doubts at the head of the page.
