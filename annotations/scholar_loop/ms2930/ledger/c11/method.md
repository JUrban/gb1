# Method

**Checked.** Page 42 with the table of p. 41; the two derivability claims (V gives II 3), the schema gives III 3)) by formal proofs checked line by line. Lewis: frames of up to 3 worlds. Pages 43, 44: sentences as pairs (set, element), the syllogism as a set operation; the general claims on all 512 systems of three letters and 150 random ones of four, with a general proof in `proofs.md`. Rules and moods: all sets of inhabited kinds of things, which for one-place predicates is a decision, not a sample.

**Not checkable.** Three lines: wordings and a statement of intention.

**Formalisation corrected once.** L32: I first demanded that every changed letter spoil the derivation; the page asserts no such thing.

**Limits.** `logic.py` has no proof checker, no modal logic and no Hertz calculus; these are in `checks/base.py`. The abbreviated names of moods are completed from memory; the vowels agree. Calculation cannot choose between V and IV in p. 42 r02 (L05). The failing lines are the transcription's typesetting (spacing, inference strokes) in three cases, a sign (r22.3) and a word on record (r06.2); none is a mistake of Bernays. The first reader had seen all of them, so the calculation confirms and finds no new repair.

**Next.** On pp. 40 and 41: whether "the formulas I" includes IV; on pp. 47-50 the reduction of the 15 moods with the rules of p. 44 and p. 46.

**Folder.** p. 45 is missing, as announced. `checks/make_ledger.py` rewrites `ledger.tsv`. Once I called the system `python3` on empty input by mistake, instead of the permitted program; it read and wrote nothing.
