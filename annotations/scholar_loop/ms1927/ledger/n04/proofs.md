# Proofs and arguments of pages 30-33, with their ledger lines

## Page 030: the cancelled sheet, definition by abstraction (all struck; no valid text)

**A. Predicates from a relation** (r02-r05). From A(x,y), e.g. x < y, a predicate A(x,c) arises by giving one place a fixed value.
1. The property obtained is "smaller than c": L01.
2. It is said to come from fixing x: L02 FAIL. It comes from fixing y.

Verdict: *fails* in one letter, on the paper. The ink has x. The struck first version (r03, and in r05 a struck phrase ending in x_0) fixed x correctly; when he went over to c in the second place, the x stayed.

**B. Kinds of a characteristic** (r06-r11). If the predicates A(x_0, .) are the kinds of one characteristic, any two are equivalent or exclude each other.
1. Exclusion: L03.
2. If A(x',y) and A(x'',y) hold for one y, then A(x', .) and A(x'', .) are equivalent: L04.

Verdict: *complete in substance*; the end of the sentence (r11) was reworded and struck, so the conclusion in step 2 is supplied, not read.

**C. The converse** (r12-r14). If A is symmetric and transitive, the A(x,u) are the kinds of a characteristic, and A(x,y) iff x and y agree in it.
1. The kinds are equal or disjoint: L05. (A(p,y), A(q,y) give A(p,q); hence A(p,z) iff A(q,z).)
2. A(x,y) iff x and y have a common kind: L06. (From left to right take u = y; A(y,y) follows from A(x,y).)
3. Every thing that stands in A to something has a kind: L07. For every thing whatever, reflexivity would be needed.
4. First place or second place fixed makes no difference: L10.

Verdict: *complete as read*, if the two unnamed properties are symmetry and transitivity. L08: of the three usual properties only this pair works. The proof itself is not on the page.

**D. The two cases compared** (r15-r18). A given characteristic yields such a relation: L09. *Complete as read.*

**E. Examples** (r18-r24). Parallel lines and direction: L11, for finite planes, a line counting as parallel to itself. Cardinal number: L12, for 4 things. *Consistent as read*; the page gives no proof.

## Page 031: induction for a given numeral

**Statement.** Let P be a predicate on numerals and z = 11...1 a given numeral. If P(1), and P(n) implies P(n1) for every numeral n, then P(z).
1. It suffices to know the two conditions (r06-r08): L14; both are needed.
2. z has been built from 1 by appending 1 (r08-r09): L15, L16.
3. At each appending the second condition gives P for the numeral obtained (r09-r10): L15, n-1 uses for n strokes.

Verdict: *complete as read.* It is a proof for each given z, not for a totality of numerals.

## Pages 031-032: the cardinal number does not depend on the order

**Definition** (031 r15-r18). Number the things 1, 11, ...; the numeral used last is the number of things: L17, L19.

**Theorem** (031 r18-r20). If a_1, ..., a_k and b_1, ..., b_m are two arrangements of one concrete totality, each thing occurring once, then k = m: L18, L20.
1. From any arrangement one passes to any other by successive interchanges (031 r21-032 r01): L21; proved by 2-5.
2. If a_1 differs from b_1, interchange them; b_1 gets 1, a_1 gets the number b_1 had (032 r01-r04): L22.
3. The same for the thing which now has number 2 and b_2, and so on (032 r03-r05): L22, L23. Number 1 is not touched again, because b_2 differs from b_1; the page does not say this.
4. The stock of numerals used stays the same (032 r05-r06): L24.
5. The procedure ends, since one after the other b_1, b_2, ... come to their right place and the totality is concrete (032 r06-r10): L25, L27.
6. At the end b_m has the last number, and the stock is still 1, ..., k; so m = k: L26.

Verdict: *gap at step 6*: the conclusion is not written. It follows from steps 4 and 5 as read (L26), so nothing further has to be assumed.

## Page 033: Dedekind's definitions (no theorem)

1. A set is infinite iff a one-one map takes it onto a proper part of itself (r20-r21): no finite set of up to 6 things satisfies this (L29), both qualifying words are needed (L30), and the successor behaves as required as far as computed (L31).
2. A totality K of things of a system is a chain with respect to phi iff a in K implies phi(a) in K; phi need not be one-one (r22-r24): L32. The direction from a to phi(a) is the one page 034 needs: L33.

Verdict: *consistent as read.*

## The account in lecture/lecture.md

Nothing computed contradicts it. Its remark that the proof on page 032 stops one sentence short is confirmed, and L26 shows that this sentence follows.
