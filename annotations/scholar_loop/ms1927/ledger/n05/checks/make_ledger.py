"""Writes ledger.tsv from the run of the checks and the descriptions below."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from run_all import results
H, INK, PAP, NC = "holds as read", "holds with a change the ink shows", "fails on the paper", "not checkable"
# id | page | place | kind | assertion | claim as given | repair | ink | status | earlier | note
D = """
L01|034|r01.1-8|domain|The whole system of things is itself a chain.|all maps f on 1..4 things: D closed under f|-|-|H|-|no countermodel up to 4; immediate from the definition of p. 33
L02|034|r01.9-r02|domain|The common part of all chains containing a is a chain, the chain of a.|K = intersection of all closed s with a in s; K closed, least, = {a, f(a), ...}|-|-|H|-|no countermodel up to 4; the existence of a chain with a is L01; the text does not say that an intersection of chains is a chain
L03|034|r04-r08|domain|The system is infinite: a one-one map onto a proper part exists.|no one-one f on 1..5 things has an image smaller than the domain|-|-|H|-|the hypothesis of theorem 1 has no finite model, so L05, L07, L35, L39 are tested on partial maps as well
L04|034|r08.15-r09|step|There is a thing a of S different from every image of a thing b of S.|(ex a. all b. a != f(b)) iff image of f is a proper part, 1..5 things|-|-|H|-|one-one is not needed for this step
L05|034|r13|step|Different numbers have different successors, because the map is one-one.|f one-one => f one-one on K; ground deduction with follows()|-|-|H|-|no countermodel up to 5 and a deduction; fails when one-one is dropped; the row does not mention axiom 1, which needs f one-valued (given) and K a chain (L02)
L06|034|r14.1-8|step|Axiom 2 (one and only one number follows on none) follows from a being no image.|for every chain s with a in s: the only thing of s without predecessor in s is a|r14: reason 'secondly' alone -> would need also minimality of K|not shown, 95|PAP|-|existence half holds, uniqueness half does not follow from the reason given: countermodel a chain with a second beginning; read in r14, nothing more stands there; no slip of the pen but a short proof: it follows by L39 (p. 5 says the same of its variant with a distinguished 1)
L07|034|r14.9-r15|step|Induction, from K being contained in every chain that contains a.|s part of K, a in s, s closed => s = K, all maps on 1..4 things|-|-|H|-|no countermodel up to 4; holds for any one-valued map
L08|034|r20.6-r21|step|The thoughts are a proper part of the objects of thought, since some objects are no thoughts; so the image is a proper part.|(all x. all y. (R(x,y) -> T(y))) & (ex x. ~T(x)) -> ex x. all y. ~R(y,x)|-|-|H|-|no countermodel up to 3; second premise needed
L09|034|r19.10-15|step|As the letters stand: to an object corresponds the thought a of the object f(a).|f sends a thought to its object; f defined on all objects and all its values thoughts|r19.11: a after 'thought' -> would be after 'object' (r19.7)|not shown, 90|PAP|-|p. 33 wants f defined on the whole system and r20 wants thoughts as values: both fail; ink: small a above the end of the thought-word, long insertion stroke directly after it, no mark at r19.7: slip of the pen in placing the insertion
L10|034|r19.7-15|reading|With a the object, f(a) is the thought of a.|same test with f sending an object to the thought of it|r19.11 as in L09|not shown, 90|PAP|allowed|first: kept the position and noted a slip; the calculation supports the note; the ink forbids moving the letter
L11|035|r24-r25|other|Different concepts can define one totality: parallelogram, the number 2.|three defining conditions each, compared on a 4x4 grid and on 0..399|-|-|H|-|the definitions are chosen by me, the page names none
L12|035|r09-r14|equivalence|Concepts of the same number: one-one mapping of the sets; same number is ascribed to all of them.|equinum on all predicates of 4 things is reflexive, symmetric, transitive|-|-|H|-|what definition by abstraction needs; not said on the page
L13|035|r15-r17|equivalence|The number of B is the property common to exactly the concepts of this number: equinumerous with B.|E(B) contains B; C in E(B) iff E(C) = E(B); 4 things|-|-|H|-|the changes at r15.12-13 are word endings, no claim is sensitive to them
L14|035|r17-r19|equivalence|'Equinumerous with B' may be equivalent with 'equinumerous with G'.|E(B) = E(G) iff B, G equinumerous; a case with B other than G exists; 4 things|-|-|H|-|the letter G at r19.2 has only to differ from B
L15|036|r01-r02|equivalence|The extension of 'equinumerous with B' gives one object for one number.|extensions equal iff concepts equinumerous; 5 extensions for 4 things|-|-|H|-|removes the defect of p. 35 r17
L16|036|r10-r12|equivalence|0-numbered: applies to no thing.|~(ex x. P(x)) iff P has 0 things, 1..4 things|-|-|H|-|also equal to the struck wording of r09
L17|036|r13-r14|equivalence|1-numbered: there is x such that P applies to y exactly when y is x.|ex x. all y. (P(y) <-> y = x) iff P has 1 thing, 1..4 things|-|-|H|-|the struck letter in r14 (x for y) fails: the correction on the paper is required
L18|036|r15-r17|equivalence|The number of Q is next after that of P: some x under Q, and P applies to y exactly when y is not x and Q applies to y.|for some P', Q' equinumerous with P, Q: ex x. Q'(x) & all y. (P'(y) <-> ~(y = x) & Q'(y)); iff size Q = size P + 1|-|-|H|-|formalisation corrected once: first taken of P, Q themselves, which fails for P={0}, Q={1,2}; r20-r21 (numbers 'for two predicates') give the right sense
L19|036|r06-r17|table|0-, 1- and in general (n+1)-numbered are explained.|recursion from r11 and r16-r17 gives k-numbered = k things, k = 0..4; agrees with r13-r14 at 1|-|-|H|-|4 things
L20|036|r18|domain|This does not yet show that each number has a next one.|the predicate of all things: no Q with step(P,Q), 1..5 things|-|-|H|-|countermodels found, so the remark is right
L21|036|r19-r21|equivalence|F(m,n), n follows m: m, n are the numbers of P, Q in that relation.|F computed over all P, Q on 6 things = {(m, m+1)}|-|-|H|-|order of letters fixed: with m, n exchanged in r19 or r20 'n follows m' fails
L22|036|r15.12-13|domain|'The' next number: F is one-valued and one-one.|equinumerous P, Q less (plus) one thing each stay equinumerous, 5 (4) things|-|-|H|-|presupposed by the article, not said; needed for L28
L23|037|r00-r05|equivalence|The definition of the number series relation through all predicates P.|n has every P that m has and that F hands on, iff n reached from m by steps F (m included)|-|-|H|-|no countermodel among all 66 066 relations on 1..4 things
L24|037|r02.1-2|reading|As read, a minus stands after P in the clause 'falls P auf ein ding a zutrifft'.|clause with ~P(a) & F(a,b) -> P(b); same relation as L23?|r02.2: - -> nothing|shown, 95|INK|required|first: standing reading fails, L40 passes; if the dash were only punctuation no claim would be sensitive to it; ink: bare paper between P and the next stroke
L25|037|r07-r08|equivalence|The same relation can be worded: n belongs to the series beginning with m.|m in the backward closure of n iff n in the forward closure of m, all F on 1..4 things|-|-|H|allowed|first: r07.2 'selbe'; that the two wordings give one relation is confirmed, 'solche' would not contradict it
L26|037|r10-r11|domain|n is a finite number: Phi(0,n).|Phi(0,n) for all numbers of predicates of 6 things; not for w with only F(w,w)|-|-|H|-|the infinite case is a symbolic model: w less one thing is w
L27|037|r12-r13|provable|If Phi(0,n) and a is the number of the m with Phi(m,n), then F(n,a).|model with N+1 things, N=1..5, F and Phi computed from their definitions|-|-|H|-|no countermodel up to 6 things; F(a,n) fails; Phi as predicate of n fails; hypothesis needed (infinite n: only w itself precedes, number 1)
L28|037|r12-r13|step|Lemma for the unproved theorem: F(a,b) => (Phi(m,b) iff Phi(m,a) or m = b).|all one-one F on 1..4 things|-|-|H|-|not on the page; step 2 of the first reader's reconstruction confirmed; needs F one-one
L29|037|r12-r13|step|Lemma: no finite n has a p with F(p,n) and Phi(n,p).|all one-one F on 1..4 things with 0 following none|-|-|H|-|not on the page; step 3 of the reconstruction confirmed; both premises used
L30|037|r14-r15|step|The number after n can be defined as extension of 'equinumerous with Phi(m,n)' as predicate of m.|number of {m: Phi(m,n)} is next after n, 6 things, n = 0..4|-|-|H|-|the underlined words 'predicate of m' are required: as predicate of n it fails
L31|037|r16-r17|count|The set 0,1,...,n has n+1 members.|len(set(range(n+1))) = n+1 for n < 500; next-relation for n < 60|-|-|H|-|n in place of n+1 is excluded by the count
L32|037|r17-r18|provable|So every finite number has a next one.|for every number n that is itself a thing there is a with F(n,a); 6 things|-|-|H|-|follows from L27; the number of all things has none in a finite domain: used silently that every finite number is a thing (p. 38 r05 says it of 0)
L33|037|r20-r21|provable|Complete induction follows directly from the definitions of Phi and of finite number.|E(0), E handed on by F => E(n) for all n with Phi(0,n); all F, E on 1..4 things|-|-|H|allowed|first: r20.7; both definitions are used (without 'finite' it fails), which agrees with the change but does not decide between the two words
L34|037|r24-r25|equivalence|The definition of Phi(m,n) corresponds to that of the chain of a thing m.|{n: Phi(m,n)} = chain of m for F(a,b) := b = f(a); all maps on 1..4 things|-|-|H|-|{n: Phi(n,m)} fails: the letter m is right
L35|038|r02-r04|provable|a (no thought), the thought of a, the thought of that ... are all different.|f one-one, a no value => a, f(a), f(f(a)), ... different; partial maps on 1..5 things|-|-|H|-|needs that a is no thought, as r02 says, and one-one (p. 34 r20)
L36|038|r05-r07|count|{0} has number 1, {0,1} number 2, and so on.|number of the set of numbers so far is new, 40 steps; 0, 1, 2 not equinumerous|-|-|H|-|case of L31
L37|038|r18-r19|provable|A number exceeding all numbers would be a contradiction.|(ex n. all m. G(n,m)) & (all x. ~G(x,x)) unsatisfiable|-|-|H|-|no model up to 4 and a deduction by the instance m = n; uses only that no number exceeds itself
L38|038|r16|domain|From the concept of finite number the number 'infinite' is got.|in the model with w: not Phi(0,w)|-|-|H|-|only that it is no finite number; that it exists needs an infinite domain
L39|034|r14-r15|step|With K the least chain a is the only thing in it that follows on none.|x in K and x no image from K iff x = a; partial one-one maps on 1..5 things|-|-|H|-|closes the gap of L06; not on the page
L40|037|r00-r05|reading|Without the minus the clause defines the relation of r07-r08.|L23 and L25 together|r02.2: - -> nothing|shown, 95|INK|required|first: the proposal passes
L41|034|r03-r12|provable|Theorem 1 as a whole.|-|-|-|NC|-|needs an infinite domain; its steps are L01-L07, L39
L42|034|r17-r18|provable|Theorem 2 as a whole.|-|-|-|NC|-|about a non-mathematical totality, and refuted as a set on p. 40; its logical step is L08
L43|034|r20.1-5|other|The relation of object and thought is one-one.|-|-|-|NC|-|informal, asserted without a reason
L44|034|r21.5-13|other|There are objects of thought that are no thoughts.|-|-|-|NC|-|informal
L45|038|r15-r18|step|The same procedure applied to the most general concept of number gives a number exceeding all.|-|-|-|NC|-|a heuristic question; exact form on pp. 39-40
L46|038|r20|other|Such a contradiction does come about.|-|-|-|NC|-|depends on pp. 39-40
"""
names = {"H": H, "INK": INK, "PAP": PAP, "NC": NC}
res = {k: r for k, r, _ in results()}; out = []
for l in D.strip().split("\n"):
    c = l.replace("P|-|", "P|-|").split("|")
    if len(c) != 11: sys.exit(f"{c[0]}: {len(c)}")
    c[8] = c[8].strip(); r = res.pop(c[0], NC)
    out.append(c[:6] + [r] + c[6:8] + [names[c[8]]] + c[9:])
assert not res, res
out.sort(key=lambda c: (c[1], c[0]))
open(os.path.join(here, "..", "ledger.tsv"), "w").write("".join("\t".join(c) + "\n" for c in out))
from collections import Counter
print(len(out), Counter(c[6] for c in out), Counter(c[9] for c in out), {len(c) for c in out})
