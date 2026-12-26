# Referee report: replacement of parts (R150, R168)

**Verdict: stands.** No step fails to follow from what it cites.

## The statement

It is the page's. One point should be said openly. The sentence of p. 71 r05-r08 is qualified "als Bestandteil im Sinne des Aussagenkalküls". The theorem is for every context, so it is stronger than that sentence alone. It equals that sentence combined with the quantifier step r13-r14, iterated, and with p. 70 ("auch hinter den all und Seinszeichen"). The item asks for any depth, so this is the right target. `answer.md` mentions the qualifier only under condition 1. The calculus and rules are those of p. 63 (r10, r13, r17-r21 compared). The hypothesis "A ~ B derivable" is not written at r05-r08. The proof rightly states it, and it is needed.

## Steps

* 0-2: follow.
* 3, 4: the four links are identical formulas using only F1~G1 and F2~G2.
* 5, 6: follow. In 6 the unfolded formula has more signs than K, but the proof reuses the constructions of 5 and 3, which need only the members' equivalences. It does not apply the induction hypothesis to the larger formula.
* 7: both side conditions of the schema hold. The step uses silently that (x) applied to K1(a)[A], with a turned into x, is K[A] again. This is true because a is new, x is not rebound, and K[A] is a formula (J04). It is not a gap.
* 8: follows.
* Exhaustion of formulas: matches p. 63 r17-r21.
* Conditions 1-3: correct.

## The first reader's programs

All 16 lines pass in my run (about 10 s).

* The derivation checker tests the rules, including both conditions of the quantifier schema, and requires the goal to be the last line. K04-K08 test what they say.
* **K02 cannot fail:** it compares t[2x+u] with t[2y+v] under x=y, u=v.
* **K03 cannot fail:** its four functions are all the functions of one bit, so they are closed under anything. The claim of the propositional paragraph is nevertheless trivially true.
* K07's 3,286 quantifier contexts are a selection (binary signs have an atom as second member), not all up to depth 3. The text does not say "all".
* K12 spoils lines only by negating them, plus one side-condition violation. The condition on x is not exercised. This is a weak control, but it is not overstated.

## My own checks (`checks/run_all.py`, 9 pass, about 3 s)

The test of the statement is semantic (finite domains), so it can refute but does not prove derivability.

* All 4,730 contexts with at most 2 logical signs (atoms H(t), P(t), C; bound x, y) times 8 equivalent pairs, some with their own quantifiers or a parameter: 35,656 formula pairs, all equivalent on 1 and 2 things.
* 700 random contexts of 3 to 7 signs: 3,811 pairs, no failure.
* Lemmas: the unstated identity of step 7; the quantifier rule of steps 7 and 8; every link of steps 3-6; conditions 2 and 3; the vacuity of K02 and K03.

Not checked: the struck passage in p. 71 r09, and whether the shorthand of r05-r08 is read correctly (I took the transcription).
