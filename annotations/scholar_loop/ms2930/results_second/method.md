# Method

I read the task, the digest, all thirty proofs.md files, the account and, for the lines that matter, the ledgers. I did not read all 1741 ledger lines one by one, nor notation.md.

**Matters across units.** 47 entries, 44 of them with a computation of my own (checks/across.py). For derivations I wrote a small proof checker (checks/kern.py); countermodels, tables and enumerations use tools/logic.py or plain loops. General claims are supported by the argument named in the note.

**Faults.** 53. Each was gone over again in checks/faults.py. For S05 and S51 this is a bracket count of the string the ledger gives, so they are entered as computed once, function read; S19 and S23 were settled by hand. "Computed twice" means that the formula *as the ledger read it* fails twice; the reading of the ink was not repeated.

**Results.** 198, built from checks/results_src.txt; the builder verifies that every ledger line cited exists and that every formula parses and holds in small domains. Six do not: three are given as invalid examples or hold for some domains only (R107, R127, R150), three are definitions (R187, R188, R191). Status "proved on the page" rests on the unit's line-by-line check, which I repeated only in part.

**Not reached.** A second check of every single step; I 1 in the second form of V 2.

**In the folder and the brief.** The unit checks cannot be run here: page texts and some tables they read are missing. TASK.md allows 100 minutes, the message 90. corrections.tsv has no column for a number. Three ledger lines called not checkable are settled by other units.

**To run.** checks/run_all.py takes under a minute; single numbers may be given as arguments. The files are rebuilt by build_results.py, build_tables.py and build_lecture.py.
