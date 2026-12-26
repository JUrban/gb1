P="on the page"; S="supplied"
st=[
("p096 r21, p097 r01-r04","Skolem's lemma in the dual form: as to satisfiability every formula may be replaced by one with all (x) in front of all (Ex); Loewenheim's theorem is announced as a consequence","from the lecture (p096 r18-r21, p097 r01-r04)","the dual is stated, not derived","program K07 (small domains); p. 96-97 are not in my photographs"),
("-","The replacement keeps the domain: (x)(Eu)(v)B holds in D for some functions iff (x)(u)(v)(Ew)[A(x,w) & (A(x,u) -> B(x,u,v))] does, A new; take for A the function (v)B; no choice","supplied","logical functions formed with quantifiers over the domain (p088 r13-r16 has them)","by hand; small cases K07"),
("p098 r09-r13","Example: (x)(y)(z)(Eu)(Ev)A(x,y,z,u,v) is satisfied in an infinite domain by definite logical functions, and is satisfiable in no finite domain",P,"that A has no quantifiers (used later; notation of p092 r04)","program K05 (the case occurs)"),
("p098 r15-r16","One of the individuals is taken as \"1\"",P,"that the domain is not empty (p068 r02)","by hand"),
("p098 r17-r18, r14, r16","To every triple x,y,z of things an ordered pair u,v is correlated such that A(x,y,z,u,v) gets the value true: \"bestimmte Auswahl\"",P,"a principle of choice; the act is named, the principle is not","by hand"),
("p098 r19-r21","The number triples are ordered by their greatest number, then by the first number in which they differ",P,"-","program K01"),
("p099 r03-r07","The pair u111, v111 of the triple 1 1 1: were both equal to 1, the formula would be satisfiable in a domain of one thing, against the assumption",P,"-","small cases K02"),
("p099 r08-r11","A new thing gets the smallest number not yet used, so u111 is called 2 if it is not 1, v111 2 or 3 if it is new; taken: 2 and 3",P,"-","program K04"),
("p099 r12-r16","The pairs of the triples from 1 1 2 to 3 3 3 are gone through, every new thing gets the smallest number not yet used",P,"-","program K01, small cases K06"),
("p099 r16-r17","At least 4 must be used, otherwise the formula would be satisfiable for three things",P,"the reason, S11","small cases K02"),
("-","If the things 1..k are closed under the correlation, the functions restricted to them satisfy the formula, because the value of a matrix without quantifiers depends only on the things put in",S,"induction on the build of the matrix","by hand; small cases K02"),
("p099 r17-r21","If 4 to k are used, the triples 1 1 4 to k k k are gone through in the same way; at least one further number is needed, as otherwise the formula would be \"k-zaehlig identisch\"",P,"erfuellbar must be meant (S13)","program K01; as written it fails, program K03"),
("p099 r21","The reason must be: otherwise the formula would be satisfiable for k things, as in r17",S,"-","by hand; small cases K02"),
("p099 r22","So by and by every whole number is used to name a thing",P,"induction over the stages","by hand; small cases K06"),
("-","Induction: after each stage exactly the numbers 1..k name k different things, by S11 the next stage uses more; and every triple of numbers has its pair named at the stage at which it comes up",S,"complete induction (as a principle of inference the lecture uses it freely, p084, p086-087)","by hand; small cases K06"),
("p100 r01-r07","With Phi, Psi, X as satisfying functions, Phi1, Psi1, X1 are defined on numbers by the values of Phi, Psi, X for the things named by them",P,"S15, that every number names one thing","by hand"),
("p100 r07-r08","Then we see that Phi1, Psi1, X1 satisfy the formula in the domain of the numbers",P,"the reason, S18","small cases K06"),
("-","For numbers k,l,m the pair of the things so named has numbers p,q; A has for k,l,m,p,q the value it has for the things, that is true",S,"-","by hand; small cases K06"),
("-","Any prefix (x1)..(xm)(Eu1)..(Eun): the same proof with m-tuples and n-tuples (m = 0: add an idle all-sign); with S1, S2 the theorem for every formula, free variables bound first",S,"induction over the number of all-signs moved (p096 r18: \"sukzessiv\")","by hand"),
("-","If the formula is satisfiable in a finite domain nothing is to be shown; without identity it is then satisfiable in the numbers too, all numbers above k behaving like 1",S,"p094 r07-r09 has the corresponding statement for k","by hand; small cases K08"),
]
with open('steps.tsv','w') as f:
    for i,(r,t,w,u,c) in enumerate(st,1): f.write('\t'.join((f'S{i}',r,t,w,u,c))+'\n')
rows=[
("p098","r18.6","keep","auswahl","88","underlined with bestimmte; an s-like stroke, a small open hook, then a larger round loop closed into a thick point; the beginning is that of auswertung (gallery, 92 r14), the closing point that of Zahl; not the outline of zugeordnet beside it","S5: what is fixed for all triples at once is a choice"),
("p098","r09.3+","doubt","$(x)(y)(z)(Eu)(Ev)\\mathfrak{A}(x,y,z,u,v)$","95","after the colon three single letters in brackets, two brackets with E, script A, five arguments, the last two running down at the edge; already on record in the unit","S3: subject of r10"),
("p099","r21.11","keep","identisch","96","low start, small loop, tall crossed end stroke without a stroke below the line; same outline as identische 98 r07; erfüllbar 99 r17 begins with a long stroke under the line and ends low; no correction","S12-S13: the argument needs erfüllbar; slip of the writer, no change of the reading"),
("p098","r14.1","keep","sodass","86","V, then the joined outline; the same V stands after zugeordnet in r18","the note belongs to the correlation of S5"),
]
open('changes.tsv','w').write(''.join('\t'.join(r)+'\n' for r in rows))
open('verdict.tsv','w').write('\t'.join(("argue","sound with a supplement","76","hand proof, steps computed","-","p099 r21.11: identisch → erfüllbar (needed by the argument, not in the ink; slip kept)","9","The numbering proof on pp. 98-100 is complete for the example and carries over to every formula by Skolem's lemma, once the axiom of (dependent) choice is added for the correlation of 98 r17-r18 and the slip identisch in 99 r21 is read in sense as erfüllbar; the bare conclusion about the numbers can also be proved without choice."))+'\n')
from collections import Counter
print(len(st),Counter(x[2][:16] for x in st))
