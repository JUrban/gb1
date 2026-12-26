Pages 1–4 are prose; the only typed formulas are the quoted dot and plus. I therefore listed every statement with a
calculable content: the analogy of "oder/und" with dot and plus, the passage to predicates, counts of reasons and
volumes, dates, and the first reader's readings of signs and numbers. Words of the first reader that no calculation
touches are not in the ledger.

Checks: truth tables over all values, a complete model check for the syllogism (one-place predicates), a search through
all 16 two-place tables, counting. No formalisation was corrected after a FAIL.

Weak points. L11 and L20 test examples that are not on the pages; they show that the claim has a true instance. L03 and
L14–L17 test only that his dates agree with one another. The single FAIL (L18) is a count in prose, and I knew the first
reader's proposal before I ran it; the evidence for the change is mainly the ink. The number of entries under 3) was
counted by hand and stands in the script as a constant, as do the years and the marks.

The checker was sufficient; `tools/logic.py` has no arithmetic, so the comparison with numbers is plain Python.

A next reader could compute nothing further here. What remains open are words (p. 3 r11.10; p. 4 r15.5, r17.3, r17.4,
r18.4). The second mark "3)" on page 5 should be compared with page 4 r14: the list of reasons may go on there, which
would weaken L18.

Folder: there is no `asked/`, although TASK.md describes it as optional. The brief's fixed proof format does not fit an
introduction. `tools/compare.py` prints a deprecation warning, harmless.
