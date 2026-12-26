# Referee report: Löwenheim, pages 98-100

**Verdict: stands.** Certainty 86.

## Statement
The reader proves: if (x)(y)(z)(Eu)(Ev)𝔄 is satisfiable, but in no finite domain, it is satisfiable in the numbers. That is the page's statement (98 r09-r13; 100 r07-r08), with the same calculus (𝔄 without quantifiers, p. 92; no identity).

## Steps
All 15 claims are true and follow; those said to be on the page are there (read in the text, and on the overviews of pp. 98-100).

- **S1.** The dual step keeps the domain, as argued. Unwritten: the two conjuncts it produces must still be joined under one prefix. This is routine in a non-empty domain (J04).
- **S5.** The choice is on the page (98 r18). A choice function on all triples is used; the reader's reduction to dependent choice is a correct change of route.
- **S8, S10.** The page takes u111 = 2, v111 = 3 as an example. The induction in section 3 covers the other cases, so "at least 4" still holds (J03).
- **S11.** 99 r21 looks like *identisch* and differs from *erfüllbar* in r17. The step needs *erfüllbar*.
- **S14.** Not stated on p. 100; rightly marked as supplied.
- **No-choice remark.** It tacitly needs that, with fresh names, each triple uses only numbers already given. This is true (J01). The tree argument is then correct.
- **Principles.** In the transcription, "Auswahl" occurs only at p. 98 and p. 109, as the reader says. I found no further principle used silently.

## One defect, outside the page's statement
Section 1 distinguishes (a) some countable model and (b) a countable part of the given model. Section 3 says that in the finitely satisfiable case "there is nothing to prove". That is true for (a), not for (b): another finite model does not give a part of this one. The example (x)(Ey)R(x,y), used in section 4, is such a case.

It closes at once: run the same naming. If it stops, the named set is closed and, by S9, is a finite part that is a model (J02, J06).

## The reader's programs
All 8 pass. They test finite pieces, as section 6 says.

- **K05** picks each pair so that the matrix holds and then checks the matrix on those pairs. It can fail only through a naming bug. It cannot test "every number" (S12). I count it as the one check testing less than its citation.
- **K07** tests only 2 things enlarged to 5, on a sample.
- **K08** tests solvability of finite stages, not the restriction or limit step.
- **K02, K03** use the prefix (x)(Eu), not the page's prefix.

## My checks (`checks/run_all.py`, J01-J06, all pass)
- J01: the order with fresh names.
- J02: the page's prefix on 3000 random finite correlations. Naming stops exactly at the closed part, one number per thing.
- J03: infinite runs including u = v and u = the first thing.
- J04: the normal-form step with two alternations, every matrix on 2 things.
- J05: fresh-name stages read off a model.
- J06: the finite-part case of (b).

## Reader's verdict word
"Sound with a supplement" is acceptable. The supplements that matter are the word at 99 r21 and the reason for the last step. The choice itself is made on the page; only its principle is unnamed.

I did not verify the pencil word over *Individuenbereich* (98 r10) or the history given from memory; no step depends on them.
