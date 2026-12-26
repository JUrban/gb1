"""Writes ledger.tsv from the lines below and the saved output of run_all.py (checks/output.tsv)."""
import os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = dict(l.rstrip("\n").split("\t")[:2] for l in open(H + "/checks/output.tsv", encoding="utf-8"))
S = "sampled reals, no counterexample; proof in proofs.md"
R19 = r"r19.2, r19.4: M_n' → M_{n'}"
D = [  # id|page|place|kind|assertion|program|repair|ink|status|earlier|note
"L01|14|r01–r02|axiom|Every M is exceeded by some (k).|for all M ex k: (k)-M > 0|-|-|holds as read|-|"+S,
"L02|14|r18–r22|axiom|To every normal set of pairs there is a real M whose pairs (m/n)<M are exactly the set.|5 sets given by rules for (m,n) against bisected M, all n<=60; counter-set with a greatest pair|-|-|holds as read|-|finite range of pairs; the existence of M in general is the completeness itself",
"L03|14|r20–r22|step|The pairs are those with (m/n) smaller than M (strict).|q<M against q<=M at M=(3/2)|-|-|holds as read|-|first r21.4, r21.7, r18.8 (kept): with 'kleiner oder gleich' the set would have a greatest pair",
"L04|14|r14–r15|step|M is hereafter the least number greater than all these (m/n).|for all M'<M ex q: M'<q<M, using 1)-7) together|-|-|holds as read|-|second formalisation of L05; first r15.4, r14.5, r14.8 (kept); r14 before r15, as the first reader says",
"L05|14|r14–r15|step|The same, taken as a consequence of 7) alone.|ordered set a+b*eps: do sqrt2 and sqrt2-eps have the same fractions below them?|-|-|holds as read|-|first formalisation, too narrow: 'hiernach' stands after all seven axioms, and 6) is needed; corrected in L04. No fault on the page",
"L06|14|r23|equivalence|The real M is the normal set itself.|(m/n)<M iff (m,n) in M, with < as proper inclusion of sets of fractions|-|-|holds as read|-|"+S+"; rests on page 13",
"L07|14|r24|other|It is essential that the whole numbers begin with 1.|with 0: M+(0) against axiom 2, (0)X=(1) against axiom 5, pairs with 0|-|-|holds as read|-|first r24.13 (kept) required: with 0 in place of 1 the axioms fail",
"L08|14|r27|count|The axioms run from 1) to 7).|numbers at the line beginnings of pages 13-14 in whole.md|-|-|holds as read|-|counts the text as read",
"L09|14|r27–r29|axiom|1)-7) can stand as an axiom system (here: 1)-5) hold in a sample, 7) is not idle).|identities for a+b*sqrt2; q^2=2 for fractions|-|-|holds as read|-|partial check only; see L44. sqrt2 is irrational by the usual proof, so the positive fractions satisfy 1)-6) and not 7)",
"L10|14|r05–r13|provable|Struck draft: every division of the positive reals has a greatest member below or a least above, found by the pairs below some number of the first class.|{q: ex A in first class, q<A} = {q: q<c}, c in either class|-|-|holds as read|-|struck by the writer; not part of the final text",
"L11|15|r13–r14|equivalence|The introduction by normal sets corresponds to Dedekind's cuts.|normal set = lower class without greatest member|-|-|holds as read|-|"+S,
"L12|15|r15–r18; page 16 r01–r04|step|From here one passes to ascending sequences: every M has a sequence with the three properties.|build q_k with max(q_(k-1), M(1-2^-k)) < q_k < M, test the three conditions|-|-|holds as read|-|first 15 r18.1, 16 r03.5, r04.13 (kept); 11 terms, third condition tested up to M(1-2^-11)",
"L13|16|r01–r04|step|The sequence is a representation of M: it determines M.|{q: ex k q<q_k} = pairs of M; different M separated|-|-|holds as read|-|implied by 'darstellung', not said on the page",
"L14|16|r01.3|reading|The index with the prime is the successor of k.|q_k<q_k' for k'=k+1; for every k' other than k|-|-|holds as read|required|first (kept): if the prime only meant another index the condition could not hold",
"L15|16|r29, r31|step|Conditions on f(k), g(k): increasing, not without bound.|sets below k/(k+1), below k, and a decreasing sequence|-|-|holds as read|-|first r31.4 (kept); example check: without the bound the set is all pairs, no normal set",
"L16|16|r06–r07|step|0 has to be added to the whole numbers.|digits of M=(1/20)|-|-|holds as read|-|-",
"L17|16|r08–r10|step|There is a greatest positive whole a_0 with (a_0)<M, or none.|{a: (a)<M} = {1..a0}|-|-|holds as read|-|"+S,
"L18|16|r10–r12|step|There is exactly one M_1 with (a_0)+M_1=M.|M-(a0)>0; no other sample X solves it|-|-|holds as read|-|first r12.1 (kept); "+S,
"L19|16|r12.4|step|If a_0=0, then M_1=M.|M-0=M where a0=0|-|-|holds as read|-|first r12.4 (kept)",
"L20|16|r13.4|provable|M_1 is at most (1).|M-(a0)<=1|-|-|holds as read|-|"+S,
"L21|16|r13.5|other|(0)+A=A is laid down, not proved.|with (0) a real it contradicts axiom 2; as a rule for a new sign it agrees with the laws|-|-|holds as read|allowed|first r13.5 (kept) and the added word at r13.4+: the calculation agrees with 'festsetzung' (it cannot be a theorem on positive reals); it does not decide the word",
"L22|16|r14–r15|provable|The greatest a_1 with (a_1)<(10)M_1 (or 0) is below 10.|all M1 in (0,1]; a1=0 iff 10M1<=1|-|-|holds as read|-|first r14.7, r14.11, r15.4 (kept); "+S,
"L23|16|r17.1|step|10M_1=(a_1)+M_2 with M_2 at most (1).|exact arithmetic, 0<M2<=1|-|-|holds as read|-|first r17.1 (kept); "+S,
"L24|16|r14–r18|provable|Continuing in this way one obtains a unique sequence of whole numbers.|at each step the a in 0..11 with 0<10R-a<=1|-|-|holds as read|-|first r18.10 (kept); 8 steps; second formalisation of L26",
"L25|16|r19|step|10M_n=(a_n)+next remainder, remainder at most (1), a_n<10.|n=1..8, next remainder = M_(n+1)|-|-|holds as read|-|"+S,
"L26|16|r18–r19|step|The clause of r19 taken alone fixes the sequence.|M_n' a free name with 0<M_n'<=1, tied to M_2 only for n=1; are the digits forced?|"+R19+"|unclear 55|open|-|first formalisation, too narrow: 'auf diese weise' and 'usw.' carry the link M_n' = M_(n+1); corrected in L24. With M_{n'} the clause suffices alone. In the ink the stroke is right of n but at the height of the top of M, higher than the prime of k in r01",
"L27|16|r19.2|reading|The prime makes M_{n'}, the next remainder.|10M_n-(a_n) against M_(n+1), a free name, and (M_n)'|"+R19.replace("r19.2, r19.4","r19.2")+"|unclear 55|open|allowed|first: change. True as M_{n'}; also true as M_n' if that is only a name of the remainder; false only if the prime were the successor of M_n",
"L28|16|r19.4|reading|The prime makes M_{n'}, at most (1).|M_(n+1)<=1|"+R19.replace("r19.2, r19.4","r19.4")+"|unclear 55|open|allowed|first: change. Same value under both writings",
"L29|16|r20–r21|provable|The period 0 is avoided.|cycle of remainders for p/q, q<=40, p<=2q; contrast <= in r14|-|-|holds as read|-|no counterexample among 1640 pairs; proof in proofs.md",
"L30|16|r20–r21|provable|This is the representation by the decimal fraction with period 0 avoided.|value of a0.a1a2... against M|-|-|holds as read|-|rationals exactly (q<=24), irrationals to 8 places with exact remainder",
"L31|16|r21–r24|step|For base 2 the digits are 0 or 1.|10 steps with base 2|-|-|holds as read|-|first r23.7 (kept); "+S,
"L32|16|r24.1|reading|The prime makes M_{n'} also for base 2.|2M_n-(a_n) against M_(n+1), a free name, and (M_n)'|r24.1: M_n' → M_{n'}|unclear 50|open|allowed|first: change. As L27; here the stroke stands higher still, above the top of M",
"L33|16|r24–r25|equivalence|a_n is 0 or 1 according as 2M_n is at most (1) or greater.|(digit=1) iff 2M_n>1, 10 steps|-|-|holds as read|-|first r25.1, r25.3 (kept); "+S,
"L34|16|r21–r25|provable|'Entsprechend': the binary fraction too avoids the period 0.|cycle of remainders base 2, q<=40, p<=2q|-|-|holds as read|-|implied, not said for base 2",
"L35|16|r26.1|step|The start is again (a_0)+M_1=M.|M-(a0)|-|-|holds as read|-|first r26.1 (kept)",
"L36|16|r28–r30|count|A normal set is a function of m, n with values 0, 1 and certain properties.|all 0/1 functions on a 3x3 grid against sets of pairs|-|-|holds as read|-|first r28.10 (kept); finite grid only",
"L37|14|r01.12|reading|M+X=(k), not (k)+X=M.|solvability with the sides exchanged|-|-|holds as read|required|first (kept): the exchanged form fails for large k and would not bound M",
"L38|16|r10.1|reading|(a_0)<M is strict.|a0 with <= at M=(2)|-|-|holds as read|required|first (kept): with <= M_1 would not exist for whole M",
"L39|16|r13.4|reading|M_1 at most (1), not less.|< at whole M|-|-|holds as read|required|first (kept): < fails for M=(1)",
"L40|16|r14.11|reading|(a_1)<(10)M_1 is strict.|<= at M1=(1)|-|-|holds as read|required|first (kept): <= gives a_1=10 against r15; strokes seen, no bar under the sign",
"L41|16|r25.1, r25.3|reading|The equality goes with digit 0.|the pair <, >= at 2M_n=1|-|-|holds as read|required|first (kept): two bars seen under the first sign",
"L42|16|r01.3|reading|The sequence increases.|> in place of <|-|-|holds as read|required|first (kept)",
"L43|16|r20.1–r20.8|other|a_0 can itself be written in the decimal system.|a0 recovered from its numerals|-|-|holds as read|-|-",
"L44|14|r27–r29|other|1)-7) are possible as an independent axiom system.|-|-|-|not checkable|-|needs an infinite model (the normal sets themselves); L09 checks a part",
"L45|14|r29–r30|other|The preceding considerations reduce 1)-7) to the axioms of the theory of magnitudes.|-|-|-|not checkable|-|informal, and rests on pages 9-13",
"L46|14|r29 left|other|Advantage: independence of the way the reals are introduced.|-|-|-|not checkable|-|remark on method; would need categoricity of 1)-7)",
]
with open(H + "/ledger.tsv", "w", encoding="utf-8") as f:
    for x in D:
        c = x.split("|"); assert len(c) == 11, (c[0], len(c))
        c.insert(6, res.get(c[0], "not checkable")); f.write("\t".join(c) + "\n")
