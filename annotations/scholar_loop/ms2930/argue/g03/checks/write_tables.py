P='on the page';S='supplied'
st=[
("p97 r01-r04; p98 r08","Every formula may, as far as satisfiability goes, be replaced by one with all universal signs before the existential ones, so the example stands for all","from the lecture (pp. 95-97)","that satisfiability is kept in the same domain","program K06, by hand"),
("p98 r09-r13","(x)(y)(z)(Eu)(Ev)A is satisfied by definite functions in an infinite domain and is satisfiable in no finite domain",P,"-","by hand"),
("-","If the formula is satisfiable in a finite domain nothing is to be proved; without identity it is then also satisfiable in the numbers",S,"theorem of p. 94 on larger domains","program K07, by hand"),
("p98 r15-r16","One of the individuals is taken as 1",P,"-","by hand"),
("p98 r14, r16-r18","To every triple x,y,z of things a pair u,v with A(x,y,z,u,v) true is correlated by a definite choice",P,"axiom of choice (dependent choice suffices)","by hand"),
("p98 r19-r21","The number triples are ordered by greatest number, then by the first disagreeing number",P,"-","program K01"),
("p99 r03-r07","The pair of 1 1 1 is not 1,1, since otherwise the formula would be satisfiable for one thing",P,"closing lemma S9","program K02"),
("p99 r08-r11","A new thing gets the smallest unused number, say u111 = 2 and v111 = 3",P,"-","program K05"),
("-","Closing lemma: if the pairs of all triples from E lie in E, the formula holds on E, because A has no quantifiers",S,"-","by hand, small cases K02, K03"),
("p99 r12-r17","The triples 1 1 2 to 3 3 3 are treated likewise and need at least the number 4, else the formula would be satisfiable for three things",P,"closing lemma S9","program K01, small cases K02"),
("p99 r17-r21","If 4 to k are used, the triples 1 1 4 to k k k need a further number, else the formula would be k-fold satisfiable (the page writes identisch, a slip)",P,"closing lemma S9","program K04, small cases K05"),
("p99 r22","So every whole number comes to name a thing",P,"induction along the stages","by hand, small cases K05"),
("p100 r01-r07","Phi1, Psi1, X1 have for numbers the values of Phi, Psi, X for the things named",P,"-","by hand"),
("-","Every triple of numbers comes up at some stage, and its pair is numbered p,q by then; A keeps its value, so it is true of k,l,m,p,q",S,"-","by hand, small cases K05"),
("p100 r07-r08","So Phi1, Psi1, X1 satisfy the formula in the domain of the numbers",P,"S14","by hand, small cases K05"),
]
w=lambda f,rows:open(f,'w',encoding='utf-8').write(''.join('\t'.join(r)+'\n' for r in rows))
w('steps.tsv',[(f'S{i}',)+r for i,r in enumerate(st,1)])
w('verdict.tsv',[("argue","sound with a supplement","77","hand proof, steps computed","-","p099 r21.11: identisch (kept, slip of the pen) → erfüllbar","8","The page proves on an example that a formula satisfiable, but in no finite domain, is satisfiable in the numbers; it makes the choice of pairs openly (bestimmte Auswahl) without naming the principle, dependent choice suffices, and the reason for the last step is supplied.")])
w('changes.tsv',[
("098","r18.5","keep","bestimmte","88","body of the cutting bestimmt, cross-stroke on the long up-stroke; same outline as r10.6","a definite correlation is fixed"),
("098","r18.6","keep","auswahl","87","s-shaped hook as in aus-, joined to a wide open bow ending in a thick filled loop; usw in three cuttings has a closed upper ring and no filled loop; underlined; no cutting of the word itself","one pair must be chosen for every triple"),
("098","r10.4","keep","unendlicher","88","written over Individuenbereich; starts with the hook of unendlich, then e-loop and final hook","agrees with the insertion r12-r13"),
("099","r21.11","keep","identisch","96","low wavy start, small loop, tall crossed double stroke, as in all cuttings of identisch; no long descender as erfüllbar has in r17.5","the step needs erfüllbar; slip of the pen, K04 refutes the sentence as written"),
])
n=sum(r[2]==P for r in st);m=sum(r[2]==S for r in st);l=len(st)-n-m
open('done.txt','w',encoding='utf-8').write(f'sound with a supplement; {n} steps on the page, {m} supplied, {l} from the lecture; 8 of 8 checks pass\n')
print(n,m,l)
