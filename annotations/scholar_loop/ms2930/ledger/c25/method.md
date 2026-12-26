# Method

**Checked.** All formulas of the four pages of which something is said, all formula decisions of the first reader, and the one formula in `asked/` (both proposals agree). Predicate formulas over domains of up to 3 elements (4 for one line); substitutions compared as syntax trees; tautologies outright; sets as hereditarily finite sets; induction over all relations on up to 3 elements with a start element, in place of ε.

**How to read the ledger.** For kind `reading` the result is that of the proposal. Lines whose claim begins "Repair check" (L31, L38, L43, L46, L50) carry the result of the repaired formula; their status says "fails on the paper" because the ink does not show the repair. These five are among the PASS. The three lines without a program (L53–L55) are not printed by `run_all.py`. `checks/make_ledger.py` rewrites `ledger.tsv` from the checks.

**Not checkable.** Consistency = satisfiability, the completeness question, a struck fragment. L29 (nothing infinite so far) is evidence only.

**Where the checker fell short.** The repaired axiom of infinity, and the pair axioms with more than one thing, have no finite models. A joint test of the whole system is therefore impossible with `valid_upto`; I tested the parts. The checker has no terms such as 0 or (a), and no substitution for predicates with arguments; I wrote the latter.

**Next.** Formal derivations of L22–L28 in his own rules (p. 63). The recursion theorem of p. 106 rests on the repaired r12 and r18 of p. 105 and could be computed with them.

**Words.** Single words (102 r19.10, 104 r23.3) are not decided by calculation; I did not look at them again as words.

**Folder.** Row picture 102 r21 is cut; its end is in r20.
