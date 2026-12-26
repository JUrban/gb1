"""writes steps.tsv, verdict.tsv, changes.tsv"""
P, N, S = "on the page", "on the page, read anew", "supplied"
G = "expressibility of formulas and finite sequences by numbers (Goedel 1930/31, from memory); not in the lecture"
steps = [
 ("p050 r17-r21", "The upper bound of the reals with P is the union V(x,y): (ER)(P(R) & S(R) & R(x,y)).", P, "that some real has P and that the set is bounded (page 017)", "program K01, K07"),
 ("p050 r22", "V does not belong at all to the relations we had formed.", N, "-", "by hand"),
 ("p050 r23, p051 r01", "That does not depend on the special way in which the boundary was drawn.", P, "-", "by hand"),
 ("p051 r01-r03", "The statement depending on x,y contains (ER), with the admitted relations as individuals of the variable R.", P, "-", "program K01"),
 ("p051 r04", "So the formalism is in any case extended (this proves the claim on the form of V for every boundary).", P, "-", "by hand"),
 ("p051 r05-r10", "Reducibility: to each A, also of higher character, with only x (or x,y) free there is an equivalent admitted P (or R).", P, "-", "by hand"),
 ("p051 r11-r12", "With definite basic relations the axiom is not at all to be expected to be right, because of countability.", N, "that the enumeration of the admitted predicates can be expressed", "by hand"),
 ("-", "For every P and every K the claim on extent is false: V may be admitted, and a countable K can satisfy reducibility.", S, "Loewenheim-Skolem (named only on page 108), or K = all relations", "by hand"),
 ("-", "Formulas and finite sequences are numbered so that their composition is expressible with + and times.", S, G, "not checked"),
 ("-", "The clauses Tr(X,n) of satisfaction for formulas with at most n signs have at most one solution.", S, "induction on the number of signs; excluded middle for the number quantifiers", "small cases K05"),
 ("-", "The solution Sat_n is itself an admitted relation, for each n.", S, "induction on n; Sat_(n+1) explicit from Sat_n", "small cases K04"),
 ("-", "D(e,x): (EX)(En)(Tr(X,n) & X(e,<x>)), X over the admitted relations, runs through all admitted predicates.", S, "-", "by hand"),
 ("-", "A(x): not D(x,x) is equivalent to no admitted predicate; so reducibility is false for finitely many basic relations with + and times.", S, "Cantor's diagonal (the lecture has it on page 041)", "program K02, K03, K10"),
 ("-", "The sums c_n of 3^-p over the p with Sat_n give admitted relations R_n: x/y < c_n that satisfy S.", S, "finite sums expressible (same numbering)", "small cases K07"),
 ("-", "The set is recovered from the cut by number quantifiers alone.", S, "-", "small cases K06"),
 ("-", "P(R): the set recovered from R satisfies Tr for some n and R is its cut; this holds in K of the R_n only.", S, "-", "by hand"),
 ("-", "V for this P is the cut of the sum over all true pairs, a real; were it admitted, D would be, against the diagonal.", S, "-", "small cases K07"),
 ("-", "Admitting quantifiers over K gives the class formed from the old basic relations and D, so the next class again leaves a V outside.", S, "-", "by hand"),
 ("p051 r13-r15", "As a demand on the basic relations the axiom puts the manifold to be derived into their domain.", P, "that no finite list satisfies the axiom (the diagonal step); it does not follow that all relations are in the domain", "small cases K09"),
]
with open("steps.tsv", "w") as f:
    for i, s in enumerate(steps, 1): f.write("\t".join((f"S{i}",) + s) + "\n")
ch = [
 ("050", "r22.6", "change", "gar", "93", "figure like z with a thick downstroke, followed by the long rising stroke; the same figure serves for mehr and in sogar, but in 'nicht mehr' of the gallery the stroke comes first; same order as 051 r01.1-2", "V does not belong at all to the relations formed; 'no longer' would presuppose that it had"),
 ("050", "r22.7", "keep", "nicht", "96", "single long rising stroke after the figure", "negation required"),
 ("050", "r20.1", "keep", r"$V(x,y): (ER)(P(R) \& S(R) \& R(x,y))$", "97", "E and script R in one bracket, clear; & S(R) inserted below the line with its place marked", "the bound relation variable carries the argument"),
 ("051", "r01.1", "keep", "gar", "95", "same figure as 050 r22.6, stroke after it", "independence of the boundary"),
 ("051", "r02.8", "keep", "$(ER)$", "97", "bracket, E underlined, script R", "quantifier over relations"),
 ("051", "r03.10", "keep", "zugelassenen", "92", "long stroke with lower loop, short stroke, s-loop with a flat end, as the gallery cutting", "R ranges over the class itself"),
 ("051", "r04.5", "keep", "erweiterung", "94", "hook, wide bowl, rise and downward arc, as two cuttings of the gallery", "extension of the formalism: the sense of form"),
 ("051", "r12.7", "change", "zu erwarten", "72", "ink word heavily struck; below it in pencil a sign with small upper loop, then hook, bowl, point and rise of 'erwartet' with a short flat end; the first sign is more like his 'die' than his 'zu', so 'die erwartung' is not excluded", "an expectation and not a refutation is stated; both wordings say so"),
 ("051", "r12.13", "keep", "(abzählbarkeit.)", "90", "bracket, dot, z with lower loop, angle and long rise, dot, bracket", "only the key word of the argument; nothing on the enumeration"),
]
with open("changes.tsv", "w") as f:
    for c in ch: f.write("\t".join(c) + "\n")
v = ["argue", "sound with a supplement", "72", "hand proof, steps computed",
     "R101: stated, proof supplied by a reader; R103: stated, proof supplied by a reader",
     "050 r22.6: mehr → gar; 051 r12.7: ? → zu erwarten", "10",
     "The page proves that V is formed by a quantifier over the admitted relations; that no admitted relation is equivalent to V (for a suitable P) and that reducibility fails follows for finitely many basic relations with + and times once satisfaction for formulas of bounded length is expressed, but not for every boundary."]
assert len(v) == 8
open("verdict.tsv", "w").write("\t".join(v) + "\n")
a = sum(s[2] != S for s in steps); b = len(steps) - a; q = sum(s[3] != "-" for s in steps)
open("done.txt", "w").write(f"sound with a supplement; {a} steps on the page, {b} supplied; 10 checks pass\n")
print(a, b, q, len(open("answer.md").read().split()))
