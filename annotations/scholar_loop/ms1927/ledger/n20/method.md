# Method

Checked: all formulas asserted on the four pages. Page 99: every predicate on 0..6, delta computed from its recursion. Page 100: all codes of orders on subsets of 0..3. Pages 101-102: every table for b and every f with values 0, 1 on 0..3 (18432 cases a formula; numbers to 4 or three values for the theorem). Logical steps with tools/logic.py: truth tables, domains up to 3 or 4.

Not checkable: five lines (infinite domains, informal remarks, the removal of free variables from earlier pages, whether delta may be kept as basic).

Two claims fail, both on the paper and clean in the ink: page 102 r12 and the step r18-r21. No calculation asked for a new reading. The only repair listed (page 101 r06.3) is the first reader's; the calculation allows it but does not require it.

Formalisation corrected once: L19 (note there). Two PASS lines state a necessity: L11, L25.

Where the checker falls short: `valid_upto` returns None for "no countermodel" and a structure otherwise, so its result is true when the formula fails; the head of the file should say so. It has no function terms and no quantifiers over functions; those checks are plain Python. Finite tests cannot see the gap at r18-r21 with the recursion equation itself, since the conclusion is true; one has to replace the equation by another relation (L45).

Next: check the full formal derivation of the repaired proof (L47) from the axioms of pages 98, 100, 101, 116, and whether the well-ordering formula also forces f(a,b)=2 iff f(b,a)=3.

Folder: no `asked/`; the numbering of pages 99-102 skips the writer's 105 (page 117). In page 101 the marginal box is split over rows r04, r06, r07, r08, and text.md does not carry the first reader's insertions.
