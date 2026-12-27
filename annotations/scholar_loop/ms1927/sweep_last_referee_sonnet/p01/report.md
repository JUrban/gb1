# Referee report on R106

**Verdict: stands, with a gap.** The consistency of the two restrictions and of the system of page 053 is right. Two sentences claim more than their stated reasons give. Neither touches the page-053 result.

## The statement

The page (052 r19 to 053 r04) says that two restrictions are enough to avoid the paradoxes, and that this is carried out axiomatically. The reader proves "no contradiction follows". This is a reasonable and disclosed reading, stronger than "the known derivations are blocked". The axioms used (uniqueness, 1a, 1b, 2 with parameters, 3, 4) match the rows of page 053. For the whole system only part is proved: with axiom 5) the result is relative to set theory, as the answer says. Hence "in part". Page 054 is not in my folder; I took axioms 5) and 6) from the results table.

## Steps

- **1, 2, 4, 5:** true, and they follow. In step 2 every finite set of numbers is exactly one number, so axioms 1a to 4 hold, and soundness gives consistency. The argument is semantic, over an infinite domain. It is not a finitary consistency proof, and the closing remark about "finite means" under 5) should not suggest that one was given for 1 to 4.
- **3 (first gap):** the general argument and the Russell instance are right. The sentence that the same holds for all numbers, all ordinals and all objects of thought has no support. It needs, for each, a derivation of a contradiction, and none is given. If "numbers" means natural numbers it is false under 5): omega contains them all, as step 6 itself uses. It is true of the things of the step-2 model. **Repair:** delete the sentence, or say "all things, all sets".
- **6 (second gap):** closure under parts, unions, adjunction and power set is right, as is omega. For axiom 6), "a set of representatives is a part of a union" shows only that such a set, if it exists, lies in the model. Its existence needs the axiom of choice in the surrounding set theory. Without choice the sets of rank below omega+omega need not satisfy 6). **Closed:** take ZFC as the surrounding theory. The representative set then exists, has rank at most that of the union, and so is in the model. The result is then relative to ZFC.

## The reader's programs

15 of 15 pass. K01 to K05 and K08 to K10, K12 to K15 test what they say, on the stated ranges. K06 and K07 are exhaustive for 1 to 4 things; no step uses K07.

**K11 tests less than claimed.** It never asserts that the listed numbers are parts of a. It checks b = S(bits(b)), which is K08 again, b <= a, and the count 2^k. A wrong routine returning 0 to 2^k - 1 passes (J09). The statement itself is true.

## My own checks (checks/run_all.py, 9 of 9 pass)

- All relations on 1 to 4 things: restriction 1 with restriction 2 has models (J01). So does restriction 1 with unrestricted union without 1b (J02), so "both are needed" depends on 1b, as step 4 says. None has 1b (J03). Russell's part of a is never in a (J04).
- Real nested sets: the binary coding is a bijection from the 65536 sets of rank at most 4 onto 0..65535 (J05). Parts, unions, power sets and adjunction checked on the 16 sets of rank at most 3 (J06).
- Representatives for all codes below 65536 (J07). The first five members of the sequence 5) asks for have growing codes (J08); that no number satisfies 5) rests on the argument.
- Step 6 is not testable by computation.

A finite program cannot test consistency of the system with 1b, which has no finite model. That part rests on the step-2 argument, which I checked by hand.
