# Referee report: group III and the consistency of I-IV

**Verdict: stands, with a gap (at S13). Certainty 75.**

## Statement
Pages 109 r24-r30 and 110 r03-r19 postulate classes. They neither prove their existence nor claim consistency, and the reader says exactly this. What is proved (S8-S16) is supplied material on the results reader's question, so it is the page's statement only in part. "Stated without proof" is the right word, and "R253: stated, tested only" matches the neighbouring lines R251 and R254.

## Steps
- S1-S7: on the rows named. I looked at the overviews of 110 and 111; the range in IV 2) has no A-clause on the page.
- S8, S9: correct. The premise of IV 2) holds for {0}x({0}x{0}) over (0), so the range puts z into a set, and 108 r22 gives A(z). With 109 r17 (B(z)) and disjointness this is a contradiction.
- S10: 102 r16 says it; the "=" is marked doubtful and cannot be checked against ink. It is the only step entered as from the lecture.
- S11, S12: correct.
- **S13: the gap.** (a) The induction needs a=b & a eta M -> b eta M for the atom "x eta M" unless "=" is logical identity. Group III and the identity laws of 109 do not give it. Page 112 r05 demands it, and the reader does not name it (J04). (b) "With IV this yields separation and replacement" needs parameters to be fixed, and no step does this. For set parameters it closes: treat the parameter as a further variable, intersect with V^n x {a} by III 1), 6), 2), and take the domain. III 1) gives {b} only for A-things. A B-parameter built from no A-things, such as q=(q,q), which II allows, has no unit class (J03), so "x = q" with q fixed yields no class. (c) The alternative "B is the complement of A" contradicts S8 for I-IV as worded; it is usable only with the clause or with disjoint sorts. There, replacement also needs its values restricted to A-things. (d) P(n,n) must be cut down to n-tuples; the program does this, the text does not say it.
- S14: correct by hand.
- S15: correct. Passing from "ZF consistent" to a model uses the completeness theorem, not named (or phrase it as an interpretation).
- S16: the conclusion holds after the repair in (b) with set parameters and set values, plus (a). As argued it leans on the incomplete S13.

## Programs
All twelve of the reader's checks pass. K01-K05 test what they print; K05 has no parameters and no predicates A or B, and its M is compared under real equality. Two test less than they suggest. K06 builds one set-theoretic R and never computes the use of IV 2). K11's "pair lies in no set" is true by the definition of its membership function, and its part and image tests only round-trip the coding. K12's "(0,0) lies in a set" is automatic.

## My checks (checks/run_all.py, 4, all pass)
J01: composition and converse, exhaustive on two things. J02: the S8 instance. J03: a swap of two self-pairs, so {q} is not reachable (tried on a sample of classes, not a proof for all). J04: the missing eta law.

## Other rows and first view
Apart from S10, the rows the answer cites (81 r20, 89 r02-r12, 92 r09-r10, 103 r20, 104 r01-r08, 112 r06-r10) say what is taken; triples and complement are at 92 r10, not on 89. The answer keeps the view of first.md and adds consistency = satisfiability and the purpose of the class theorem; the cited rows carry this. I did not check the historical attributions from memory, and I did not look at the photographs of pages 108, 109 or 112.
