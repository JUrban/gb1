# Item 20: R196, R198, R199 (unit n16, pages 82, 83; page 115)

**The item.** For each of the three lines: prove it, show that it fails, or say that there is nothing to prove.

**Done.** A small proof checker (`checks/run_all.py`): instances of the stated equations and axioms, a = a where the system has it, the equality axiom and induction with a named predicate, generalisation, propositional consequence. Finite checks for existence and for one countermodel. No reading is at stake.

## R196 (page 82, r04-r13): nothing to prove

a' ≠ 0, δ(a') = a and A0 & (a)(Aa → Aa') → Ab are axioms. That δ(a') = a gives a' = b' → a = b is line R197, not this one. An extra check for the remark that axiom 2) takes the form a' ≠ 0: the other half of the old axiom (only 0 follows no number) follows. With A x: x = 0 or x = (δx)', A0 holds by 0 = 0, the step by δ(x') = x, and induction gives At (K07).

## R198 (page 82, r16-r21; page 115, r17-r21): nothing to prove

Z0, Za → Za', the relativised axioms and the premise Za & Zb are a choice of axioms. The page states no consequence of them.

The fault already recorded (S25) is confirmed (K08). Take 0, 1, 2 as numbers and 3 as a non-number; successor 0→1, 1→2, 2→1, 3→3; δ0 = 0, δ1 = 3, δ2 = 1, δ3 = 3; "=" holds on identical pairs and on (3,0), (3,2). All of r16-r21 and a = a hold, for all predicates, and 0' = 2' but not 0 = 2.

Under page 115 (premise struck, Za → a = a), Za & Zb → (a' = b' → a = b) is derivable (K09). Since a = a is now restricted, one needs Z(δ(a')): take ¬Zw as predicate in the equality axiom on δ(a') = a, which gives Za → Zδ(a'). Then substitute three times. Keeping the premise and adding Za → Zδ(a) also works (K10).

## R199 (page 82, r22-r25; page 83, r00-r09): proved by hand

Schema: y0 = a, y(n') = b(y(n), n), where a and b do not contain y; with parameters likewise. System: page 82 without Z.

**1. At most one function (formal derivation, K01, K02).** Let f and g satisfy the equations; A n: f(n) = g(n).
- A0: f0 = a = g0.
- Step: from f(n) = g(n), the equality axiom gives b(f(n),n) = b(g(n),n), hence f(n') = g(n').
- Generalise and apply induction: f(t) = g(t).

With one parameter the derivation is the same (K02). Several parameters are carried along in the same way (argument, not run).

**2. A value for each numeral (induction on the numeral, by hand).** Claim: for the numeral k there is a term t_k without y with y(k) = t_k derivable without induction. t_0 = a. If y(k) = t_k is derived, the second equation gives y(k') = b(y(k), k), and replacing y(k) by t_k gives y(k') = b(t_k, k) = t_(k+1). Three further steps each time. Checked for k = 0..30 (K03); for all k it rests on this argument. Any other value s derived for y(k) equals t_k by the equality axiom.

**3. There is such a function (in the intended numbers, by hand).** For each m there is exactly one sequence y_0..y_m obeying the equations up to m: for m = 0 it is a; it extends from m to m+1 in exactly one way. So the sequences agree where both are defined, and y(n) = the n-th term of any sequence reaching n satisfies both equations. Brute force on small cases: K05. This is an argument about the numbers, not a derivation in the system. Page 83 (r03-r06) says that this existence theorem can be formulated only later, so it is not claimed here.

**4. The remark on δ (page 83, r07-r09).** With a = 0 and b(u,n) = n the schema gives δ0 = 0 and δ(n') = b(δn, n) = n, so the axiom δ(a') = a is part of a recursion (K06).

## Status

R199: stated, proof supplied by a reader (uniqueness and the value for a numeral; existence as a formula stays announced, pages 101-102 are not in my folder). R196 and R198: no change; they are axioms.

## Open

Not examined: recursion inside the Z variant, where the restricted equality axiom would also ask that the values be numbers.
