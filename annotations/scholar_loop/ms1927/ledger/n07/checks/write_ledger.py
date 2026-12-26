"""Writes ../ledger.tsv: the texts below, the results from run_all."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from run_all import results
R = results()
# id, page, place, kind, assertion, claim as given, note
C = r"""
L01|043|r01-r03|provable|In "there is a thing with property E" the E may be replaced by any property of the same extension.|(all x. (E(x) <-> F(x))) -> ((ex x. E(x)) <-> (ex x. F(x)))|decided: two one-place predicates without =, 4 elements suffice
L02|043|r01-r03|domain|The criterion: in the statements concerned the predicate may be replaced by any equivalent one.|the same with four other contexts, e.g. all x. E(x); ex x. all y. (E(x) -> E(y) & G(y))|no countermodel up to 4; examples of contexts, not all contexts
L03|043|r10.1|arithmetic|The derivative of f(x,y) along a parameter is the sum of the two products (chain rule).|d/dt f(X(t),Y(t)) - (f_x X' + f_y Y') = 0|three functions f, X and Y arbitrary; evidence for f, exact for each
L04|043|r10-r11|step|Since r10 holds for every parameter one may write r11 without it.|r10 for t and for s, t = s^3+s; (f_x dx + f_y dy)/dt = f_x dx/dt + f_y dy/dt|the new parameter only adds the same factor on both sides
L05|044|r18.4-r18.9|arithmetic|0-1/2, 1/2-3/4, 3/4-7/8 and so on are part-segments of 0-1.|ends e(n) = 1 - 1/2^n; e(n+1)-e(n) = (1-e(n))/2; e(n) < 1|-
L06|045|r05.10|provable|From A and A -> B one infers B.|A & (A -> B) -> B|ink seen: premisses one under the other
L07|045|r06.11|step|The chain is prolonged: with B -> C one infers C.|{B, B -> C} gives C; {B -> C} alone does not|the minor premiss is the B under the line of r05; the figure hangs together only so
L08|045|r06.2-r06.10|step|To every chain of inference there is a longer one.|A0, A0->A1, ..., A(n-1)->An gives An by n detachments, n = 1..8|for all n by the same single step
L09|045|r15.4-r15.15|table|A(x) & B(x): x has the property A as well as the property B.|table of A & B against "both"|-
L10|045|r18.4-r19.9|table|A(x) v B(x): at least one of the predicates A, B holds of x.|table of A or B against "count >= 1"|inclusive
L11|045|r20.3-r20.10, page 46 r01|provable|A(x) -> B(x), fundamental for inference: if x has A it also has B.|(all x. (A(x) -> B(x))) & A(u) -> B(u)|decided on 4 elements; first left the noun r20.7 open, no calculation touches it
L12|045|r16-r17|count|Predicates and relations are functions of one, two, three arguments: less, between.|free variables of Lt(x,y), Zw(x,y,z)|-
L13|046|r04-r05|step|Putting a definite object for the variable turns the predicate into a statement.|St(x) has one free variable, St(Cajus) none|-
L14|046|r07.9-r08.13|domain|The domain of the variables must be fixed, otherwise the formula has no sense.|ex x. (Lt(u,x) & Lt(x,v)), u=1, v=3, in {1,2,3} and in {1,3}|my example, not his
L15|046|r10.1|arithmetic|For numbers: from x<y and y<z follows x<z.|(Lt(x,y) & Lt(y,z)) -> Lt(x,z), all values 1-12|truth hardly fixes the letters: 10 of 12 one-letter variants are true too (checks/pins.py); the ink is plain
L16|046|r11|other|It is a formula with free variables; partial or complete insertion is possible.|free variables x, y, z; z = 2 put in; validity in every relation|not a law of logic, countermodel with 2 elements
L17|046|r14.1|equivalence|With the sign for all, r14 states explicitly what r10 states with free variables.|all x. all y. all z. (Lt(x,y) & Lt(y,z) -> Lt(x,z)) iff r10 for all values|every relation on 1-3 elements
L18|046|r14.1|other|The bracket round the conjunction, written in r10, is left out in r14.|(P & Q -> R) against P & (Q -> R)|own check, not an earlier decision: only & before -> gives a truth
L19|046|r16.3-r17.5|other|To formulate mathematical theorems a sign for "there is" is needed besides the earlier ones.|first: Ex not expressible by the earlier signs; corrected: not expressible with (x) in front of the formula|first formalisation FAILS ((Ex)A(x) is not-(x)-not A(x)); it was wrong because the page uses (x) only to bind the variables of a whole formula, in front; so taken it passes (formulas of that form are inherited by subdomains, Ex is not)
L20|046|r18.1-r19.5|other|(Ex)A(x,y): there is a thing standing to y in the relation A.|free variables of ex x. A(x,y); values for A = less on 1-3|-
L21|046|r21.1 (first)|arithmetic|Axiom: every number has a next one.|all x. ex y. S(x,y), S(x,y): y = x+1|arguments exchanged: false
L22|046|r21.1 (second)|arithmetic|Axiom: some number follows on none.|ex x. all y. ~S(y,x), S(y,x): x = y+1|the order y,x under the bar is required: with x,y it contradicts the first formula
L23|046|r18.9-r21.1|domain|The number-theoretic axioms are to be written with Seq; r21 is the beginning.|first & second satisfiable on a finite domain?|satisfied by 2 elements (one before a loop): r21 cannot be the whole; the page says no more than a beginning
L24|046|r20.6-r20.13|other|Identity is taken as a formal relation, needed for the rest of the axioms (the reconstruction in first/).|existence parts + three uniqueness parts with S and =|first: the reconstruction passes; not on the page
L25|047|r02-r03|other|A predicate is given by a formula with one free variable; the example is a predicate of y.|free variables of ex x. (A(x,y) & ~B(x,y))|-
L26|047|(page 51, r21)|axiom|Axiom of complete induction with a free predicate variable.|P(one) & (all x. all y. (P(x) & Seq(x,y) -> P(y))) -> (all x. P(x))|for all numbers it is the induction principle itself; every one-letter variant fails (pins); photograph not in the folder
L27|047|(page 52, r03-r05)|equivalence|Equivalence of P and Q says that both have the same extension, determine the same set.|all x. ((P(x) -> Q(x)) & (Q(x) -> P(x))) iff ext P = ext Q|photograph not in the folder; every one-letter variant fails
L28|047|(page 52, r06)|equivalence|One-ness of P.|ex x. (P(x) & (all y. (P(y) -> x = y))) iff P has exactly 1 thing|photograph not in the folder; every one-letter variant fails
L29|047|(page 52, r07)|other|Exercise: two-ness.|ex x. ex y. (~(x = y) & P(x) & P(y) & (all z. (P(z) -> x = z or y = z)))|my solution
L30|047|r14-r16 (struck)|equivalence|For eps_x A(x) to denote a thing two conditions must hold.|(ex x. A(x)) & (all x. all y. (A(x) & A(y) -> x = y)) iff exactly one|agrees with L28; both conditions are needed
L31|047|r20 (struck)|arithmetic|eps_x Seq(y,x) is a name for y+1.|the only x with x = y+1|requires Seq(y,x), same order as in L21
L32|047|r19-r20 (struck)|other|If A contains another variable the short eps(A) is not enough.|eps_x Seq(y,x) against eps_y Seq(y,x) at 5|6 against 4
L33|047|r22 (struck)|arithmetic|(Ez)(x+z=y) defines a relation; probably "less".|ex z. x+z = y iff x < y, numbers from 1|the words before the formula, struck in the ink, are missing in text.md; that they say "less" is my guess
L34|047|r21.1|reading|The fragment stands in the running text as a formula.|parse R(x,y|first: struck, with the field r13-r22; standing reading is no formula, the proposal removes it. The same diagonals take r17.1 (a word, no calculation)
L35|044|r10-r11|other|From basic predicates and relations further ones arise by logical formation, as a way to the infinite.|closure of 1, 2 properties under & v not; n-th predecessor formulas from Seq, n = 0..5|true if a relation and (Ex) are used; from finitely many properties alone only finitely many inequivalent predicates. The page does not make the distinction
"""
N = r"""
L36|043|r13-r19|other|A predicate is a mutilated statement; "red" as a quality independent of us.|-|informal
L37|044|r12-r16|other|One may not assume that every statement is a thing existing in itself; it is the same mistake as with the part-segments.|-|philosophical; only the segments (L05) can be computed
L38|045|r01-r09|other|The reduction to logic is only apparent; nothing is gained for the existence of the number series.|-|philosophical; the figure is checked in L06-L08
L39|045|r13-r14|other|Order of the notations: algebraic, Peano, Frege, Russell.|-|history
L40|047|r04-r11|other|On the basis of number theory the reals can be tried; the predicates won from Seq and = as a fixed totality.|-|programme, infinite domain; carried out on page 50
L41|047|r21 (struck)|other|Definition by recursion: scheme for R(x,y,1).|-|the right side is only dots, the second line broken off
"""
rows = []
for l in C.strip().splitlines():
    i, pg, pl, k, a, c, n = l.split("|")
    r = R[i][0]; rep, ink, st, dec = "-", "-", "holds as read", "-"
    if i == "L34":
        rep, ink, st, dec = "r21.1: as read -> struck out", "shown 90", "holds with a change the ink shows", "required"
    elif r == "FAIL": st = "open"
    rows.append([i, pg, pl, k, a, c, r, rep, ink, st, dec, n])
for l in N.strip().splitlines():
    i, pg, pl, k, a, c, n = l.split("|"); rows.append([i, pg, pl, k, a, c, "not checkable", "-", "-", "not checkable", "-", n])
rows.sort(key=lambda r: (r[1], r[0]))
assert all(len(r) == 12 and all(r) and not any("\t" in c for c in r) for r in rows)
open(os.path.join(H, "..", "ledger.tsv"), "w").write("".join("\t".join(r) + "\n" for r in rows))
from collections import Counter; print(len(rows), Counter(r[6] for r in rows))
