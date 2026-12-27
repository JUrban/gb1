import os
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = [
 ("S1","yes","p020-p021 text","yes","yes"),
 ("S2","yes","p021 text","yes","in part: p021 says, hedged, the axioms of number theory (induction included, via the insert), not the first three only"),
 ("S3","yes","p031 r03-r08 (two premises)","no: the reason it suffices is S4, given next","yes"),
 ("S4","yes","p031 r08-r10: successive appending, premise used at each","yes","yes"),
 ("S5","yes","p021 text","yes","yes"),
 ("S6","yes","longest member of a finite stock","yes: for a nonempty stock, which every stage that holds 1 is","in part: the conclusion is on p021, the longest-member reason is not"),
 ("S7","yes","p021, p022 r00-r06","yes","yes"),
 ("S8","yes","p022-p025 rows","yes","yes"),
 ("S9","yes","cites the line before (hence)","no: needs S5-S7 as well as S8; all are there","yes"),
 ("S10","yes","p025 r10","no: needs S11, given after it","yes"),
 ("S11","yes","assumed totality; argument for a given numeral","yes","in part: p021 says the principle must be added to get number theory in usual form"),
 ("S12","yes","interchanges; stock of numerals unchanged","no: needs S13","yes"),
 ("S13","yes","a further b would repeat a number","no: excludes m>k only; m<k needs the two arrangements exchanged (or the left-over thing)","-"),
 ("S14","yes","successors and a non-successor give k+1 things; S12/S13","yes: only the direction m>k is used","-"),
 ("S15","yes","S14","yes","yes"),
 ("S16","yes","p013 or p009 axioms; S12, S13","yes","in part: p009 itself says that from 1) each magnitude has a greater one"),
 ("S17","yes","p069 r10-r11; S16","yes","yes"),
]
with open(os.path.join(TOP,"steps.tsv"),"w") as f:
    for r in rows: f.write("\t".join(r)+"\n")
line = ["stands, with a gap","80","S13","yes","3","8",
 "The argument holds; S13 treats only one of the two length cases (closable by exchanging the arrangements), the account of the page drops the point of p024 r13-r15, and the case made for the inserted word on p031 r07 fails because the page's 'following' numeral already fixes the successor.",
 "yes",
 "no: R058 proved on the page for the never-exhausted clause only; its finite-domain clause is not on p021 or p025 (stated on p069, proof supplied by a reader)"]
with open(os.path.join(TOP,"referee.tsv"),"w") as f: f.write("\t".join(line)+"\n")
