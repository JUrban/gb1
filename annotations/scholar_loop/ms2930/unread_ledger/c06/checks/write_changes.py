import os
D=os.path.dirname(os.path.abspath(__file__))+"/../"
X={"page021":[("r19.1","change",r"$((A \seq B) \seq A) \seq A$",98,"two opening brackets, A arrow B, bracket, arrow A, bracket, arrow A; same line as page 24 r17","L08")],
"page022":[("r05.1","change",r"$(A \seq (B \seq C)) \seq (B \seq (A \seq C))$",98,"numeral I and the brace at the left belong to the group; the formula stands alone on the third line of the brace: A arrow (B arrow C), long arrow, (B arrow (A arrow C)); all letters clear","L10"),
("r12.1","doubt",r"$(A \seq B) \seq ((B \seq A) \seq (A \sim B))$",98,"last letter is B with its stem and two bows, like the first B of the row; no C (he writes C with a loop at the top and one below)","L13")],
"page023":[("r16.1","doubt",r"$(\frP_1 \seq (\frP_2 \seq \dots \seq (\frP_k \seq \frP_h)$",90,"index before the last arrow is the k of r13 and r18; the last index is written over an earlier letter and has the arch of the h of r18, no k; an opening bracket stands before P_1; only one bracket is closed","L23")],
"page024":[("r24.1","change",r"$A \& w = A \lor f = A$",98,"A & w, equality sign, A v f with the long f, equality sign, A","L35"),
("r28.3","change",r"$u \lor (u \seq f) = u \lor f = u$",98,"u v (u arrow f), equality sign, u v f, equality sign, u; the full stop after it is outside the formula","L40")]}
for p,r in X.items(): open(D+p+"/changes.tsv","w").write("".join("\t".join(map(str,x))+"\n" for x in r))
