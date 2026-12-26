import os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import run_all
h="holds as read"; nc="not checkable"; rows=[]
def a(page,place,kind,says,form,rep="-",ink="-",status=h,dec="-",note="-",res=None):
    n=len(rows)+1; L=f"L{n:02d}"
    if res is None:
        f=run_all.C[n-1]; assert f.__name__==L; res="PASS" if f()[0] else "FAIL"
    rows.append([L,str(page),place,kind,says,form,res,rep,ink,status,dec,note])
c5="arrow formulas K,W,C,B; pair I = E,M; pair II = R,N (checks/deriv.py)"
a(108,"r14–r17","domain","Two systems satisfying the number axioms can be put in one-one correspondence preserving Seq, so the system is essentially unique.","number of Seq-preserving bijections between two chains of n things, n = 1..7","-","-",h,"-","finite initial segments only: exactly one correspondence each; the infinite case needs induction for arbitrary sets (Dedekind) and is not decided by this")
a(108,"r15.11–r16.7","step","If a, a' are corresponding things, Seq(a,b) gives Seq(a',b') and conversely, as worded (only a, a' announced).","for corresponding a, a' and arbitrary b, b': Seq(a,b) iff Seq(a',b')","r15.13: a' → a'; b, b'","not shown 95","fails on the paper","-","slip of the pen: the second pair is not announced; the ink has a comma, a, comma, a-prime and then the article; b, b' are meant to correspond too (see L03)")
a(108,"r15.13","reading","first: the pair b, b' is missing before the article (marked as a slip).","for corresponding a, a' and corresponding b, b': Seq(a,b) iff Seq(a',b')","r15.13: a' → a'; b, b'","not shown 95","fails on the paper","required","first: the calculation confirms the slip; it is not a misreading, so the text stays")
a(109,"r05–r08","step","A monotonically increasing sequence is either bounded by some n or exceeds every n from some place on.","for each n: all r_v < n, or from some place on r_v >= n, exactly one of the two","-","-",h,"-","sequences up to length 5, values up to 4: no exception; the last place decides for finite sequences, so this is evidence only; control: fails without monotony. 'Exceeds n' is the same statement for n+1")
a(109,"r18.1","arithmetic","1/(1-1/p) equals the geometric series 1+1/p+1/p^2+..., factor by factor.","(1-1/p)(1+...+1/p^n) = 1 - 1/p^(n+1), exact fractions")
a(109,"r18–r21","arithmetic","The product of the series is the sum of 1/n (if p_1..p_k were all primes).","product of k finite factors = sum of 1/d over the d composed of p_1..p_k, each d once","-","-",h,"-","uses the false supposition of the page that all n are so composed; without it the sum runs over those n only")
a(109,"r22–r23","arithmetic","The harmonic series, which would have to converge, diverges.","sum of 1/n up to 2^m >= 1 + m/2, m = 1..8; block sums >= 1/2, m = 0..7","-","-",h,"-","bound checked for small m; in general a block has 2^m terms each at least 1/2^(m+1)")
a(109,"r27–r29","arithmetic","The finite product of the factors 1+1/p+...+1/p^n carries the finite version of the proof.","each factor < 2; harmonic sum up to 2^(2^(k+1)) > 2^k, k = 1, 2","-","-",h,"-","the use is on page 60 of whole.md, not on this page; only the factors stand here")
a(110,"r21.9 (struck)","arithmetic","2^16+1 = 65537 is a prime.","2**16+1 == 65537 and trial division up to 256","-","-",h,"-","struck passage")
a(110,"r23–r24 (struck)","arithmetic","There is a prime of the form 2^n+1 greater than 60000.","search n = 1..20","-","-",h,"-","struck passage; in this range n = 16 is the only witness")
a(111,"r12–r14","step","From A→B and B→C one infers A→C.","follows([A->B, B->C], A->C)")
a(111,"r16.1","provable","The principle of this inference is a sentence correct for all propositions.","(A -> B) & (B -> C) -> (A -> C) is a tautology","-","-",h,"-","also decides r17–r18: correct whatever the content")
a(111,"r15–r16","step","The sentence r16 is the formulation of the inference r12–r14.","r16 equivalent to ((r12) & (r13)) -> (r14)")
a(111,"r19–r20","domain","Predicates or relations may stand for the propositions if the things they are applied to are kept fixed as parameters.","open formula with A(x),B(x),C(x), n <= 3; R(x,y),S(x,z),T(x,y), n <= 2; with differing arguments a countermodel","-","-",h,"-","no countermodel up to 3 and 2; it holds in general because it is a substitution in r16; the condition is necessary (countermodel without it)")
a(112,"r04.12","step","From S and S→T one infers T (the one schema needed).","follows([S, S -> T], T)")
a(112,"r06.1, r07.6","equivalence","A&B&...&K→S is replaceable by A→(B→(C→...→(K→S)...)).","equivalence for 1 to 8 premises","-","-",h,"-","general case by repetition of r08–r09")
a(112,"r07.6","count","The brackets of the nested formula close.","3 opened, 4 closed, the rest in the dots on either side","-","-",h,"-","balanced for five or more premises, the omitted brackets standing in the two groups of dots; ink agrees (three closing, dots, one closing)")
a(112,"r08.2, r08.6","equivalence","A&B→S is replaceable by (Ā∨B̄)∨S.","equiv of the two tokens")
a(112,"r08.6, r09.1","equivalence","(Ā∨B̄)∨S is replaceable by Ā∨(B̄∨S).","equiv of the two tokens")
a(112,"r09.1, r09.3","equivalence","Ā∨(B̄∨S) is replaceable by A→(B→S).","equiv of the two tokens")
a(112,"r10","step","All premises can now be detached one after the other.","n detachments by mp() from the nested form to S, n = 1..8")
a(112,"r11–r13","provable","All universally correct formulas can be derived with the schema from finitely many.",c5+": derivation of the deduction-theorem formulas and of Kalmár's lemmas","-","-",h,"-","the derivations are checked line by line; the induction over the formula that turns them into completeness is the usual one, done by hand; stated for arrow and bar, & and v by definition")
a(112,"r14.7–r14.12","provable","Of Russell's five formulas one is dispensable.","associativity derived from r16.1, r17.1, r18.1, r19.1 with A->B for ~A|B","-","-",h,"-","the page does not name the formula; that it is associativity follows, since the other four are listed")
a(112,"r14.11","count","Exactly one is dispensable: the four that remain are needed.","for each of the four a table (3 or 4 values) in which the other three and associativity hold and it fails","-","-",h,"-","tables found by checks/search.py; the page says 'one', this shows no second one goes")
a(112,"r15.6, r15.8","equivalence","A→B may be replaced by Ā∨B and conversely.","equiv of the two tokens")
a(112,"r15","provable","Besides the four formulas the rule of replacing A→B by Ā∨B is needed.","table: arrow and v classical, bar = identity; four formulas and detachment hold, ~A|A fails; with the rule K,W,C,B,E,M are derived","-","-",h,"-","without the rule the system is incomplete, with it complete")
for t,s in (("r16.1","A∨A→A"),("r17.1","A→B∨A"),("r18.1","(A∨B)→(B∨A)")):
    a(112,t,"axiom",f"{s} is one of the axioms.","tautology","-","-",h,"-","'or' binds closer than the arrow" if t=="r17.1" else "-")
a(112,"r19.1","axiom","(B→C)→(A∨B)→(A∨C) is one of the axioms.","as read, successive arrows grouped to the right: tautology","-","-",h,"-","he brackets successive arrows everywhere else on the page, so the grouping is supplied by the checker's convention; see L31, L32")
a(112,"r19.1","reading","first: the outer bracket is missing (slip?); taken the other way, grouped to the left.","((B -> C) -> (A | B)) -> (A | C)","r19.1: (B→C)→(A∨B)→(A∨C) → (B→C)→((A∨B)→(A∨C))","not shown 95","fails on the paper","required","first: grouped to the left it is false for A, C false and B true; the ink has no outer bracket; slip of the pen, the text stays")
a(112,"r19.1","reading","first: with the outer bracket the formula is Russell's.","(B -> C) -> ((A | B) -> (A | C)) is a tautology","r19.1: (B→C)→(A∨B)→(A∨C) → (B→C)→((A∨B)→(A∨C))","not shown 95","fails on the paper","required","first: the only bracketing of the row that holds; also the one used in the derivations L23, L26")
a(112,"r19.3–r19.11","reading","first: & and ∨ can be dispensed with for inference (r19.11 changed).","no & or v in r20–r26; A|B and A&B definable by arrow and bar; completeness as L22","r19.11: arbeiter → entbehren","shown 85","holds with a change the ink shows","allowed","first: the standing word makes no claim that could be computed; the claim made by the first reader's word is true, with the bar; with the arrow alone & is not definable")
a(112,"r20.1, r21.1","axiom","A→(B→A) is one of the axioms.","tautology, the two tokens joined")
for t,s in (("r23.1","(A→(A→B))→(A→B)"),("r24.1","(A→(B→C))→(B→(A→C))"),("r25.1","(B→C)→((A→B)→(A→C))"),("r22.1","A→(Ā→B)"),("r24.2","(Ā→A)→A"),("r25.2","(A→B)→((A→B̄)→Ā)"),("r26.1","double negation: not-not-A → A")):
    a(112,t,"axiom",f"{s} is one of the axioms.","tautology")
a(112,"r24.2, r25.2","reading","first: the sign between the pairs r22/r24 and r25/r26 is 'or alternatively'.","pair II derived from pair I and pair I from pair II, over the four arrow formulas","r24.2+: (absent) → bzw","shown 85","holds with a change the ink shows","allowed","first: the pairs are interchangeable, which is what an alternative requires; stroke, y-shaped sign and curve to r25 are in the ink")
a(112,"r22–r26","provable","The grouping in pairs is the right one: a mixture of one formula from each pair does not replace a pair.","for each of the four mixtures a table with the arrow formulas in which the mixture holds and another of the four fails","-","-",h,"-","not said on the page; a computed control for L42: only the two pairs as he joins them are sufficient")
a(112,"r24.3–r24.6","reading","first: no rule of replaceability is required (r24.3 changed, last word added).","derivations L22, L42 use the listed formulas, substitution and detachment only","r24.3: ? → keine","shown 92","holds with a change the ink shows","allowed","first: true with the arrow as basic sign, against L26 for Russell's system; the opposite sentence would be false")
a(112,"r18–r25","provable","The arrow formulas are those of positive inference.","three-valued table: K,W,C,B hold, ((A->B)->A)->A fails","-","-",h,"-","the lecture account's remark (positive formulas only) is confirmed; the purely positive but not derivable formula needs the bar formulas (derived in deriv.py)")
N=lambda *x,note: a(*x,status=nc,res=nc,note=note)
N(108,"r06–r11","other","That Zermelo's system of things exists is no easier to see than that the number axioms can be satisfied.","-",note="informal")
N(108,"r17–r18","domain","The axioms of magnitudes and of the reals are categorical.","-",note="infinite domain, second-order")
N(108,"r18–r21","domain","Zermelo's axioms have models that are not in one-one correspondence.","-",note="infinite domain")
N(108,"r20–r22","domain","Skolem: Zermelo's axioms have a countable model.","-",note="infinite domain; theorem of 1922, conditional on satisfiability")
N(109,"r09–r12","other","The alternative, general convergence theorems and the division into rational and irrational have no finite sense.","-",note="a statement about method")
N(110,"r14–r18","other","A transfinitely provable assertion could be sharpened to a finitely provable one (framed insertion, text on page 61).","-",note="conjectural and informal; its rows are not in this page's text")
N(112,"r00–r02","other","Truth values and normal forms solve the decision problem for propositional logic.","-",note="rests on page 75; the tables used in this ledger are that method")
N(112,"r24.5","reading","first: open, whether the cross is a preposition or a plus sign.","-",note="first: a word, not a formula; no calculation is sensitive to it")
assert len(run_all.C)==45
with open(os.path.join(R,"ledger.tsv"),"w",encoding="utf-8") as f:
    for r in rows: assert len(r)==12 and all(r) and not any("\t" in x for x in r); f.write("\t".join(r)+"\n")
from collections import Counter; k=Counter(r[6] for r in rows); print(len(rows),k)
