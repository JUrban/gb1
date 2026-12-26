"""Writes ledger.tsv from the descriptions below and the verdicts of claims.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import R
H="holds as read"; N="not checkable"; F="fails on the paper"
K="refused = there is a Kripke countermodel; that model is our stand-in for the finite standpoint, not the page's"
# n: page place kind assertion formal repair ink status earlier note
T={
1:("062","r05–r06","equivalence","That all numbers from 1 to 100 have the property means that 1 has it and 2 has it and so on to 100.","all i in 1..100. E(i)  <->  E(1) & ... & E(100)","-","-",H,"-","Decided for all properties, since the truth depends only on how many numbers have E; close to a definition"),
2:("062","r07–r08","equivalence","That one of these numbers has the property E means that 1 or 2 or ... or 100 has it.","ex i in 1..100. E(i)  <->  E(1) | ... | E(100)","-","-",H,"-","As L01"),
3:("062","r09–r10","provable","Either a property holds of all the numbers or there is one of which it does not hold.","(all i. E(i)) xor (ex i. ~E(i)), i in 1..100","-","-",H,"-","Checked as an exclusive alternative (entweder ... oder); needs each E(i) decided, see L35"),
4:("062","r10–r11","provable","Either there is a number with the property E or all numbers have the opposite property.","(ex i. E(i)) xor (all i. ~E(i)), i in 1..100","-","-",H,"-","As L03; r11.4 with the sense 'opposite' is what the law needs"),
5:("062","r02–r03","domain","Over a finite totality the two kinds of judgement mean the same on the finite as on the transfinite standpoint.","both alternatives and both negation laws: classically, and in Kripke models with one fixed finite domain and P decidable","-","-",H,"-","Evidence up to 3 worlds and 3 things; proof by the finite conjunction in proofs.md"),
6:("062","r16–r18","step","Struck: from the existence of a thing with E one may infer that E is not impossible.","(ex x. P(x)) -> ~~(ex x. P(x))","-","-",H,"-","Struck text; impossibility taken as negation of the existential statement; law without excluded middle"),
7:("062","r18","step","Struck: from the impossibility of E one may infer that no thing with E exists.","~(ex x. P(x)) -> ~(ex x. P(x))","-","-",H,"-","Struck text; becomes a tautology when impossibility is taken as in L06, so the check says little"),
8:("062","r19–r20","step","Struck: from general validity one may infer that no thing with the property not-E exists.","(all x. P(x)) -> ~(ex x. ~P(x))","-","-",H,"-","Struck text; law without excluded middle"),
9:("063","r03.4","arithmetic","2 < 3 is a finding.","2 < 3 with numerals as rows of strokes, < as proper beginning","-","-",H,"-","-"),
10:("063","r05–r06","arithmetic","If a is a numeral then a < 2a.","a < 2a for the numerals a = 1..400","-","-",H,"-","Holds for all numerals because they begin with 1; with 0 it would fail. 2a got by putting a for each stroke"),
11:("063","r07","other","The negation of a finding has a clear sense at once.","for numerals a, b exactly one of a < b, a = b, b < a","-","-",H,"-","Only decidability is checked, on numerals up to 120"),
12:("063","r10","arithmetic","Struck: if a < b then a < b + 1.","a < b -> a < b+1 for a, b = 1..120","-","-",H,"-","Struck text"),
13:("063","r16.1","provable","In the surveyable case not-all implies there is one not.","~(all x. P(x)) -> (ex x. ~P(x))","-","-",H,"allowed","Bar over the quantifier read as negation of the whole; the first reader kept the reading"),
14:("063","r18.1","provable","In the surveyable case there-is-none implies all not.","~(ex x. P(x)) -> (all x. ~P(x))","-","-",H,"allowed","Holds also over infinite domains without excluded middle; only L13 is lost there"),
15:("063","r16.2–r16.4","provable","Both implications also hold conversely.","(ex x. ~P(x)) -> ~(all x. P(x)); (all x. ~P(x)) -> ~(ex x. P(x))","-","-",H,"-","Both converses hold also without excluded middle"),
16:("063","r16.1, r18.1","reading","The four bars stand where the first reader confirmed them.","all 16 placings of the bars in each formula, tested as equivalences","-","-",H,"required","first: the pattern read is one of 4 of 16 that are laws; the ink has these bars, separate over (x), (Ex) and P"),
17:("063","r28, page 064 r01","step","From the denial of the general judgement one may not infer that there is a counterexample.","~(all x. P(x)) -> (ex x. ~P(x)) is refused, domain not fixed, P decidable","-","-",H,"-",K+". 'nicht' and 'noch nicht' (first) both agree with it"),
18:("063","r23.5–r25.4","reading","The unread sign in r23 is the property with its argument, parallel to the relation with two arguments in r25.","brackets of the parenthesis r23–r25; E(a) one place, B(a,b) two places","-","-",H,"allowed","first: its reading is plain in the ink; no calculation depends on it, only the closing of the brackets does"),
19:("063","r15.1","reading","The sign in front of the two formulas is a label.","-","-","-",N,"-","first: German capital or small a; a label enters no calculation; the ink shows a corrected letter in brackets"),
20:("064","r09–r11","equivalence","The opposite of the general statement may be defined as the statement that there is a counterexample.","(ex x. ~P(x)) <-> ~(all x. P(x)) classically; -> alone without excluded middle","-","-",H,"-","The stipulated opposite is stronger than the denial"),
21:("064","r11–r12","other","With this definition one may not presuppose that the two sentences are related as contradictories.","~(A & B) holds and A | B is refused, for A = all x. P(x), B = ex x. ~P(x), P decidable","-","-",H,"-",K+". They exclude each other; what fails is that one of them must hold"),
22:("063","r20–r28","other","To deny a general judgement would mean that a theorem cannot be set up, which is no precise mathematical statement.","-","-","-",N,"-","Informal: speaks of what can be established"),
23:("064","r15–r21","other","An existential statement over an infinite domain only alludes to a known example, as with the continuous nowhere differentiable function.","-","-","-",N,"-","Informal; the example needs analysis"),
24:("065","r05–r06","equivalence","The negation of the existential statement may be defined as the hypothetical judgement that not-P holds of every presented thing.","~(ex x. P(x)) <-> (all x. ~P(x))","-","-",H,"-","Holds in both directions without excluded middle, unlike the definition of L20"),
25:("065","r07–r09","other","The two sentences may again not be expected to be related as contradictories.","~(A & B) holds and A | B is refused, for A = ex x. P(x), B = all x. ~P(x), P decidable","-","-",H,"-",K),
26:("065","r10–r11","step","With the stipulated negation of the general statement its excluded middle cannot be inferred.","~(all x. P(x)) | (all x. P(x)) is refused, with ordinary and with stipulated negation; classically valid","-","-",H,"allowed",K),
27:("065","r12–r14","step","With the stipulated negation of the existential statement its excluded middle cannot be inferred.","~(ex x. P(x)) | (ex x. P(x)) is refused, with ordinary and with stipulated negation; classically valid","-","-",H,"allowed",K),
28:("065","r15","step","'That means': if excluded middle fails, the law of double negation fails too.","for each Heyting algebra: (all a: a | ~a = 1) iff (all a: ~~a <= a)","-","-",H,"-","The two are compared as general laws, with ordinary negation; the struck parenthesis r19–r20 states this link. First reader called r15 a conflict: as a remark on the laws it is right. For a single sentence the link fails in one direction"),
29:("065","r15","provable","The law of double negation no longer holds for the negations just stipulated.","~~F -> F, negations of quantified sentences replaced by the stipulated opposites, is refused for F = all x. P(x), ex x. P(x); P decidable","r15.12–13: doppelten verneinung → ausgeschlossenen dritten","not shown, 92",F,"-","The stipulated double negations return to F at once. Ink: 'doppelten' and 'verneinung' as in the struck r20, not the outline of r17. Not a misreading: either left from the struck formulas or meant as in L28"),
30:("065","r11, struck part","provable","Struck: double negation of the general statement cannot be inferred.","~~(all x. P(x)) -> (all x. P(x)) is refused, P decidable, ordinary negation","-","-",F,"allowed","first read the struck formula with two bars; the ink agrees. The writer struck it: for decidable P it can be inferred; only for arbitrary P is it refused. Not a slip in the valid text"),
31:("065","r14, struck part","provable","Struck: double negation of the existential statement cannot be inferred.","~~(ex x. P(x)) -> (ex x. P(x)) is refused, P decidable, ordinary negation","-","-",H,"allowed","first read the struck formula with two bars; the ink agrees. "+K),
32:("065","r16–r17","other","It is somewhat misleading to say that excluded middle does not hold for infinite totalities.","A | ~A is refused, but ~~(A | ~A) holds, for the general and for the existential statement","-","-",H,"-","Checked: it is not inferable, yet no instance is refutable. Whether that is his reason for 'misleading' is not on the page"),
33:("065","r19–r20","equivalence","Struck: given the law of contradiction, excluded middle and double negation are equivalent.","all Heyting algebras of orders up to 4 points; and with not-a as a -> F, F arbitrary","-","-",H,"-","Struck text. The condition is needed: without contradiction-implies-anything the step from excluded middle to double negation fails"),
34:("062–065","r00 of each; 065 r18","count","The writer's page numbers run on and the arrow leads to the next page.","61, 62, 63, 64 = folder number - 1; 65 = 64 + 1","-","-",H,"-","-"),
35:("062","r09–r11","other","Tacit: the alternatives need that each number is decided as to E.","(all x. P(x)) | (ex x. ~P(x)) is refused over one fixed finite domain if P is not decidable","-","-",H,"-","Not said on the page; confirms the proviso the first reader supplied"),
36:("062","r12–r15","other","The interpretation as conjunction and disjunction is kept transfinitely and is impossible finitely, since the numbers are no finished totality.","-","-","-",N,"-","Informal, infinite domain"),
37:("064","r02–r08","other","A finding corresponds to an experimental fact, a hypothetical sentence to a law of nature; also page 065 r00–r04.","-","-","-",N,"-","Informal comparison"),
}
out=[];c={"PASS":0,"FAIL":0,N:0}
for n in sorted(T,key=lambda n:(T[n][0],n)):
    p,pl,k,a,f,rep,ink,st,e,note=T[n]; v=("PASS" if R[n]()[0] else "FAIL") if n in R else N
    assert (v=="PASS")==(st==H) and (v==N)==(st==N),n
    row=[f"L{n:02d}",p,pl,k,a,f,v,rep,ink,st,e,note]; assert not any("\t" in x for x in row) and len(row)==12
    out.append("\t".join(row)); c[v]+=1
assert set(R)<=set(T)
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
open(os.path.join(root,"ledger.tsv"),"w").write("\n".join(out)+"\n"); print(len(T),c)
