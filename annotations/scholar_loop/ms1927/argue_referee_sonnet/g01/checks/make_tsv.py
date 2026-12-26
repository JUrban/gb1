import os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = [
("S1","yes","lecture pages 12-13; equal pairs as one","yes","yes"),
("S2","yes","page 14 r01-r02, r18-r23","yes","in part: r01-r02 and r18-r23 give 6) and 7); the list 1)-5) is on page 13"),
("S3","yes","Archimedes; cuts; difference and reciprocal sets","yes","-"),
("S4","yes","page 14 r27-r29","yes","yes"),
("S5","yes","page 14 r29-r30, pages 9-13","yes","in part: r29-r30 state the reduction; that measures satisfy 1)-7) is from pages 12-13 and not argued by the reader"),
("S6","yes","a system of things satisfying the axioms (S3, p068-p070)","yes","-"),
("S7","yes","page 52 r16-r18","yes","yes"),
("S8","yes","page 52 r20, page 53 r01-r04","yes","yes"),
("S9","not decided","nothing; the page gives no reason","no: it is an assertion without argument, as the reader says","yes"),
("S10","yes","Cantor's theorem and axioms 2)-4)","no: says each contradiction of pages 39-41 but Burali-Forti on page 40 is left out (answer.md admits it); needs an argument on ordinals","-"),
("S11","yes","the one-element world","yes","-"),
("S12","yes","digit interpretation; induction in number theory","yes","-"),
("S13","yes","page 108","yes","in part: page 108 says such a system is no easier to recognise; it does not single out 5)"),
("S14","yes","page 116 r06-r27; laws of addition","yes","yes"),
("S15","yes","pages 84 and 97; excluded middle and induction","yes","yes"),
("S16","yes","induction on nesting; S15","yes: provided the recursion equations contain no epsilon, which is not said","-"),
("S17","no","page 116 r02-r03 (the procedure of pages 93-96)","no: the form (Ea)(Aa & Ba) covers only an epsilon without parameters; bound parameters need the unfolding inside the quantifier (page 96) or at the atom","in part: r02-r03 only say the last epsilon can be removed; the formula is on pages 94-95"),
("S18","yes","page 116 r03; induction on the number of epsilons","yes: granted the removal of one epsilon in every case (S17, pages 93-96, not checked by the reader)","yes"),
("S19","yes","S16-S18; end formula has no epsilon","yes: granted S17 for parameters","-"),
("S20","yes","pages 91-92: end piece replaced by finite members","no: above the obstacle the list from the end piece does not serve (J01, J02); needs another argument (e.g. Gentzen)","yes"),
("S21","no","page 116 r04-r05","no: gives only consistency relative to number theory with quantifiers, whose proof (S20) fails","yes"),
("S22","yes","Gentzen 1936, Presburger 1929 from memory","yes: as a citation, not checked here","-"),
]
open(os.path.join(B,"steps.tsv"),"w").write("".join("\t".join(r)+"\n" for r in R))
ref = ["stands, with a gap","78","S10","in part","5","6",
"The diagnosis of page 116 (relative consistency only; the step of page 92 fails) holds, but S10 overclaims, S17 treats only parameter-free epsilons (closable by unfolding at the atom), and what is proved is weaker than what page 116 says.",
"yes","yes"]
open(os.path.join(B,"referee.tsv"),"w").write("\t".join(ref)+"\n")
