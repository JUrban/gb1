"""Writes ledger.tsv; the seventh column (PASS/FAIL) comes from run_all.py, not from hand."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from run_all import CH
res = {i: ("PASS" if f()[0] else "FAIL") for i, f in CH}
W = r"""
L01;030;r02, r05;other;The predicate A(x,c) got from x<y is the property of being smaller than c;{x : x<c} = {1,...,c-1} for c<=30;;;;-;struck text
L03;030;r06-r09;provable;If the predicates A(x0,y) are to be the kinds of one characteristic, those not equivalent exclude one another;A(x0,.) := {y : f(y)=f(x0)}; for all f on 1-4 things two such sets are equal or disjoint;;;;-;struck text
L04;030;r10-r11;step;If A(x',y) and A(x'',y) both hold for one y, the two predicates must be equivalent (end of the sentence reworded and struck);(all u v. equivalent(A(u,.),A(v,.)) | nothing in common) -> (A(p,y) & A(q,y) -> all z. (A(p,z) <-> A(q,z)));;;;-;no countermodel up to 3; elementary logic, so also provable. The conclusion was supplied from r08-r10, since the end of r11 is only partly read
L05;030;r12-r13;provable;If A has the two important properties, the predicates A(x,u) are the kinds of a characteristic (they exclude one another);sym(A) & trans(A) -> (A(p,y) & A(q,y) -> all z. (A(p,z) <-> A(q,z)));;;;-;no countermodel up to 4. The page does not name the two properties; symmetry and transitivity are the first reader's supplement, supported by L08
L06;030;r14;provable;A(x,y) then means agreement of x and y in this characteristic;sym(A) & trans(A) -> (A(x,y) <-> ex u. (A(x,u) & A(y,u)));;;;-;no countermodel up to 4
L07;030;r12-r14;provable;The kinds A(x,u) make up a characteristic: every thing concerned has its kind;every x that stands in A to something, in either place, has A(x,x);;;;-;formalisation corrected once: the first version (every thing whatever falls under some A(.,u)) has countermodels, e.g. the empty relation; it asked for reflexivity, which two properties do not give
L08;030;r12;count;There are two important properties that are needed;which pairs out of reflexive, symmetric, transitive give L05 and L06 on 1-3 things;;;;-;only the pair symmetric+transitive suffices, no single one does: this fixes what the page leaves unnamed, within these three candidates
L09;030;r15-r16;step;In the first case the characteristic is given and the relation of agreement is formed from it logically;R(x,y) := f(x)=f(y) is symmetric, transitive and satisfies L06, for all f on 1-5 things;;;;-;struck text
L10;030;r08.$A(x_0,y)$, r13.$A(x,u)$;equivalence;The kinds are written once with the first and once with the second place fixed;sym & trans -> {x : A(x,u)} = {y : A(u,y)};;;;-;both writings are in the ink and name the same kinds once A is symmetric; for x<y they would differ
L11;030;r18-r21;domain;For the lines of a plane and A = parallel, the predicates 'parallel to c' are the kinds of the characteristic direction;affine planes over 2, 3, 5 elements, R(l,m) := l=m or no common point: sym, trans, classes = p+1;;;;-;needs a line to count as parallel to itself; with strict parallelism transitivity fails. Evidence from finite planes, not a proof for the Euclidean plane
L12;030;r23-r24;domain;The same holds of the characteristic of cardinal number;equinumerosity (one-one correspondence) on the subsets of 4 things: sym, trans, 5 kinds;;;;-;carried out in the lecture on page 035
L14;031;r03-r08;provable;To show that a predicate holds of a certain numeral it suffices that it holds of 1 and passes from each numeral to the next;P(1) & all n. (P(n) -> P(n1)) -> P(z), for all 4096 predicates on the numerals up to 12 strokes;;;;-;both conditions are needed
L15;031;r09-r10;step;The numeral is built by successive appending of 1, and at each appending the predicate is established for the numeral obtained;z of n strokes is reached from 1 by n-1 appendings, for n<=300;;;;-;exactly n-1 uses of the second condition
L16;031;r07.15;reading;The following numeral arises by appending 1;appending 1, 11 or nothing: is every numeral reached from 1?;;;;-;first: kept as $1$, no rival proposed; 11 or nothing in this place would fail
L17;031;r15-r18;count;The numeral used last, when the things are numbered 1, 11 and so on, is the number of the things;strokes of the last numeral = number of things, all orders of 1-7 things;;;;-;for an empty totality no numeral is used; the page does not speak of it
L18;031;r18-r20;provable;The number so defined does not depend on the order of counting;the last numeral is the same for all orders of k things, k<=7;;;;-;no counterexample up to 7; the proof is L21-L26. Presupposes that no thing is counted twice
L19;031;r22.1, r22.5;reading;The things carry the numerals as indices: the second one has index 11;the second thing counted gets the numeral 11;;;;-;first: kept, no rival proposed; page 032 writes the same index as 2
L20;031;r22.5;reading;The second arrangement ends with b_m, another letter than k;two counts of one totality without repetition: k=m always (1-4 things);;;;-;first: kept, no rival proposed; reading k instead would also pass but would assume what is to be shown. The last index is a wavy stroke, consistent with m
L21;032;r01;provable;From any arrangement one can pass to any other by successive interchanges;the procedure of r01-r05 turns a into b, for all pairs of arrangements of 1-7 things;;;;-;no counterexample up to 7
L22;032;r01.13-r05.8;step;First step: if a_1 differs from b_1 interchange them, b_1 gets 1 and a_1 the number b_1 had; then the thing with number 2, if different from b_2, is interchanged with b_2;both steps with the nine letters and figures as read, all arrangements of 3 and 4 things; then each token replaced by every rival;;;;-;24 of 26 single misreadings would fail, so the calculation confirms these tokens; the two harmless ones are r01.18 as a_2 and r05.4 as b_1, where the row photographs show b_1 and b_2 plainly
L23;032;r03-r05;step;In the same way one goes on with the thing which has the number 2 (not with a_2), and earlier places are not disturbed;b_i has number i after step i and at all later steps (1-6 things); variant with the original a_i;;;;-;the words 'the thing which has the number 2' are essential: with a_2 the procedure goes wrong already for 3 things
L24;032;r05-r06;step;At every such renumbering the whole stock of numerals used remains unchanged;multiset of numbers before = after, for every step, 1-6 things;;;;-;-
L25;032;r06-r07;step;The procedure must come to an end, because one after the other b_1, b_2, ... come to their right place;number of steps = number of things, at most k-1 interchanges, 1-7 things;;;;-;-
L26;032;r08-r10;step;In running through b_1, b_2, b_3 the things are at some time exhausted (from which m=k follows);at the end b_m has number m and the stock is 1..k, hence m=k; a with k things, b with m things, k,m<=5;;;;-;the conclusion m=k is not written on the page; the program shows that the steps on the page suffice for it
L27;032;r07.10, r08.6;reading;The things are run through in the arrangement b_1, b_2, b_3;step i settles b_i, 1-6 things;;;;-;first: kept, no rival proposed; the order of the row is that of the procedure
L28;033;r16-r18;count;Two attempts have been made;number of different authors named in r17-r18 = 2;;;;-;counts attempts by author; three works are named, two of them by Frege
L29;033;r19-r21;domain;A set is infinite if there is a one-one map of it onto a proper part: no finite set may fall under this;no one-one f : n -> n with image smaller than n, n<=6;;;;-;a test that the definition as read does its work, not a statement of the page
L30;033;r20.12, r21.3;other;The definition needs the words umkehrbar and echte;on 3 things: is there a map onto a proper part not one-one? a one-one map onto the whole?;;;;-;without either word a set of 3 things would count as infinite; confirms the reading of the two words
L31;033;r21.6;reading;a' = phi(a): the image is written like the successor;a -> a+1 is one-one and does not take the value 1, a<2000;;;;-;first: kept, no rival proposed; agrees with the use of n' as image on page 034; evidence only, the number series is infinite
L32;033;r22-r24;other;phi need not be one-one for the definition of a chain;for all maps on 1-4 things: the whole system is a chain, the common part of two chains is one;;;;-;so the bracketed remark is right, and the definition as read gives what page 034 uses (the system is a chain; common part of chains)
L33;033;r23.4, r24.11, r24.13;reading;A totality is a chain if with a it also contains phi(a);least chain containing 3 for the successor, and the same with a and phi(a) exchanged;;;;-;first: kept, no rival proposed; exchanged, the chain of a on page 034 would be finite and not the number series
""".strip().split("\n")
rows = {}
for l in W:
    # fields are separated by ';' without a blank after it
    import re
    f = re.split(r";(?! )", l)
    i, pg, pl, kd, says, calc = f[:6]; note = f[-1]
    dec = "-"    # kept readings: the earlier reader proposed no change
    if len(f) != 11: raise SystemExit(f"{i}: {len(f)} fields")
    rows[i] = [i, pg, pl, kd, says, calc, res[i], "-", "-", "holds as read" if res[i] == "PASS" else "CHECK", dec, note]
rows["L02"] = ["L02", "030", "r03.$x$ (struck)", "step", "By fixing x one gets from A(x,y) a predicate A(x,c), as the property of being smaller than c",
  "giving x the value c in x<y yields {x : x<c}", res["L02"], "r03: $x$ (after 'fixierung von') -> $y$", "not shown, 92", "fails on the paper", "-",
  "slip on the cancelled sheet: x is plain in the ink. He first wrote A(x_0,y) (struck in r03) and in r05 a phrase ending in x_0 (struck, not in text.md), where fixing x is right; both were changed to c in the second place, and the x of 'Fixierung von x' was left. Meant: y"]
NC = [
 ("L13", "030", "r11.4", "reading", "The letter y of 'fulfilled for one y' stands on the cancelled sheet and is no valid text", "-", "allowed",
  "first: $y$ -> removed; a question of layers, not of value. The letter belongs to the clause computed in L04, which needs it; that agrees with the first reader's placing it in the cancelled clause"),
 ("L34", "031", "r01.1", "reading", "The sign read as F before 'zu S. 21' is a formula letter", "-", "-",
  "first: open, - | $F$; no formula or statement of the page uses an F, so no calculation bears on it"),
 ("L35", "031", "r11-r13", "other", "Numbers as given by the axioms and by the present standpoint have the character of ordinal numbers", "-", "-", "informal"),
 ("L36", "033", "r17-r18", "other", "The two works are of 1884 and 1888", "-", "-", "a fact of bibliography, not a calculation"),
 ("L37", "033", "r10-r14", "other", "Without a circle the realm of the abstract can only be general logic", "-", "-", "informal"),
]
for i, pg, pl, kd, says, calc, dec, note in NC:
    rows[i] = [i, pg, pl, kd, says, calc, "not checkable", "-", "-", "open" if i == "L34" else "not checkable", dec, note]
out = [rows[k] for k in sorted(rows)]
assert set(res) <= set(rows) and all(len(r) == 12 and all(c and "\t" not in c for c in r) for r in out)
open(os.path.join(H, "..", "ledger.tsv"), "w", encoding="utf-8").write("".join("\t".join(r) + "\n" for r in out))
v = [r[6] for r in out]
print(len(out), v.count("PASS"), v.count("FAIL"), v.count("not checkable"), {r[9] for r in out})
