# Method

**How I worked.** Digest, all `proofs.md`, all `method.md` and the account were read whole; of the ledgers every line except the kind "reading" was read in short form, the full line where a result or fault depended on it. The tables were built from `checks/src/` by `checks/make_tables.py`, which tests every ledger reference and every formula column (truth table, or domains up to 3); the account by `checks/make_account.py`, exact replacements only.

**What was computed again.** `checks/run_all.py` prints 39 lines for matters across units (X) and 21 for faults (Y). PASS there means that the matter, or the fault, is as stated. Of 44 faults 40 were computed twice, three rest on the ledger's function which I read, one on argument by hand. The second computations are mostly small domains; X29 uses n16's structure and X33 n16's prover, so these are not independent.

**Not done.** Not every PASS was checked again: for results without a fault the status rests on the unit's proof verdict. Lines of kind "reading" were not reviewed. The boundary between "proved on the page" and "proof supplied by a reader" follows the units and is a judgement where a page only names its steps. Statements of the account that the ledgers merely confirm are not in `corrections.tsv`.

**Folder and brief.** Unit h03 has no ledger, as the note says. The brief speaks of three traps in `tools/logic.py`, the file names four. The brief gives no verdict for "the account is right but can be sharpened". `cross.tsv` has no pair of ledgers with contradictory results: five cases are different readings. `lecture/lecture.md` refers to `revision.tsv` and to unit files that are not here. The digest prints readings' FAIL lines beside faults of the paper; the status column tells them apart.
