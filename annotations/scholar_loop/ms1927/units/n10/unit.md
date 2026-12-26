# Commentary on S. 55, 56, 58, 59 (pages 58–61)

Subject: the finite standpoint tested on elementary number theory (S. 55–56), on one analytic proof (S. 57–58), and the conclusion for the programme (S. 59). S. 57 and S. 60 are not in the unit (pages 109, 110 of the folder); I use them as the chain reads them.

## 1. Defined
- *Intuitive induction* ("anschauliche Induktion", p. 58 r01–r04): the finite counterpart of complete induction.
- *Division with remainder*, a = b·q + r, for a > b (p. 59 r18–r22).
- *Least divisor* of a: the first among 11, 111, ..., a that divides a; *prime*: a not 1 and its least divisor is a (p. 59 r24–r25).
Presupposed from S. 54: a+b (appending), a·b (replacing each 1 of b by a), a<b, "a divides b", associativity and a(b+c) = ab+ac.

## 2. Commutativity of addition (p. 58 r08 – p. 59 r08)
1. Given numerals a, b. If they coincide, a+b = b+a is trivial. [58 r08–r09]
2. Otherwise, say a = b+c. To show (b+c)+b = b+(b+c). [59 r00–r01]
3. By associativity this is b+(c+b) = b+(b+c); it is proved when c+b = b+c is proved. [r01, r03; the use of associativity is my addition]
4. This is an equation of the same form; but one of the two figures to be compared, b+c, is a part of the initial figure a+b. [r04–r06; "anfänglichen" is a corrected reading]
5. Repeated splitting off must end, since numerals are built up from 1. [r06–r08]
6. So at some point the two summands coincide, and step 1 applies. [r08]

The recursion is (a,b) -> (b,c) with a = b+c: Euclid's algorithm by subtraction. It stops at (d,d), d the greatest common divisor; the text does not say this. No general statement on all numbers is used: for given a, b the proof is a finite list of equations.

## 3. The induction principle (p. 59 r09–r15)
For a presented numeral a: if 1 has E, and if E passes from n to n+1, then a has E, because in writing a one goes through the numerals 1, 11, ..., a and establishes E at each. The hypothetical statement "if n has E, so has n+1" is declared admissible in finite reasoning. The difference from the axiom of S. 5 is that the conclusion is about a presented a, not about the totality. S. 29 has the same argument.

## 4. Consequences (p. 59 r16–r26)
1. (a+b)c = ac+bc, from commutativity of + and the definition of the product. [r16]
2. ab = ba by the same procedure (not carried out). [r17]
3. Division: the series b·1, ..., b·a contains a first member >= a, which is not b·1; so a = bq or bq < a < b(q+1), hence a = bq + r. [r18–r22] The page has the bound b·q+q and r<q; correct is b·q+b and r<b. The ink is clear, so this is a **slip of the writer**.
4. Uniqueness: only noted. [margin]
5. The least divisor is prime. [box; no proof; reason: a divisor of a divisor is a divisor]
6. Euclid's theorem in finite form: for any n there is a prime > n, namely the least divisor of 1·2···n+1. [r27, r25–r26] The search is bounded by n!+1; S. 65 returns to this as the model of an existence statement that communicates a procedure. A remark between claim and proof ("diese zunächst ...") is not fully read; I conjecture "unbeschränkt", with little confidence.

## 5. Euler's proof made finite (S. 57 end, p. 60)
Classically: finitely many primes would give prod 1/(1-1/p) = sum 1/n, convergent, against the divergence of the harmonic series. Finite form, with N = 2^(2^(k+1)):
1. p_1, ..., p_k distinct primes; each factor 1 + 1/p_i + ... + 1/p_i^(n_i) < 2, product < 2^k. [r00–r01]
2. No prime divides an n <= N to a higher power than 2^(k+1), because 2^m > N for m > 2^(k+1). [r02–r04]
3. With all n_i = 2^(k+1), the expanded product contains 1/n exactly once for each n <= N composed of the p_i. [r05–r09]
4. If all n <= N were so composed: 2^k > product > sum_{n<=N} 1/n. [r10–r14]
5. Dyadic grouping gives sum_{n<=N} 1/n > (1/2)·2^(k+1) = 2^k. [r14–r20]
6. Contradiction. [r21]
7. Sharper result: some number up to 2^(2^(k+1)) is divisible by a prime greater than the first k primes, i.e. p_(k+1) <= 2^(2^(k+1)). [r22–r25]

I checked every formula: all are correct. The struck rows 18–19 show a first attempt with 2^k in place of 2^(k+1), which fails by a factor 2. Step 3 needs only "at least once" (existence of the factorization); "exactly once" uses uniqueness.

## 6. The conclusion for the programme (p. 61)
- Finite turnings of proofs are of methodical interest, but so is having the transfinite reasoning at our disposal; it has stood the test in analysis. [r01–r07]
- The problem: found it without the idea of a completed number series or continuum. [r09–r10]
- To ask instead how far proofs can be made finite is an evasion, unless one shows generally that every transfinite proof can be transformed into a finite one; more exactly (S. 60): every transfinitely provable assertion can be sharpened to a finite statement provable finitely. [r10–r14] Euler's proof is the example of such a sharpening. In later terms this is a demand for a general extraction of finite content from classical proofs, stronger than consistency.
- To proclaim the restriction to finite inferences as a standpoint of its own, without this aim, gains nothing. [r15–r18]
- The founder of intuitionism in its present form himself stresses how complicated everything becomes. [r19–r21] The name is not given; Brouwer is my inference. "Begründer" and "heutigen" are corrected readings (85 and 75 per cent).

## 7. Relation to known texts
The number-theoretic part is, in content and order, a forerunner of Hilbert–Bernays, Grundlagen der Mathematik I, Par. 2 (from memory, not compared here). The numerals and the induction argument agree with Hilbert's papers of 1922 and 1925. The defence of transfinite reasoning against intuitionism is Hilbert's position; the formulation "a finite statement, sharpened, finitely provable" is more precise than what I know from those papers.

## 8. Open
- p. 59 r27: the word after "zunächst". A clearer photograph, or another place where the writer has "unbeschränkt" or "unbestimmt", would settle it.
- p. 59 r04: "derselben" or "der". No effect on the mathematics.
- p. 59 r15: "Schluss" or "Schliessen". No effect.
- p. 60 r04: "in dieser" where "in diesen" is expected; probably a slip.
- p. 61 r23: "solchen".
