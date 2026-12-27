# R287: the struck variant of page 122 (r11-r15)

**Item.** Decide whether the struck formula is satisfied by "exactly the cycles through all things".

**Outcome.** Refuted as the table words it. It holds on finite domains. On a countably infinite domain the successor on the integers also satisfies the formula, and it is no cycle. So the formula says "the domain is at most countable", not "finite" and not merely "cyclic mapping".

## The formula

(EY)[ Y and its converse are functions & (U)(V){ (Ex)U(x) & (Ex)V(x) & (x)(U(x) ~ not V(x)) -> (Ex)(Ey)(Y(x,y) & ((U(x)&V(y)) v (V(x)&U(y)))) } ]

(r11, r13, r15; r14 is the first writing of r15). The sign F_{x,y} is taken as "to every x exactly one y". Page 121 r07/r11 writes F(Y) over (x)(Ey)Y(x,y) & uniqueness. So Y is a one-to-one mapping s of the domain D (not empty) onto itself. The row photograph of r15 shows the "v" between the two brackets.

## Proof of the true statement

**Claim.** Y satisfies the body exactly if Y is (the graph of) a bijection s of D with D = { s^k a : k an integer }.

1. U and V form a division: V = D - U with U neither empty nor D. A crossing pair is an x with exactly one of x, s x in U (K02 checks the consequence on finite domains).
2. So the second clause says: the only sets U with (x in U <-> s x in U) for all x are the empty set and D.
3. *Only if.* Take a in D and O = { s^k a }. Then x is in O exactly if s x is. O is not empty, so O = D.
4. *If.* Let D = O, U as in step 2 and not empty. Take b = s^i a in U. By induction upward and downward from i, every s^k a is in U. So U = D.

**Classification.** k -> s^k a maps the integers onto D, so D is at most countable.
- If the map is one-to-one, D is countably infinite and s is the successor on a copy of the integers.
- If s^i a = s^j a with i < j, then s^(j-i) a = a because s is one-to-one. With n the least such positive number, D = {a, ..., s^(n-1) a}, all different: a single n-cycle.

**Consequences.**
- n things: the satisfying Y are the (n-1)! cycles through all things (a cycle is fixed by the order of the other n-1 things after a). K01 confirms this on the literal formula for n = 1..4.
- Countably infinite D: satisfiable. Carry the successor of the integers over by a bijection. No finite cycle exhausts D.
- Uncountable D: not satisfiable (D would be countable).

## The countermodel

D = integers, Y(x,y) iff y = x+1. Y and its converse are functions. A division without a crossing would satisfy U(x) <-> U(x+1) for all x, so U would be constant, against both classes being non-empty. K03 searches the states of all finite segments of such a word: none contains both classes. That a two-way infinite word with both classes has such a segment is the one step by hand.

## The ink and the scope

No reading is at stake. The symmetric "v (V(x)&U(y))" is what lets the infinite case in. With U(x)&V(y) alone the integers fail (take U = the numbers >= 0; K04), while finite models stay the same (K05). The table's wording would fit that one-way formula on all domains; the page has the two-way one.

The formula is therefore a correct second-order expression of "at most countable" without any order. It is satisfiable in the same domains as r02-r06 (R286: finite, or order types w, w*, w*+w). Page 122 states nothing about the struck formula, so this is no fault on the paper. Why he struck it is not shown. The first reader's outline (first/unit.md) already recalls "also at most countable"; the table dropped that. The c29 proofs.md section 12 gives only the finite count.

The scribbled member (x) not Y(x,x) would exclude only the domain of one thing (K06).

## Proposed table change

R287 as worded: *fails as written* (the wording is the reader's, not Bernays's). Replacement statement: "Y is a one-to-one mapping of the domain onto itself with a single orbit: a cycle through all things, or in a countably infinite domain the successor on the integers; satisfiable exactly in the at most countable domains." With that wording: *stated, proof supplied by a reader*.

## Open

Nothing mathematical for this item.
