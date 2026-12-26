import subprocess, sys
p='checks/run_all.py'; s=open(p).read()
s=s.replace('return ok(c is not None or True,','assert no != IV1 and no.count("A(x)") == 1\n    return ok(c is not None,')
s=s.replace("got = [a for a in V5 if def1(a)] if False else [a for a in V5","got = [a for a in V5")
s=s.replace('return ok(not bad, f"{len(bad)} of {n}','clause = ivtwo([O, S(O), p], lambda t: isinstance(t, frozenset), False)[1]\n    return ok(not bad, f"with second members restricted to A-things {len(clause)} fail; without, {len(bad)} of {n}')
open(p,'w').write(s)
r=subprocess.run([sys.executable,'-I','-B',p],capture_output=True,text=True,timeout=58)
res={l.split('\t')[0]:l.split('\t')[1:] for l in r.stdout.splitlines()}
if len(res)!=36: print(r.stderr[-800:]); raise SystemExit
H='holds as read'; C='holds with a change the ink shows'; NC='not checkable'
# page, place, kind, asserts, claim, repair, ink, status, earlier, note
L=[
('110','r02','step','The struck demand (class of all A-things) can be spared: it is the domain of the class of axiom 4).','dom{(x,y): x e y} = all sets, over the 16 sets of rank up to 3','-','-',H,'allowed','first: words under the strike read by the first reader; the page gives no reason for striking, this is one'),
('110','r03–r11, r14–r16','axiom','Axioms 2) to 6) and 8) for the classes demand the existence of the classes they name.','-','-','-',NC,'-','infinite domain; true if every collection of sets and pairs is a class; their use is computed in L03, L18-L20'),
('110','r12.7–r13.5','axiom','From a class of ((x,y),z) axiom 7) demands the classes of (x,z) and of (y,z).','all 256 R on 2 things: dom R = {(x,y)}; compare with {(x,z)}, {(y,z)}','-','-',H,'-','the two classes named are the two that 5) does not already give directly'),
('110','r18.8–r19.17','axiom','There is a class of pairs with every A-thing other than 0 exactly once as first member and y e x for each pair (choice).','construct C on the 15 non-empty sets of rank up to 3; look for y e 0','-','-',H,'-','exclusion of 0 necessary; y e x (not x e y) is what makes it choice'),
('110','r05.11','reading','First reader: struck letters after token 11, repeated in r06.','-','-','-',NC,'-','first: no claim is sensitive to it'),
('111','r09–r10','axiom','Separation as formula: a class included in a set is coextensive with a set.','Ex(A(x) & Ay(M(y)->E(y,x))) -> Ex(A(x) & Ay(M(y)<->E(y,x))), M(y) for y eta m; sets of rank up to 3, all 65536 classes','-','-',H,'-','an axiom, no theorem of logic: countermodel exists'),
('111','r03–r05, r09–r10','equivalence','The formula says what the words of r03-r05 say.','words with r05 <-> formula','-','-',H,'-','no countermodel up to 3; r05 has x where r10 has bound y'),
('111','r10.1','reading','The A(x) & written in above the line of r10 is needed.','formula without the inserted A(x) & , with the typing axiom of p.108, -> formula','-','-',H,'-','first: kept; matters for a class without elements only'),
('111','r08','other','Struck beginning of the formula.','-','-','-',NC,'-','incomplete'),
('111','r11–r16','axiom','Replacement: if the domain of a class of pairs is that of a set and each first member occurs once, the range is that of an A-thing b.','all single-valued R from sets with at most 2 of the things 0, (0), pair (0,0); x e b requires A(x) (p.108)','r14.12: Dinge → A-Dinge, or a clause that second members are A-things','not shown 90','fails on the paper','-','omission, not a slip of a sign: r11, r13, r14 looked at, no such clause; harmless once pairs are sets (L11); single-valued condition is there'),
('111','r11–r16, r18–r20','axiom','Replacement with pairs taken as sets (supplement 1).','same as L10 with (x,y) := {{x},{0,{y}}}; and set = at most 2 members to test the single-valued condition','-','-',H,'-','supplement 1 removes the failure of L10'),
('111','r20.4','other','((x),(0,(y))) can serve as the ordered pair of x and y.','{{x},{0,{y}}} one-to-one on 16 x 16 sets','-','-',H,'-','comma inside is the unordered pair, (a) the set with a alone; proof in general in proofs.md'),
('111','r22.1','equivalence','Identity can be defined by A(a) & A(b) and equal elements.','D(a,b) := A(a)&A(b)&Aq(E(q,a)<->E(q,b)); reflexive on A, symmetric, transitive, E(c,a)&D(a,b)->E(c,b)','-','-',H,'-','no countermodel up to 3; for things that are not sets a = a fails, so supplement 1 must come first'),
('112','r01, r04.1','axiom','Replacement on the left of epsilon still has to be demanded.','D(a,b) & E(a,c) -> E(b,c), without premises','-','-',H,'-','PASS means: countermodel found, not derivable'),
('112','r01, r05.1','axiom','Replacement on the left of eta still has to be demanded.','typing, r04, D(a,b), M(a) -> M(b), M(x) for x eta c with c fixed','-','-',H,'-','PASS means: countermodel found, independent of r04'),
('112','r01, r04–r05','step','Only these two are needed: the identity axioms of p.108 follow.','typing, r04, existence of (x) |- A(a)&A(b) -> (D(a,b) <-> Ax(E(a,x)<->E(b,x)))','-','-',H,'-','no countermodel up to 3; proof in proofs.md; the other identity axioms are in L13'),
('112','r02','equivalence','The struck formula is the demand r04 with bound variable.','Ac(D(a,b)&E(a,c)->E(b,c)) <-> (D(a,b)->Ax(E(a,x)->E(b,x)))','-','-',H,'-','no countermodel up to 3; r03 is an abandoned beginning'),
('112','r06–r07','step','The union of m and n can be formed from intersection and remainder.','m u n = V - ((V-m) n (V-n)), all 256 pairs of classes in 4 things','-','-',H,'-','needs a class V containing both; it is the domain of 3); m and n alone do not suffice'),
('112','r08','step','The range need not be demanded.','range R = domain of converse R, 512 relations','-','-',H,'-','-'),
('112','r09–r10','step','7) and 8) can be replaced by the one demand ((x,y),z) to (x,(y,z)).','rot := converse after re-bracketing; 7) dom rot R, conv dom rot rot R; 8) R n rot rot(m x V), R n rot(conv m x V)','-','-',H,'-','all R on 2 things and all m; the identities hold generally, pair by pair'),
('112','r12–r13','axiom','Every non-empty set has an element that has no element in common with it.','all 65535 non-empty sets of rank up to 4','-','-',H,'-','true for hereditarily finite sets'),
('112','r15–r18','other','a is an ordinal if its elements are exactly its transitive proper subsets.','a = {b < a : b transitive} among 65536 sets; the same with b = a admitted','-','-',H,'-','gives 0,1,2,3,4; the word echte is necessary'),
('112','r15–r18','domain','The first definition is right without the axiom of foundation.','all extensional membership relations on 1 to 4 things: definition <-> transitive and strictly ordered by e','-','-',H,'-','no counterexample up to 4; the second definition fails there, hence the condition of r19'),
('112','r19–r20','equivalence','With foundation it suffices that a and each of its elements is transitive.','a and all c e a transitive, among 65536 sets','-','-',H,'-','same five sets as L22; both clauses needed'),
('112','r18.9','reading','First reader: another word in the clause defining vollzaehlig.','-','-','-',NC,'-','first: a word, not a formula; the calculation presupposes elements of c are elements of the set, which favours the proposal'),
('114','r04.1','reading','The formula of p.63 as transcribed.','x)A(x) -> A(a)','r04.1: $x)A(x) \\seq A(a)$ → $(x)A(x) \\seq A(a)$','shown 98',C,'required','first: text as it stands, no formula'),
('114','r04.1','reading','The formula of p.63 with its first bracket.','all x. A(x) -> A(a)','-','-',C,'required','first: the proposal; no countermodel up to 4'),
('114','r05–r06','other','The formula cannot be carried over because a formula variable is not admitted as argument.','-','-','-',NC,'-','a remark on the formation of formulas'),
('114','r07.2, r09.1','reading','The rule as transcribed, its premise untranscribed.','no premise => 𝔄 -> (X)𝔅(X)','r07.2: ⟨…⟩ → haben wir eine Formel $\\mathfrak{A} \\to \\mathfrak{B}(A)$','shown 96',C,'required','first: text as it stands'),
('114','r07.2, r08–r09','reading','From 𝔄 -> 𝔅(A), A only at the argument place, one may set up 𝔄 -> (X)𝔅(X).','validity of premise => validity of conclusion, all 𝔄, 𝔅 with one more variable, X over 2 and 4 values','-','-',C,'required','asked: both readers agree, and so does first; the condition of r08 is necessary, the other direction of the arrow fails'),
('114','r10','step','Converse: from 𝔄 -> (X)𝔅(X) one may take 𝔄 -> 𝔅(A).','as L30, reversed','-','-',H,'-','needs no condition on A, and the page names none'),
('114','r11','step','A corresponding rule holds for the existential sign.','𝔅(A) -> 𝔄 => (EX)𝔅(X) -> 𝔄 and back','-','-',H,'-','the page does not write the rule out; formulation mine'),
('114','r12–r13','provable','(X)𝔄(X) -> (X)𝔄(X) is at hand.','instance of A -> A','-','-',H,'-','-'),
('114','r14','step','r14 is taken from r13.','converse rule L31 with (X)𝔄(X) for 𝔄 and 𝔄 for 𝔅','-','-',H,'-','-'),
('114','r15–r16','step','r16 is taken from r15 in the same way.','r15 instance of A -> A; converse rule for (EX)','-','-',H,'-','-'),
('114','r14.4, r16.1','provable','Both formulas are correct for every 𝔄(X).','all truth functions of X with 2, 4 and 16 values','-','-',H,'-','X with one argument over 1, 2, 4 things'),
]
assert len(L)==36
rows=[]
for i,(pg,pl,k,a,c,rep,ink,st,e,n) in enumerate(L,1):
    rr=[f'L{i:02d}',pg,pl,k,a,c,res[f'L{i:02d}'][0],rep,ink,st,e,n]
    assert len(rr)==12 and all(x and '\t' not in x for x in rr); 
    assert (st==NC)==(rr[6]==NC) and (rr[6]!='FAIL' or st!=H); rows.append('\t'.join(rr))
open('ledger.tsv','w').write('\n'.join(rows)+'\n')
open('page114/changes.tsv','w').write('\n'.join(['\t'.join(x) for x in [
('r04.1','doubt',r'$(x)A(x) \seq A(a)$','98','a small opening bracket stands before the first x, like the one before the x of the argument','L26'),
('r07.2','doubt',r'haben wir eine Formel $\mathfrak{A} \to \mathfrak{B}(A)$','96','after the colon four outlines, then Gothic A, arrow, Gothic B with looped foot, and a Latin A in brackets, as in r10','L29')]])+'\n')
from collections import Counter
v=Counter(x[0] for x in res.values()); print(v, res['L08'], res['L10'])
open('done.txt','w').write(f"claims listed 36, PASS {v['PASS']}, FAIL {v['FAIL']}, not checkable {v['not checkable']}, repairs shown in the ink 2\n")
