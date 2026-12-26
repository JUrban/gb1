import os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = {
"page080": [
 ("r07.2","change","assoziatives","90","removes the question mark: long flat start, a round loop, then the tall final stroke; a different outline from the law named in r08","L02"),
 ("r08.2","change","kommutatives","92","removes the question mark: high hook, small waves, tall final stroke; recurs in page 81 r07","L03")],
"page081": [
 ("r07.2","change","kommutative","90","removes the question mark: the same outline as in page 80 r08 (high hook, small waves, tall final stroke)","L13"),
 ("r09.3","change",r"${\it Pu}(x), {\it Gr}(x). {\it Inc}(x,y)$","95","after the full stop of the heading: Pu (x), comma, Gr (x), full stop, a gap, Inc (x,y); the c of Inc is overwritten heavily","L14"),
 ("r14.1","doubt",r"$(x)(y)({\it Pu}(x)\,\&\,{\it Pu}(y) \seq (Ez)({\it Inc}(x,z)\,\&\,{\it Inc}(y,z)))$","97","the second predicate has the same tall P with roof and small u as the first, not the round G of r09 and r13; the letter after E is a z with two horizontals like the z in (x,z); three closing brackets at the end","L17, L18"),
 ("r15.1","change","$(z)(u)$","96","(z)(u) in small writing between the rows, a brace below it pointing to the gap after (x)(y) of r16","L20")],
"page082": [
 ("r09.1","change","einzählig","92","removes the question mark: a short flat wave before the outline for -zählig, unlike the looped sign in r09.4","L26"),
 ("r11.5","change","dreizählig","90","removes the question mark: a small open e-like hook before the outline for -zählig, unlike the looped sign with cross-stroke in r11.2","L27")],
"page083": [
 ("r02.2","change","$A_1, B_2, B_{12}$","97","A with index 1, comma, B with index 2, comma, B with index 1 2 (a speck between the digits, no clear comma)","L30"),
 ("r06.1","change","$A, B, A_1, B_1, B_2$","97","five letters with commas: A, B without index, A index 1, B index 1, B index 2; then the sign for usw and dots","L31"),
 ("r18.1","change",r"$A_1\,\&\,A_2 \seq A_2$","97","below r17 in the same italic capitals: A index 1, &, A index 2, arrow, A index 2 (the last index with the foot of a 2, against the plain 1 in r17)","L41")]}
for p, L in C.items():
    open(f"{H}/{p}/changes.tsv", "w").write("".join("\t".join(x) + "\n" for x in L))
