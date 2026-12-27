# Referee's report on R002 (unit d02, page 5)

**Verdict: stands.** I found no step that fails to follow and no gap.

## The statement

R002 is an axiom system. The answer says that the four axioms are assumed and leave nothing to prove. That is right. Its wording of 1)-4) agrees with rows r16-r22 of the page as read. I compared with the transcription and looked at the photograph of the whole page; I did not re-read the shorthand sign by sign.

What is proved are the remarks on the form of the axioms (ledger lines L06-L10). They are the page's:

- r23-r24: 1) and 2) each consist of two parts.
- r10-r15: with a basic function, uniqueness is self-evident.
- r19-r22: 4) in two forms. The page only joins them with "oder"; that they are equivalent is the ledger's paraphrase.
- r18: that 3) means "one-to-one" is also the ledger's paraphrase.

The page says "die Eindeutigkeit" without restriction. The answer restricts it to 1) and gives a correct reason (K07).

## The steps

- **K01-K04.** True, and they follow. In K03 and K04, "follows none" is replaced by an arbitrary property Q. That is legitimate: what holds for every Q holds for this one.
- **K05.** Proved for the relation: no two things share a follower. To say it of the operation ' one needs 1), so that ' exists. The answer names 1) as the ground of the sign n', so the premise is available.
- **K06, K07.** Correct.
- **4), by hand.** Each direction uses exactly the half of the assumption it needs. The assumption is not idle: if a predicate has no set, the step from sets to predicates fails (J09).
- **Method.** Only the easy half of Herbrand's theorem is used: if finitely many instances of the denial are unsatisfiable, the denial has no model.

The answer says the search leaves no written derivation. Short ones for the reader:

- *1), 2):* if m has the property and every k with it equals m, then any two with it both equal m. Conversely, take the m that exists; uniqueness makes every k equal to it.
- *3):* if n and k share the follower m and n ≠ k, then 3) with l = m gives m ≠ m. Conversely, if n ≠ k are followed by m and l and m = l, then n and k share a follower, so n = k.

## The programs

`proof/checks/run_all.py` prints 8 of 8. I read the code. The clause form, the Skolem functions, the equality axioms and the search are sound. Congruence is given only for functions of one argument; that can lose proofs, never create false ones. No check tests less than the answer claims.

I also ran the first reader's prover on 400 random sentences (`checks/probe_first_prover.py`). It proved 148; 250 have a countermodel with at most 3 things; none of these was among the proved.

## My own checks

`checks/run_all.py` prints 10 of 10 and uses none of the first reader's code.

- J01, J02, J04 are complete decisions. The claims on 1) and 2) concern one property at quantifier depth 2, and the denial of the claim on 3) needs at most four things. So domains of up to four things decide them for all domains.
- J03, J05-J07: the axioms and the function remark, all relations and functions on 1-4 things.
- J08, J09: the two forms of 4), with separate families of predicates and sets on 2 things, with and without the assumption.
- J10: a structure in which both formulas of K08 are false.

## Small remarks, none touching the verdict

1. R002 also cites L04 (one system of things, one basic connection). The answer passes over it. It is a count, with nothing to prove.
2. The answer says no status need change. The present one is "stated, tested only". For the remarks, "stated, proof supplied by a reader" would now fit better; for the axioms, no entry of the list fits.
3. The item asks for a file `lines.tsv`. There is none among the files I was given.
