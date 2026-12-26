"""writes ledger.tsv: the texts below, the verdicts from run_all.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all as R
H = "holds as read"
A = "1) all n ex! m F(n,m); 2) ex! m all n ~F(n,m); 3) n!=k & F(n,m) & F(k,l) -> m!=l; 4) every set with 1 and with n also n' is everything"
# id: page, place, kind, assertion, given, note, [status, repair, ink]
C = {
"L01": ("004","r08-r14","count","Part I has four points numbered 1 to 4","labels of r08.1, r09.1, r12.1, r13.1 = 1,2,3,4","r11 and r14 are second lines of points 2 and 4"),
"L02": ("004","r20-r32","count","The construction proceeds in several stages, numbered 1 to 6 in the right column","labels of r20.7, r22.1, r24.1, r30.1, r31.1, r32.1 = 1..6","r23.1-3, r27, r29 continue items 2 and 3"),
"L03": ("004","r23-r30","count","The left column lists six theories numbered 1 to 6","labels of r23.4, r23.6, r25.1, r26.1, r28.1, r30.4 = 1..6","that the two lists correspond item by item is not said on the page and is no claim"),
"L04": ("005","r05-r06","count","Number theory needs only one system of things and only one basic connection","signs of 1)-3) = {F}, one sort; n' and 1 are defined by F","4) adds a predicate or set, no new basic relation"),
"L05": ("005","r07","other","The basic connection can be chosen in different ways","a < b iff ex c a+c=b; F(a,b) iff a<b and nothing between; checked on 1..30","one witness, the order of page 8; < from F needs the closure under F, not a first-order definition"),
"L06": ("005","r23-r24","equivalence","Axiom 1) consists of an existence and a uniqueness assertion",R.AX1X+" <-> "+R.AX1,"no countermodel up to 3; also valid by logic"),
"L07": ("005","r23-r24","equivalence","Axiom 2) consists of an existence and a uniqueness assertion",R.AX2X+" <-> "+R.AX2,"no countermodel up to 3; also valid by logic"),
"L08": ("005","r18","equivalence","Axiom 3) as worded says that the operation ' is one-to-one",R.AX3+" <-> all n k m. (F(n,m) & F(k,m) -> n = k)","no countermodel up to 3; the words of r18 are in good order"),
"L09": ("005","r19-r22","equivalence","The form of 4) with sets ('oder') is the same principle as the form with predicates","P(1) & all n (P(n) -> P of every follower) -> all x P(x), over all P; against the same over all subsets","trivial in finite domains, where every subset is a predicate; the open question which predicates are admitted is not reached by the program"),
"L10": ("005","r10-r15","provable","If a basic function is taken instead of the relation, uniqueness is self-evident","graph of any total function satisfies "+R.AX1U,"true of the uniqueness in 1) only; the uniqueness in 2) is not self-evident for a function, so the boxed remark must refer to 1)"),
"L11": ("005","r27-r28","provable","With 1 introduced as an individual that follows no number, 4) proves that it is the only such number","all n ~F(n,1), 4) => "+R.AX2U,"no countermodel up to 3 (relations) and 5 (functions); proof in proofs.md; 1) and 3) are not needed"),
"L12": ("005","r28","step","The induction step of the proof the text leaves out","P(x) := x=1 or ex n F(n,x); P(n) & F(n,m) -> P(m)","the proof is the first reader's, not the page's"),
"L13": ("006","r00","domain","The meaning of 1) is evident: without it the numbers need not form one unending series","1..k without a follower of k; and followers 2n, 2n+1 for every n; truth of "+A,"the page gives no example; both halves of 1) are independent"),
"L14": ("006","r00-r02","domain","Without 2) there need be only one number, which follows itself","{1}, 1'=1: 1),3),4) true, 2) false",""),
"L15": ("006","r02","domain","Without 2) also a cycle 1 2 is possible","{1,2}, 1'=2, 2'=1: 1),3),4) true, 2) false",""),
"L16": ("006","r03-r04","domain","Without 3) only two numbers are needed, 2 being followed by 2","{1,2}, 1'=2, 2'=2: 1),2),4) true, 3) false; no such structure with one element","'nur zwei' is exact: two is the least number"),
"L17": ("006","r04","domain","Without 3) also the cyclic 1 2 3 2 3 ... is possible","{1,2,3}, 1'=2, 2'=3, 3'=2: 1),2),4) true, 3) false",""),
"L18": ("006","r07-r09","provable","3) yields the unique inverse of the function n'","all n k (n!=k -> n'!=k') <-> every value of ' has exactly one argument","no countermodel up to 5; the inverse is defined on the followers only, 1 has none"),
"L19": ("006","r05-r11","domain","Without 4) the scheme ... -1', 0', 1' ..., 1, 2, 3 ... is possible","domain = copy of the integers + 1,2,3..; ' = next in the same part; 1),2),3) true, 4) false for the unprimed","window of 60, the rule is uniform, so this is a proof; a second copy of 1,2,3.. would violate 2), as the first reader says"),
"L20": ("006","r05-r11","domain","The example for 4) is infinite, unlike those for 2) and 3)","no function on 1..5 elements satisfies 1),2),3)","not said by the page; general reason: a one-to-one function on a finite set is onto"),
"L21": ("006","r12-r13","provable","The possibility of recursive definition follows from complete induction and 3)","1) (function), 3), 4) => for each c, g exactly one f with f(1)=c, f(n')=g(f(n))","first formalisation, only what r12 names; fault of it: 2) left out, which is in force on page 5. The ink has only the two small signs und, aus and then 3); no slip of the pen but an unmentioned premise. Corrected version: L22","fails on the paper","r12.12: 3) -> 2) and 3)","not shown 97"),
"L22": ("006","r12-r13","provable","The same with all four axioms in force","exactly one f on every initial segment 1..N, N<=6, all c and g on three values","corrected formalisation of L21; evidence on segments, no countermodel up to 6; full proof in proofs.md"),
"L23": ("006","r13-r14","arithmetic","a+1 = a', a+n' = (a+n)' define a+b","value computed by the two clauses = a+n for a,n < 40",""),
"L24": ("006","r15-r20","provable","a+n is defined for every n","in each finite model of 1),4): for each a exactly one f with f(1)=a', f(n')=f(n)'","for the example a+b neither 2) nor 3) is needed (all 15 structures up to 5; proof in proofs.md)"),
"L25": ("006","r17-r18","step","By 3), k determines the number m uniquely","k=m' and k=x' -> x=m, from 3)","no countermodel up to 5; 3) is really used: false from 1),2),4)"),
"L26": ("006","r18-r20","step","So the condition gives for a+k uniquely the value (a+m)'","the set of (a+n)' over all n with n'=k is {(a+m)'}, given 3), for every table of values a+n","no countermodel up to 4"),
"L27": ("006","r16-r20","step","The two clauses never apply to the same number (silent premise)","k=m' -> k!=1","not said by the page; needs 2). For the sum itself the overlap would do no harm (L24)"),
"L28": ("006","r20","provable","Conversely, if every recursion defines a unique function, 3) follows","3) false => f(1)=1, f(n')=n has no solution","no counterexample up to 5; proof in proofs.md; the step here depends on n, not only on the last value"),
"L29": ("006","r21","arithmetic","a.1 = a, a.n' = a.n+a define the product","value computed by the two clauses = a*n below 30; exactly one product in each finite model of 1),4) up to 5",""),
"L30": ("006","r22-r23","provable","The associative laws are derived by induction","a+(b+c)=(a+b)+c and a(bc)=(ab)c, induction on c, from r14, r21","real proofs, found by congruence closure; order and variables of page 7"),
"L31": ("006","r22-r23","provable","The commutative laws are derived by induction","1+a=a+1 (a), a+b=b+a (a), 1a=a1 (a), a'b=ab+b (b), ab=ba (a)","as L30"),
"L32": ("006","r22-r23","provable","The distributive law is derived by induction","a(b+c)=ab+ac, induction on c; then (b+c)a=ba+ca","as L30"),
"L33": ("006","r22","provable","For the laws only induction is needed, beyond the definitions","the laws in all finite models of 1),4) up to 5","agrees with r22, which names induction alone; the prover refuses two false laws"),
"L52": ("005","r03-r04","other","The axioms of geometry usually start from several kinds of things","-","a statement about usage in another subject"),
"L53": ("006","r12-r20","provable","In the full infinite series every recursion has exactly one solution","-","needs an infinite domain; segments in L22, proof in proofs.md"),
}
RD = [("L34","005","r16.17","n' is the name of the follower of n"),("L35","005","r19.22","in 4) the predicate passes from n to n'"),("L36","005","r21.18","in 4) the set contains with n also n'"),
("L37","005","r28.6","the uniqueness of 1 is proved with axiom 4)"),("L38","006","r02.18","the cycle consists of 1 and 2"),("L39","006","r11.1","all members of the first part carry a prime"),
("L40","006","r12.12","the axiom named beside induction is 3)"),("L41","006","r14.5","left side a+n'"),("L42","006","r14.7","right side (a+n)'"),("L43","006","r17.3","a+m is taken as defined"),
("L44","006","r17.12","k is m'"),("L45","006","r18.4","m is determined through axiom 3)"),("L46","006","r19.1","general clause for a+n'"),("L47","006","r19.3","general clause with value (a+n)'"),
("L48","006","r19.7","the value determined is that of a+k"),("L49","006","r20.2","the value is (a+m)'"),("L50","006","r21.10","left side a.n'"),("L51","006","r21.12","right side a.n+a")]
run = {f.__name__: f() for f in R.CLAIMS}
rows = []
for k, v in C.items():
    st, rp, ink = v[6:9] if len(v) > 6 else (H, "-", "-")
    vd = run[k][0] if k in run else "not checkable"
    if k not in run: st = "not checkable"
    assert (vd == "FAIL") == (st == "fails on the paper"), k
    rows.append([k, v[0], v[1], v[2], v[3], v[4], vd, rp, ink, st, "-", v[5] or "-"])
for k, pg, pl, what in RD:
    vd, w = run[k]; assert vd == "PASS"
    rows.append([k, pg, pl, "reading", "Kept by the first reader: " + what, w.split("; ")[0] + "; rival readings: " + w.split("rivals: ")[1],
                 vd, "-", "-", H, "allowed" if " passes" in w.split("rivals: ")[1] else "required",
                 "first: kept, not changed; rivals chosen by me" + ("; 1),2),4) taken as in force, see L21 for 3) and 4) alone" if k == "L40" else "")])
rows.sort(key=lambda r: r[0])
for r in rows: assert len(r) == 12 and all(c and "\t" not in c and "\n" not in c for c in r), r
open(os.path.join(R.ROOT, "ledger.tsv"), "w", encoding="utf-8").write("".join("\t".join(r) + "\n" for r in rows))
import collections; print(len(rows), collections.Counter(r[6] for r in rows), collections.Counter(r[10] for r in rows))
