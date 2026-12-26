"""Writes ledger.tsv from the claims below and the results of run_all.py.  Run in the folder."""
import subprocess, sys
res = {}
for l in subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], capture_output=True, text=True).stdout.splitlines():
    a, b, c = l.split("\t"); res[a] = (b, c)
# id | page | place | kind | assertion | as given | earlier decision | note
R = r"""
L01|066|r14.14-r15.13|provable|To every number n there is a prime greater than n.|for n: some prime p > n|-|finite evidence; proof in proofs.md A
L02|066|r15.14-r18.15|step|The method yields it: the least divisor other than 1 of n!+1 is a prime greater than n.|p = least_div(n!+1); prime(p) and p > n; n!+1 mod k = 1 for k = 2..n|-|n above 26 only by the remainder test
L03|066|r18.5-r18.12|step|(used, from page 059) The least divisor other than 1 of a number is always prime.|prime(least_div(m)) for m >= 2|-|the step the page leaves out
L04|066|r18.6|step|The least divisor is to be taken, not just any one.|some divisor other than 1 of n!+1 is not prime|-|the word is needed for "prime", not for "greater than n"
L05|066|r18.7-r18.9|step|The divisor is to be different from 1.|least divisor with 1 admitted = 1|-|the word is needed
L06|066|r15.14-r16.13|step|The statement with "to every ... there is" is given by a method that finds p from n.|(all x. ex p. M(x,p)) & (all x. all p. (M(x,p) -> F(x,p))) -> all x. ex p. F(x,p)|-|only this direction; that finitely the statement MEANS the method is a stipulation
L07|066|r16.12|reading|The prime found is $> n$.|exists prime p > n for all n; rival p < n|allowed|first: keep. Standing reading and decision are the same; the rival sign fails
L08|066|r18.13|reading|The number whose divisor is taken is $n!+1$.|least_div(g(n)) prime and > n, for g = n!+1, n!-1, n+1, n!|allowed|first: keep. Standing reading and decision are the same; the three rivals fail
L10|067|r13.10-r13.14|equivalence|The judgements reduce to existential judgements.|(all x. (S(x) -> P(x))) <-> ~(ex x. (S(x) & ~P(x))), and two more|allowed|first: aller for der (r13.11); a word, the calculation shows only that the general judgement is covered too; modern reading without existential import
L11|067|r00.14-r02.12|other|The laws of calculation of finite sums do not carry over to infinite ones without a proof.|1-1+1-... bracketed in two ways; alternating harmonic series rearranged|-|two counterexamples; the second is numerical (limits log 2 and half of it)
L20|068|r07.12-r11.11|domain|Axiom 1 (one and only one successor) holds in {1, 2} with 1' = 2, 2' = 2.|ax1({1,2}, {(1,2),(2,2)})|-|axioms as on page 005
L21|068|r07.12-r11.11|domain|Axiom 2 (one and only one thing, 1, follows on nothing) holds there.|ax2; the first thing is 1|-|axioms as on page 005
L22|068|r07.12-r11.11|domain|Axiom 4 (induction) holds there.|every subset with 1 and closed under ' is {1,2}|-|all subsets, so the full second-order axiom
L23|068|r08.4-r08.13|domain|The axiom left out is the one that fails there.|not ax3|-|not said on the page; so axiom 3 is independent of the others
L24|068|r09.4-r11.11|count|The system of the two things satisfies the remaining axioms.|all 4 tables on {1,2} against axioms 1, 2, 4, with 1 first|-|the table of the page is the only possible one
L25|068|r11.3-r11.11|equivalence|The words (what follows on 1 and on 2) and the formula say the same.|relation parsed from the words = relation parsed from the formula|-|parsed from text.md
L26|068|r12.4-r13.5|domain|There is a system of two things and a relation Seq with all the required properties.|all x. ex y. S(x,y); ex x. all y. ~S(y,x); uniqueness; (P(o) & all x. all y. (P(x) & S(x,y) -> P(y))) -> all x. P(x)|-|signs of pages 046 and 047; the uniqueness clauses are written by me; injectivity fails, as it must
L27|068|r08.9, r08.13|reading|The axiom left out is $a \neq b$, therefore $a' \neq b'$.|all a, b: a /= b -> f(a) /= f(b); rivals a = b -> a' = b' and a' /= b' -> a /= b|allowed|first: keep (two tokens). Standing reading and decision are the same; both rivals hold in the model and would not need dropping
L28|068|r11.11|reading|The table is $1' = 2, 2' = 2$.|all four tables (1', 2')|allowed|first: keep. Standing reading and decision are the same; the three rival tables fail
L30|068|r14.10-r19.3|provable|The pairs of positive reals satisfy the laws of the negative numbers: addition and multiplication.|(A,B)+(C,D) = (A+C,B+D), (A,B)(C,D) = (AC+BD,AD+BC): 5 laws|-|definitions from page 019; exact polynomial identities
L31|068|r17.8|provable|The equality defined for the pairs is a proper one.|A+D = B+C iff A-B = C-D; value(X+Y), value(XY) homomorphic|-|definition from page 019; exact
L32|068|r18.1-r19.3|provable|Subtraction and division are possible for the pairs.|X+x = Y; X(2,1) = X; X+(B,A) = 0; (-B)(-D) = BD; inverse|-|first four exact, the inverse on 42 pairs
L33|068|r18.1-r19.3|provable|The pairs satisfy the laws of the complex numbers.|(A,B)(C,D) = (AC-BD,AD+BC): 5 laws, i*i = -1, norm|-|definition from page 019; exact; components general reals
L34|068|r15.3-r16.5|step|The positive reals are the basis for the complex numbers also.|complex sum and product on pairs of signed pairs ((A1,A2),(A3,A4)) with positive components: 5 laws, components positive|-|first version (complex pairs of positive reals directly) FAILED: the product leaves the positive reals; wrong was the formalisation, page 019 builds the complex pairs on the general reals, which are pairs already
L35|068|r21.1-r22.6|domain|The geometrical axioms are satisfied by analytic geometry.|two points one line, one parallel, Pasch, in coordinates|-|incidence, parallels and Pasch only, on finite planes and a grid: evidence, not a proof; the rest of the axioms not computed
L40|069|r00.6-r01.7|step|Consistency is proved by exhibiting a system that satisfies the axioms.|satisfiable(T) => no F with T |- F and T |- ~F; 256 propositional T|-|propositional case; in general by soundness of the rules
L41|069|r04.10-r08.2|step|The converse: what is consistent has a system that satisfies it.|consistent(T) => satisfiable(T); the same 256 T|-|propositional case, where it is decidable; the general case is L52
L42|069|r10.1-r11.5|domain|The system the axioms of number theory require must be infinite.|no table with axioms 1, 2, 3 on n = 1..6 things|-|proof for every finite n in proofs.md E; axiom 4 is not needed
L43|069|r10.11-r11.5|domain|The system the axioms of analysis require must be infinite.|(all x. ~L(x,x)) & transitive & all x. ex y. L(x,y)|-|no model up to 3; every finite strict order has a greatest thing
L44|069|r14.13-r15.12|equivalence|The equation of existence and consistency is transfinite: its step from "not all" to "there is one not" is harmless only over a finite range.|~(all x. P(x)) <-> ex x. ~P(x); (all x. P(x)) \| ex x. ~P(x)|-|the step is named on page 070; checked for the finite side only
L45|069|r18.10-r19.9|count|Seq is determined only so far as it is to satisfy the axioms.|all 16 relations on two things against axioms 1, 2, 4|-|shown on the small system without axiom 3
L50|068|r03.6-r06.10|other|All consistency proofs so far exhibit a system, directly or by reduction.|-|-|NC: a survey, not a theorem
L51|068|r19.4-r20.10|other|The consistency of the pairs follows from that of the positive reals.|-|-|NC: needs all proofs from the axioms; what it rests on is L30 to L34
L52|069|r04.10-r08.2|other|In general: consistency is to be proved by exhibiting a system.|-|-|NC: needs infinite domains
L53|069|r15.1-r15.12|other|The principle is a transfinite one.|-|-|NC: about method; the finite side is L44
L54|069|r18.14|reading|The relation is named $\mathit{Seq}$ (also page 068 r12.15).|-|allowed|NC: first: keep (both pages); a name, no claim depends on it
L55|066|r15.7|reading|The prime is named $p$.|-|allowed|NC: first: keep; a name, no claim depends on it
"""
out = []; seen = set()
for l in R.strip().splitlines():
    f = [x.replace("\0", "|") for x in l.replace(r"\|", "\0").replace("T |- ", "T \0- ").split("|")]
    assert len(f) == 8, (len(f), l[:60])
    i, pg, pl, k, a, g, e, n = f
    if n.startswith("NC: "): r, st, n = "not checkable", "not checkable", n[4:]
    else:
        r, c = res[i]; st = "holds as read"; seen.add(i); assert r == "PASS", i
        n = n + ". Computed: " + c
    if n.startswith("first: ") : n = "first " + n[7:]
    out.append("\t".join([i, pg, pl, k, a, g, r, "-", "-", st, e, n]))
assert seen == set(res), set(res) - seen
assert all(x.count("\t") == 11 for x in out)
open("ledger.tsv", "w", encoding="utf8").write("\n".join(out) + "\n")
v = [x.split("\t")[6] for x in out]; print(len(v), v.count("PASS"), v.count("FAIL"), v.count("not checkable"))
