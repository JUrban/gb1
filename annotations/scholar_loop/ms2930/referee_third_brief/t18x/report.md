# Referee's report on R249 (page 107, r15 to r19)

**Verdict: stands, with a gap (C1). I close the gap below.**

## The statement

Page 107 gives definitions only: pairs of numbers ≠ 0, (m,n) < (p,q) for q·m < p·n, equivalence for q·m = p·n, "usw.", and a cut as a set of fractions "mit vier Eigenschaften". The photograph agrees. The item asks for the laws from these definitions, for all numbers.

* Fractions: F1 to F12 are laws of exactly the relations on the page.
* F13 to F16 use a sum and a product that are the reader's.
* Cuts: C1 to C6 concern a list of four properties that the page does not give. `answer.md` says so in both cases.

So the statement proved is the page's in part.

## The steps

**Step 1** holds. That {0} is closed uses that 0 has no element. The recursion theorem as proved in c26 gives the four recursion equations. Induction is used as a rule besides the nine equations; the lecture has it on page 104.

**F1 to F17** hold. The chain in F3 is right. I confirmed F3 to F6 for all numbers by one identity: q(rn − sm) = n(rq − sp) + s(pn − qm).

**C1 does not follow from what it cites.** The text says: equivalent fractions lie below the same fractions by F5, "so use (3)". But (3) gives x ∈ C only from a member of C *above* x, and that such a member exists is property (4), which is not named. Counterexample to the step: C = all fractions below (1,1), together with (1,1) itself. It has (1), (2) and (3), and F5 holds, yet it contains (1,1) and not (2,2). Only (4) fails.
*Closed:* let y ∈ C and x ~ y. By (4) there is z ∈ C with y < z. By F5 x < z. By (3) x ∈ C. The program derives C1 in this way (`resp` uses `k4`). The result rests on C1: it is one of the laws claimed for cuts, and C2 needs it.

**C2** says that no y in D has x ~ y or x < y, without a reason. The second is (3) for D, the first is C1 for D. Without (4) the claim is false: {x < 1} ∪ {(1,1)} and {x < 1} ∪ {(2,2)} have (1) to (3), and neither contains the other. With C1 mended it follows.

**C3** cites F4, F8, F10. These give (3), (4) and (1). Property (2) needs a fraction outside the set, namely the given one, because no fraction lies below itself (F1 with F7). That is not cited; the program supplies it.

**C4 and C5** have no reason in the text and rest on the program. By hand:

* C4: from left to right F4 and F6. Conversely, if (r,s) < (u,v), then (r,s) would be below itself; so F7 gives the claim.
* C5: a member of the union lies in one cut of the family, which gives (3) and (4). (1) holds because the family is not empty, (2) because all its cuts are part of one cut.

**C6** holds; each of the four sets lacks exactly its own property.

## The programs

All 31 checks pass. I read the kernel rule by rule and found no unsound one; the laws behind the normal forms are derived before they are used. The checks K06 to K31 are derivations, not samples. Only 10 of the 26 statements of fractions and cuts are written out a second time and compared (F1–F6, C1, C2, C3, C5); the others I compared by eye with the text, and they agree. K04 is a single constant inequality. I count no check that tests less than claimed.

## My own program

`checks/run_all.py`, 20 checks, all pass, without the first reader's code:

* Z on real sets up to 40; the laws of fractions on small members;
* F3 to F6, F8, F13 to F16 for all numbers, as polynomial identities;
* cuts, four of them irrational, on finite windows;
* the counterexamples to C1, C2 and C3 as cited.

No claimed result failed.
