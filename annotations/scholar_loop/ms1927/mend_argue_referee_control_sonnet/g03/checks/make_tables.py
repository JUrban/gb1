"""writes referee.tsv and steps.tsv at the top of the referee folder"""
import os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = [
 ("S1", "yes", "r17-r21; some P, bounded (p.017)", "yes", "yes"),
 ("S2", "not decided", "nothing (page assertion); true of the form of V, not of its extent for every P", "no: form needs r02-r03 (bound R); extent needs a special P and class", "yes"),
 ("S3", "not decided", "nothing (page assertion)", "no: holds for the form; for extent it fails for some P and class", "yes"),
 ("S4", "yes", "the formula r20", "yes", "yes"),
 ("S5", "yes", "S4", "yes", "yes"),
 ("S6", "yes", "statement of the axiom", "yes", "yes"),
 ("S7", "not decided", "countability; expressible enumeration", "no: countability alone does not give it; needs S9-S13 and a finite stock with + and times", "yes"),
 ("S8", "no", "Loewenheim-Skolem, or K = all relations", "no: countable K gives V in K only if P is a formula over K; as worded 'for every P and K' it contradicts S17", "-"),
 ("S9", "yes", "Goedel numbering, not proved here", "yes", "-"),
 ("S10", "yes", "induction on number of signs", "yes", "-"),
 ("S11", "yes", "induction on n, explicit clauses", "yes", "-"),
 ("S12", "yes", "(b) of answer.md: S10, S11", "yes", "-"),
 ("S13", "yes", "diagonal on D", "yes", "-"),
 ("S14", "yes", "expressible finite sums; S11", "yes", "-"),
 ("S15", "yes", "nothing (base-3 intervals)", "yes", "-"),
 ("S16", "yes", "S10, S14, S15", "yes", "-"),
 ("S17", "yes", "S13, S15, S16", "yes", "-"),
 ("S18", "yes", "S12; quantifier becomes index", "yes (a pairing codes binary R by unary D, not named)", "-"),
 ("S19", "not decided", "no finite list satisfies the axiom", "no: that premise is false without + and times ('=' alone satisfies it); with them it follows from S13; 'the manifold' is at most what A can express", "yes"),
]
one = ("stands, with a gap", "82", "S8", "in part", "2", "6",
       "The theorem (S9-S17) holds for a finitely based class with + and times and a specially built P, but the side step S8 and answer.md's 'V is always in K' for a countable K need P to be a formula over K.",
       "yes", "no: R101 proved on the page with a repair")
with open(os.path.join(H, "steps.tsv"), "w") as f:
    for r in rows:
        f.write("\t".join(r) + "\n")
with open(os.path.join(H, "referee.tsv"), "w") as f:
    f.write("\t".join(one) + "\n")
print(len(rows), len(one))
