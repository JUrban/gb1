# Page 124: argument

S0 (struck row above r01, seen on the overview only). "Ohne Anwendung der Identitaet laesst sich definieren:" (my reading, struck out). It explains why Ord comes first: it needs no identity. Status: holds.

S1 (r01). Ord A(x,y) = (x) not-A(x,x) & Trans_{x,y} A(x,y): irreflexive and transitive, that is a strict partial order. A lone "&" stands under the right side: a third member was begun and not written. Status: holds as a definition; "Ordnung" in the usual sense also wants connexity.

S2 (r05, inserted into r06). & (x)(y)(x = y v A(x,y) v A(y,x)): connexity, set by an insertion mark after Ord_{x,y} A(x,y) in the definition of the cut. It uses identity, which is why it is kept out of Ord. The letter A is written over another letter, it seems Y: the clause was first copied from p. 122. Status: holds.

S3 (r02-r08). Definition of the cut. S(B,C;A), "B, C bestimmen einen Schnitt fuer die Ordnung A", is equivalent to the conjunction of
 (a) Ord_{x,y} A(x,y), (b) connexity, (c) (Ex)B(x), (d) (Ex)C(x), (e) (x)(B(x) ~ not-C(x)), (f) (x)(y)(B(x) & C(y) -> A(x,y)), (g) (x)(y)(C(x) & A(x,y) -> C(y)).
Status: holds; brackets close. B is the lower, C the upper class.
Reconstruction: (g) follows from (a), (e), (f). Let C(x), A(x,y) and suppose not C(y). Then B(y) by (e), A(y,x) by (f), A(x,x) by transitivity, against irreflexivity. So (g) is redundant (also checked by machine for domains up to 4). The same clause stands on p. 122.

S4 (r09-r10). Infinity, first definition: (EY)[Ord_{x,y} Y(x,y) & (x)(Ey)Y(x,y)]: there is a strict partial order without a last element. This is the formula of p. 120 written with Ord. Status: holds. Reconstruction: in a finite non-empty domain start anywhere and pass to a greater element; by transitivity and irreflexivity no element returns, contradiction. In an infinite domain take the order of a countable part followed or preceded suitably (see S9), which needs a countable infinite part, hence a weak form of choice.

S5 (r11-r13). Infinity, second definition: (EY)(Umkeind_{x,y} Y(x,y) & (x)(Ey)Y(x,y) & (Ey)(x) not-Y(x,y)): a one-one mapping of the domain onto a proper part (Dedekind). Status: holds. It repairs p. 120, where the text announces a one-one mapping but the formula has transitivity instead of Umkeind.

S6 (r14-r15). "Die Forderung kann so abgeschwaecht werden, dass sie sich ohne Anwendung der Identitaet ausdruecken laesst." Status with the transcribed "abgesprochen": conflict (no sense, and what follows is a weaker condition). Holds with "abgeschwaecht".

S7 (r16-r17). Instead of Umkeind Y(x,y) only: W: (x)(y)(u)(v)(Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y)). Only bound variables, no "=". Status: holds, and it is weaker than Umkeind.
 Umkeind implies W: from Y(x,u) & Y(y,u) follows x = y, so Y(v,x) gives Y(v,y).
 The converse fails: on pairs (n,i), i = 0,1, let Y join (n,i) with every (n+1,j). W, totality and the missing predecessor hold, Umkeind does not.

S8 (claim left without proof: the weakened definition still defines infinity). Reconstruction. Let Y satisfy W, (x)(Ey)Y(x,y) and let e have no predecessor. Write P(x) for the set of predecessors of x. W says: x and y with a common successor have P(x) = P(y) (use it twice, with x and y exchanged). Call x, y equivalent if P(x) = P(y). If P(u) is not empty, all its members lie in one class, and this class depends only on the class of u. So "class of u -> class of the predecessors of u" is a mapping g, defined on every class but that of e. By (x)(Ey)Y(x,y) every class is a value of g. Hence the set of classes without one member is mapped onto the whole set of classes, which is impossible for a finite set. So there are infinitely many classes and infinitely many things. Checked by machine: no Y of this kind for 1, 2, 3, 4 things. Conversely an infinite domain satisfies the second definition (with a weak form of choice) and hence the weakened one.

S9 (r18-r23, footnote to S5). The passage from the second definition to the first is the same as introducing the concept "<" in Dedekind's number theory. Status: holds; reconstruction: let f be the one-one mapping, e not a value of f, N the chain of e (p. 125), K(z) the chain of z. For x, y in N put x < y if y is in K(f(x)).
 Transitive: y in K(f x), z in K(f y), and K(f y) is part of K(f x).
 Irreflexive on N by induction: e is not in K(f e), whose members are all values of f. If f(x) were in K(f f x) = f[K(f x)], then f(x) = f(w) with w in K(f x), so x = w, against the hypothesis for x.
 No last element: x < f(x). For the first definition an order of the whole domain is needed: put in addition every thing outside N below every thing of N. This last step is mine; the text does not mention things outside N.

Order of the footnote on the paper: the word r19 (between the lines) is "gleichbedeutend", already typed as r20.9. Below it a word is struck (r21) that looks like "Einfuehrung", written again after "mit der".
