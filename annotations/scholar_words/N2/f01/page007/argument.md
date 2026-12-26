The page lists the laws of arithmetic in an order in which each can be proved by induction, then defines "smaller" and divisibility. Rules used: a+1 = a', a+n' = (a+n)', a·1 = a, a·n' = a·n + a. The letter in brackets on the right is the induction variable.

- F1, associativity of the sum, induction on c: a+(b+c') = (a+(b+c))' = ((a+b)+c)' = (a+b)+c'. Goes through.
- F2, 1+a = a+1, on a: 1+a' = (1+a)' = (a+1)' = a'+1. Goes through.
- F3, a+b = b+a, on a: the start is F2; a'+b = a+(1+b) = a+(b+1) = (a+b)' = (b+a)' = b+a'. Goes through with F1, F2.
- F4, a·(b+c) = a·b+a·c, on c: the start is the rule for a·b'; the step uses F1. Goes through.
- F5, a·(b·c) = (a·b)·c, on c: a·(b·c+b) = a·(b·c)+a·b by F4. Goes through.
- F6, 1·a = a·1, on a: 1·a' = 1·a+1 = a+1 = a'. Goes through.
- F7, a'b = a·b+b, on b (not a): a'·b' = a'b+a' = (a·b+b)+a' and a·b'+b' = (a·b+a)+b'; equal by F1, F3. The added term must be b.
- F8, a·b = b·a, on a: the start is F6; a'b = a·b+b = b·a+b = b·a' by F7. Goes through.
- F9, (b+c)a = b·a+c·a: F4 with the factors exchanged by F8, no new induction ("directly").
- F10 to F16: a is smaller than b if there is a c with a+c = b; written a<b. F17 to F19: transitivity.
- F20 to F23: never a<a. Start: 1+c = c+1 = c' (F2) is never 1, so not 1<1.
- F24 to F29: step from a to a', by contraposition: a'+c = a' gives c+a' = a' (F3), (c+a)' = a' (sum rule), c+a = a (axiom 3), that is a<a. The primes in F25 to F27 are all needed, and F28, F29 must have none.
- F30, F31: least number, by induction on n: every set of numbers that contains n has a least number; the same n in both places.
- F32 to F39: a divides b if there is a c with a·c = b; parallel to a+c = b, with a product. F40 to F47: reflexivity and transitivity (a, b; b, c; a, c).

Every formula is well formed, agrees with its neighbours, and its step goes through; no formula is unread, so expectations.tsv is empty.
