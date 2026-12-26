"""Writes ledger.tsv from the lines below; the verdict column is taken from run_all.py."""
import sys, os, subprocess
D=os.path.dirname(os.path.abspath(__file__))
res=dict((l.split("\t")[0],l.rstrip("\n").split("\t")[1:]) for l in subprocess.run([sys.executable,"-I","-B",D+"/run_all.py"],capture_output=True,text=True).stdout.splitlines())
H="holds as read"; X="holds with a change the ink shows"; F="fails on the paper"
L=r"""
L01|21|r02-r04|axiom|the three formulas of S I are identical|((A->B)->C)->(~A->C); ((A->B)->C)->(B->C); (~A->C)->((B->C)->((A->B)->C))|H||
L02|21|r01-r04|provable|S I suffices as starting formulas for -> and ~|S I derives K, S, (~A->~B)->(B->A)|H||completeness of S III itself is the standard theorem, not computed
L03|21|r06-r08|axiom|the three formulas of S II are identical|(A->B)->((B->C)->(A->C)); A->(~A->B); (~A->A)->A|H||
L04|21|r01, r06-r08|provable|S II suffices as starting formulas for -> and ~|S II derives S III|H||
L05|21|r13-r15|axiom|the three formulas of S III are identical|A->(B->A); (A->(B->C))->((A->B)->(A->C)); (~A->~B)->(B->A)|H||
L06|21|r01, r13-r15|provable|S III suffices as starting formulas for -> and ~|S III derives S II|H||with L04: S II and S III are equivalent; L02: S I yields both
L07|21|r17-r19|axiom|the three formulas of the system for -> alone are identical|K; (A->B)->((B->C)->(A->C)); ((A->B)->A)->A|H||third formula as read in L08
L08|21|r19.1|reading|the third formula has to make K and the syllogism sufficient for all identical formulas in ->|does {K, syllogism, X} derive contraction and Peirce's formula? X from a pool of 8 known formulas|X|r19.1: ¤ -> ((A->B)->A)->A; shown 98|a few candidates pass (3 of 8), the ink shows one of them; the pool and most refutations were computed before the ink, the two other fits only confirmed after it
L09|21|r16-r19|provable|the system is one for all identical formulas expressible by -> alone|every identical ->-formula with at most 5 letters derived from the three|H||evidence up to 5 letters; the general theorem is standard
L10|22|r05.1|reading|the third formula of I is a proper implication formula (p. 23 r15) and none of the four depends on the other three (r18)|X in {exchange, A->((A->B)->B), syllogism, Frege, Peirce, A->A}: tables against derivations|X|r05.1: ¤ -> (A->(B->C))->(B->(A->C)); shown 98|a few candidates pass (2 of 6), the ink shows one of them; pool set up before the ink, the independence of the fourth formula from the exchange (4 values) settled after it
L11|22|r03-r06|axiom|the four formulas of I are identical|K; contraction; exchange; (B->C)->((A->B)->(A->C))|H||r02 is the letter A written above a cancelled C in r03, no formula of its own
L12|22|r07-r09|axiom|the formulas of II and III are identical|A&B->A; A&B->B; (A->B)->((A->C)->(A->B&C)); A->AvB; B->AvB; (B->A)->((C->A)->(BvC->A))|H||
L13|22|r10-r12|axiom|the formulas of IV are identical|(A~B)->(A->B); (A~B)->(B->A); (A->B)->((B->A)->(A~C))|X|r12.1: A~C -> A~B; shown 98|T row, so a doubt; one changed letter helps in three ways (A~A, C~C, A~B), only the last introduces ~ and it is what the ink has
L14|22|r13-r15|axiom|the formulas of V, with the alternative of r14, are identical|(A->B)->(~B->~A); (A->~A)->~A; A->~~A; ~~A->A|H||
L15|22|r18-r19|other|each formula of I is independent of the other three|for each a table where the others hold and it fails|H||with the reading of L10
L16|22|r18-r19|other|each formula of II, III, IV is independent of the rest of its group and of the groups before|two-valued tables for the one sign|H||with r12 as in L13
L17|22|r18-r19|other|each formula of V is independent of the rest of V and of I-IV|three-valued tables for -> and ~, extended to &, v, ~|H||first form of r14
L18|22|r18-r20|other|the first and the fourth formula of I are independent of all other formulas of I-V|tables with 3 and 4 values|H||
L19|22|r20-r21|provable|the second formula of I can be proved from the others|contraction from I without it, and V|H||proof: contraposition, ~X->(A->B), then (~X->X)->X with X = A->B; see proofs.md
L20|22|r20|count|there is only one dependence in the whole|number of formulas of I-V derivable from the remaining ones|F||the third formula of I also follows from the first, the fourth and V, and both can be left out together; the ink of r05, r13-r15 is plain and no reading repairs it; a mathematical oversight of the page, not a slip of the pen
L21|22|r14.3-r14.5|equivalence|A->~~A may stand in the place of (A->~A)->~A|each derived from the other with I and the rest of V|H||with the alternative the second formula of I becomes independent (3 values)
L22|23|r15|other|the formulas of I are all proper implication formulas|normal proof of the end formula from the premises, for each of the four|H||
L23|23|r16.1|provable|the formula leading from the premises to one of them is derivable from I|P1->(...->(P_t->P_k)), t and k free|X|r16.1: P_t->P_k -> P_k->P_h; shown 90|T row, so a doubt; true only for k <= t; the repaired form is L24
L24|23|r16.1|provable|the same with the indices of the ink|P1->(P2->...->(P_k->P_h)), h <= k <= 5|H||holds with the repair of L23
L25|23|r18.1|axiom|the formula is got from our rules|instance of A->(B->A)|H||
L26|23|r20-r22|provable|further formulas, with arbitrary ->-formulas as premises, are derivable|formulas with two arbitrary premises derived from I; one that is not proper|H||a sample of 2500; the second kind (r23) stands on a cut-off line and was not checked
L27|24|r02-r04|other|the formulas derivable from I are the least closed range containing all proper implication formulas|every proper formula of a bounded list derived from I|H||with L22 this gives both inclusions, the one up to the bound (7081 formulas)
L28|24|r05-r11|other|II, III, IV make no further formula in -> alone derivable|every ->-formula with at most 5 letters: derived from I or refuted where I-IV hold|H||evidence up to 5 letters
L29|24|r11-r12|other|with V new formulas in -> are added|((A->B)->A)->A derived from I and V, refuted for I-IV|H||
L30|24|r13-r15|provable|I-V derive all identical formulas in ->, &, v, ~, negation|S III and A->(B->A&B) from I-V; II-IV fix the tables|H||the last step is the standard completeness proof; r12 as in L13
L31|24|r16-r17|axiom|the formula of r17 is identical|((A->B)->A)->A|H||
L32|24|r18|other|it is not derivable from I|table of r20-r22|H||
L33|24|r20-r22|table|the equations define -> for w, f, u|five equations, nine entries|H||Goedel's three-valued implication
L34|24|r23, r25|table|A&A=AvA=A, A&f=f, Avw=w|tables of & and v forced by II and III|H||
L35|24|r24.1|reading|the line completes the definition of & and v|equations A&c=v, Avc=v that are true in the forced tables and not in r25|X|r24.1: ¤ -> A&w=Avf=A; shown 98|exactly one candidate (the two equations left); the tables were computed before the ink, the list of equations written out after it
L36|24|r25-r26|table|all formulas derivable from I-IV have the value w|13 formulas in the table|H||
L37|24|r26.8-r26.10|table|~ can be defined so that IV holds|tables of ~ in which IV holds|H||exactly one; the page does not write it out
L38|24|r27.2|table|((u->f)->u)->u=(f->u)->u=w->u=u|each member computed|H||
L39|24|r28.2|other|Av(A->B) likewise is identical but not derivable from I-IV|two-valued; table; derivation from I, III, V|H||
L40|24|r28.3|reading|the line computes a value of Av(A->B) other than w|all nine values of Av(A->B)|X|r28.3: ¤ -> uv(u->f)=uvf=u; shown 98|exactly one candidate (A=u, B=f), computed before the ink
"""
out=[]
for l in L.strip().splitlines():
    i,p,pl,kind,says,claim,st,rep,note=l.split("|")
    r,ink=("-","-")
    if rep: r,ink=rep.split("; shown "); ink="shown "+ink
    v,m=res[i]
    out.append("\t".join([i,p,pl,kind,says,claim,v,r,ink,{"H":H,"X":X,"F":F}[st],"-",(note+"; " if note else "")+"computed: "+m]))
open(D+"/../ledger.tsv","w").write("\n".join(out)+"\n")
bad=[o for o in out if len(o.split("\t"))!=12]; print(len(out),"lines, malformed",len(bad))
