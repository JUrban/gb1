import os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P, L, S = "on the page", "from the lecture", "supplied"
steps = [
 # R040
 ("-", "Reals are normal sets of pairs (not empty, not all, no greatest pair, with each pair every smaller one); sum, product and order are set down for them", L + " (p012-p013)", "equal pairs count as one (R031, R032)", "by hand"),
 ("p014 r01-r02, r18-r23", "The reals so obtained have the properties 1)-7); for 7) the real wanted is the normal set itself", P, "-", "by hand"),
 ("-", "Proof of 1)-6) for normal sets: sums and products split, M+X=N is solved by the differences u-v (u in N, v not in M), M.X=E by the pairs below some 1/y (y not in M), 6) because M does not contain all pairs", S, "Archimedes for fractions; every pair belongs to a normal set or not", "by hand, instances K01 K02"),
 ("p014 r27-r29", "So 1)-7) can be cut loose from the definition and laid down as an axiom system of its own", P, "-", "by hand"),
 ("p014 r29-r30", "Conversely the preceding considerations reduce 1)-7) to the axioms of the theory of magnitudes: the measures of any system of magnitudes satisfy them", P, "6a) beside 6**) on page 12 (R029)", "by hand"),
 ("-", "What is obtained is a consistency relative to the subsets of the number series as a system of things, a postulate of page 27, not a finite one", S, "consistency from a system of things that satisfies the axioms (p068, p070)", "by hand"),
 # R106
 ("p052 r16-r18", "The paradoxes show that not every collection is a set, if every set is a thing", P, "-", "program K03"),
 ("p052 r20, p053 r01-r04", "Restrictions: 1) things with a predicate form a set only if all lie in some set already; 2) sets are united only if they are the elements of a set", P, "-", "by hand"),
 ("p052 r19", "One sees that these restrictions are enough to avoid the paradoxes", P, "that nothing else leads to a contradiction; no reason is given", "not checked"),
 ("-", "Each contradiction of pages 39-41 turns into a theorem 'there is no such set': Russell's set, the totality of all things, the representatives of all numbers with their union V", S, "Cantor's theorem (p039) with axioms 2), 3), 4)", "by hand, K03 K04"),
 ("-", "Read as permissions only, with uniqueness and 1a), the two restrictions hold in the world whose one thing is the null set, so they are consistent", S, "-", "program K05"),
 ("-", "All axioms of pages 53-54 except 5) hold of the numbers if 'x is element of y' means 'digit x of y in the scale of 2 is 1'; they are consistent if number theory with quantifiers is", S, "induction for formulas with quantifiers; no trace of this interpretation in the lecture", "by hand, small cases K06"),
 ("-", "With 5) no proof is given: that a system satisfies Zermelo's axioms is no easier to see than for the number axioms or the reals", L + " (p108)", "-", "not checked"),
 # R225
 ("p116 r06-r27", "Order of the numbers from the recursion for d(a,b): laws of the difference and comparability", P, "the laws of addition", "by hand, small cases K12"),
 ("-", "With induction: exactly one a is the least number with A, or 0 if there is none; kappa_a Aa names it, Ab -> A(kappa_a Aa), and equal extents give equal kappa", L + " (p084, p097)", "excluded middle for (Eb)Ab, and induction on a formula with quantifiers; both are in the calculus", "small cases K07 K13"),
 ("-", "In a proof with the unrestricted epsilon put kappa for every epsilon, inner terms first; its axioms become proved formulas, inference and induction stay as they are; only restricted epsilons remain", S, "induction on the nesting of the epsilon terms", "by hand"),
 ("p116 r02-r03", "The given procedure changes the proof into one that no longer uses the last epsilon: B(eps) becomes (Ea)(Aa & Ba)", P, "-", "by hand, K08 K09"),
 ("p116 r03", "So all epsilons can be removed one after another", P, "induction on the number of introduced epsilons", "by hand"),
 ("-", "The end formula 0 unequal 0 has no epsilon and is not touched: a contradiction with the unrestricted epsilon gives one in number theory with quantifiers and induction, by a finite procedure", S, "-", "by hand"),
 ("-", "Number theory with quantifiers and induction gives no contradiction: replace 'all' and 'there is' in the end piece by finite members, then go on above the obstacle", L + " (p091 r23 - p092 r25)", "that the terms of the end piece serve above the obstacle as well; false", "program K10 K11: the step fails"),
 ("p116 r04-r05", "With this we have at once the consistency proof for the unrestricted epsilon", P, "the consistency of number theory with quantifiers and induction, for which it relies on the failing step", "by hand"),
 ("-", "Added as a principle, that consistency makes the conclusion follow; Gentzen (1936) proves it with transfinite induction up to epsilon_0, and for addition without multiplication Presburger (1929) gives it finitely", S, "Gentzen 1936, Presburger 1929, both from memory; neither is in the lecture", "not checked"),
]
with open(f"{H}/steps.tsv", "w", encoding="utf-8") as f:
    for i, s in enumerate(steps, 1): f.write("\t".join((f"S{i}",) + s) + "\n")
ch = [
 ("116", "r05.3", "keep", "unbeschränkte", "88", "small down-stroke with foot at the start, the un- of 'unendlich' in the gallery; then the b-sch-n body of 'beschränkungen' on page 52 r19; crossed t at the end", "without un- the row would speak of the restricted epsilon and claim much less; the prefix is there"),
 ("116", "r05.4", "keep", "$\\varepsilon_a \\mathfrak{A}a$", "97", "epsilon, small a, German capital A, a, full stop", "no condition Sol stands beside it"),
 ("116", "r04.6", "keep", "wf.-beweis", "93", "Latin Wf with full stop and hyphen, inserted above the outline for 'beweis' and joined to it by a line", "a consistency proof is claimed, not only the removal"),
 ("116", "r03.4", "keep", "darf", "85", "small raised closed loop as in the gallery and page 117 r13; 'wird' is an open c, as at the end of the same row", "the last epsilon is no longer admitted"),
 ("116", "r03.3", "open", "benutzen", "60", "stem b-n and long looped tz as in 'benutzung'; the ending is not written", "infinitive or participle; the sense is the same"),
 ("116", "r03.2", "keep", "mehr", "90", "last stroke thick and falling, without the flat foot of 'man' in r08", "no longer"),
 ("52", "r19.11", "open", "genügt", "55", "short slash, small x-form, long rise with a falling stroke, no t; the gallery has this outline for 'genügt' and for 'genügen'", "plural subject wants 'genügen'; either way the sufficiency is asserted"),
 ("52", "r19.10", "keep", "beschränkungen", "90", "beginning b-sch-n, then -ung with a second hook below", "both restrictions together are said to be enough"),
 ("14", "r29.5", "keep", "möglich", "95", "long shallow curve with a small point near the end, as the cutting in the gallery; exclamation mark after it", "the page says that such a system can be set up; it has no word for freedom from contradiction"),
 ("14", "r29.2", "keep", "selbstständiges", "82", "s-loop with raised stroke, tall st-stem, final loop; no point as in 'unabhängig'", "a system of its own, not independence of the axioms from each other"),
]
with open(f"{H}/changes.tsv", "w", encoding="utf-8") as f:
    for c in ch: f.write("\t".join(c) + "\n")
nchk = 13
v = ("argue", "gap", "76", "hand proof, steps computed",
     "R225: fails as written; R040: stated, proof supplied by a reader; R106: stated, tested only", "-", str(nchk),
     "Page 116 proves the unrestricted epsilon for numbers consistent only relative to number theory with quantifiers and induction, whose consistency fails at the step above the obstacle on page 92; page 52 states the sufficiency of the two restrictions without proof; page 14 is right once the proof that the normal sets satisfy 1)-7) is written out, but only relative to the totality of these sets.")
open(f"{H}/verdict.tsv", "w", encoding="utf-8").write("\t".join(v) + "\n")
n = [sum(s[2].startswith(k) for s in steps) for k in (P, S, L)]
tac = sum(s[3] != "-" for s in steps)
print(len(steps), "steps: page, supplied, lecture =", n, "; use something unnamed:", tac)
