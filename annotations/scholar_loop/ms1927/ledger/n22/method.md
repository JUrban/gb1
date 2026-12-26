# Method

`checks/kit.py` adds to `tools/logic.py` what these pages need: successor, delta, addition, function variables, epsilon as an arbitrary choice function, substitution that refuses capture, and unfolding of the quantifiers into epsilon. `checks/claims.py` holds the claims; `run_all.py` prints them; `make_ledger.py` writes `ledger.tsv`.

**Checked exactly:** substitutions, propositional steps, unfoldings, the induction and case steps of page 116 (laws of addition assumed). **Evidence only:** validity in domains up to 3 or 4 things (2 for L73 and L76), numbers up to 12 to 30, random formulas on page 115.

**Not checked (8 lines):** claims about arbitrary proofs, definitions and rules, infinite domains, a reference to Ackermann. `run_all.py` prints only the 72 computed lines.

**What a PASS is worth as a reading.** For most formulas I also counted the variants with one small letter changed that still hold; the count is in the note. Where many hold (L54, L55, L59, L60), the calculation says little about the letters. Changed signs or capitals were tried only at a few places. "Allowed" beside a first-reader "keep" means only that the formula passes; no rival reading was proposed.

**Ink.** I opened the overviews of all five pages, and rows only for the changes, the missing comma and page 117 r07. The words of L46 have one outline for singular and plural; only the count decides. In L14 and L32 the calculation fixes the meaning or the form, not the letters.

**Next reader:** compute the least-number function of page 097 from the theorems of page 116, and the elimination procedure of pages 093-096 on a small proof.

**Folder:** row numbers on page 113 are out of order in `text.md` (r01, r02, r22, r23). No `NOTE.md`, no `asked/`.
