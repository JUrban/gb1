# Page 18: argument (last version, after 3 rounds)

**S1** (r00-r02) `holds`. First way, from axiom 7.): to the normal set N of p. 17 belongs a real G such that (m/n) < G if and only if (m,n) is in N.

**S2** (r02-r03) `holds` (proof only claimed: "one easily sees"). G is the upper limit of M.
Reconstruction. (a) No A in M exceeds G: if A > G, choose a fraction with G <= (m/n) < A; then (m,n) is in N, so (m/n) < G, contradiction. (b) G is the least such number: if G' < G, choose (m/n) with G' <= (m/n) < G; then (m,n) is in N, some A in M has A > (m/n) >= G', so G' is exceeded.

**S3** (r04-r05) `holds`, with a term not defined before. Second, simpler way: if the real is DEFINED as a normal set, N itself is the number G. The ink has "Normalfolge" in r04, while r05 and everything else speak of the Normalmenge: `slip?` or loose usage; the meaning is not in doubt.

**S4** (r06-r10) `holds`. The members of M are then themselves normal sets, and G is the set obtained from them by the process of union: (m,n) is in G iff it is in one of the normal sets occurring in M. Agrees with p. 17 S8, because A > (m/n) iff (m,n) is in A.

**S5** (r11-r15) `holds` (was `gap`: a sign unread). Third way, dual fractions. Each real of M is developed as A = a0, a1 a2 a3 ... with a0 any whole number (**possibly 0**) and a_n = 0 or 1 (n = 1, 2, ...). The bracket is needed because the "whole numbers" of this lecture begin with 1 (pp. 14, 16).

**S6** (r16-r17) `holds`. The dual fraction b0, b1 b2 ... of the upper limit: b0 is the greatest among the numbers a0, the one that occurs in M. It exists because M is bounded.

**S7** (r18, r20-r21) `holds`. b_{n'} = 0 if a_{n'} = 0 for all fractions in M with a0 = b0, ..., a_n = b_n; otherwise b_{n'} = 1.
Check: by induction each beginning b0, ..., b_n is the greatest beginning, in lexicographic order, of a member of M. Hence no member exceeds b, and any smaller fraction differs from b first at a place where a member of M already exceeds or equals it with 1 against 0. The period 0 does not arise: if b_n = 1 and all later digits were 0, the member with this beginning has a later digit 1 (its own period is not 0), and at the first such place the rule gives 1. Bernays does not mention this point.

**S8** (r21-r23) `holds`. How to bring this definition formally into the form of a recursion will be considered later. (Taken up on pp. 27-28, where "there is among the dual fractions of M ..." becomes the problem.)
