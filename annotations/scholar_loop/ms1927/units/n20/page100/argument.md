# Page 100 (his 106): choice for functions; well-ordering of a set of numbers

S1 (r01) `holds`. Choice axiom for functions: A g -> A(eps_f A f), A a variable for predicates of functions (the "function-function variable" announced at the end of p. 117).

S2 (r02-r03) `holds`. Axiom of equality of choice: (g)(A g <-> B g) -> (a)((eps_f A f)(a) = (eps_f B f)(a)). Equality of functions is expressed by equality of all values.

S3 (r04) `holds`. For numbers this second axiom is dispensable: it was proved on p. 98 from the minimality axiom.

S4 (r05-r10) `holds`. An ordering of a set M of numbers is coded by one function f(a,b):
 f=0 if a or b is not in M; f(a,a)=1 if a in M; f(a,b)=2 if a precedes b; f(a,b)=3 if a follows b (a, b in M).
 `gap`, harmless: the laws of order (transitivity, f(a,b)=2 <-> f(b,a)=3, f(a,b)=1 only for a=b) are not written as formulas; f "is an ordering" is presupposed.

S5 (r11) `holds`. A set of numbers is a function with values 0 (not a member) and 1 (member).

S6 (r12-r17) `holds`. h is a segment of the ordering f, A(h,f), if h(a)=1 -> f(a,a)=1 and h(a)=1 & f(a,b)=3 -> h(b)=1, with h(a)=0 v h(a)=1. The free a, b are meant generally.

S7 (r18-r24) `holds`. f is a well-ordering if (h){A(h,f) & (Ea)(h(a)=0 & f(a,a)=1) -> (Ea)(b)(h(b)=0 & f(b,b)=1 <-> (f(a,b)=1 v f(a,b)=2))}: every proper segment has a first element after it.
 Equivalence with the usual definition (reconstructed): for a non-empty subset S let h be the members before all of S. h is a proper segment; its first outside element a is <= every s in S; since a is not before all of S, some s <= a; so a = s is the least element of S. The converse is immediate.

S8 (r25) `holds`. Restatement in words: on every segment (that is not the whole) follows a first element.
