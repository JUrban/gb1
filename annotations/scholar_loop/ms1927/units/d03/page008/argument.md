# Page 8

S1 (r00-r07, r09). First remark. With < as the basic relation one has axioms, for example [r01.13 open: "zb"/"zu"], as follows:
 1) never a<a; 2) a<b and b<c give a<c; 3) there is a number, and to every number a greater one; 4) every set of numbers has a least number; 5) every set of numbers, all of whose numbers are smaller than some given number, has a **greatest** number (r09.15; the chain had "letzte"). **holds** after the change

S2 (r08, r10). In both cases, 4) and 5), non-empty sets are meant. **holds** (without this 4) and 5) would be false for the empty set)

S3 (not said in the text, my check). The axioms characterise the order type omega. 4) on {a,b} with 1), 2) gives comparability, so the order is a well-ordering; 3) says no last element; if there were a limit element g, the set of numbers below g would be bounded and non-empty, and by 5) would have a greatest element, which is impossible for a limit. A well-ordering without last element and without limits is omega. Bernays only says which axioms hold more generally (S4).

S4 (r11-r12). Bracket: 1), 2) hold for every ordered set, 3) for every infinite ordered set, 4) for every well-ordered set.
 The middle claim is not true as it stands: the negative integers, or omega+1, are infinite ordered sets with a greatest element. True is the converse: an ordered set with 3) is infinite. The ink has "unendliche" (r11.13). **conflict, kept: slip or loose expression of the writer.** 5) is not mentioned: it is the axiom proper to the number series.

S5 (r13-r14). Second remark. Starting from the first axiom system (successor and induction, p. 5) the relation < can be introduced in yet another way than by "there is c with a+c=b" (p. 7). **holds**

S6 (r15, r17, in square brackets). Either by "implicit definition", adding axioms, < being a new basic relation: never a<a; a<a'; a<b and b<c give a<c. **holds**
 My check that these fix <: by induction on c, a<a+c. Conversely let a<b. If not b = a+c, then by comparability b=a or a=b+d, so b<a, and in both cases a<a, contradiction. So the new relation is the old one.

S7 (r18-r19). Or by explicit definition with the help of recursion. **holds**, carried out only in the cancelled lines and in exercise 3.

S8 (r19-r22, cancelled). First attempt: delta(1)=1, delta(a')=a (predecessor); delta(a,1)=delta(a), delta(a,b')=delta(delta(a,b)). So delta(a,b) = a-b if a>b, but it stops at 1. Then a=b+1 and a<=b both give 1, and < cannot be read off as "= first number". This explains the cancellation and the next sentence. (The explanation is mine.)

S9 (r23-r24). For the latter purpose [r23.2, changed from "verfahren"] it is an advantage to let the number series begin with 0. **holds** after the change

S10 (r25-r28). Exercises: 1) what are our first axioms if one begins with 0? 2) what are then the definitions of a+b, a·b, a<b? 3) how can one define by recursion the function delta(a,b) which is 0 if a<=b and otherwise a-b? **holds**
 Solution (mine): delta(0)=0, delta(a')=a; delta(a,0)=a, delta(a,b')=delta(delta(a,b)). Then a<=b iff delta(a,b)=0, and a<b iff delta(b,a) is not 0: the explicit definition announced in S7. In 2) a+0=a, a·0=0, a·n'=a·n+a, and a<b needs c different from 0 (or a+c'=b).
