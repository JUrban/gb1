# Proofs on pages 39-42

"Mine" marks what the page does not say. X <= Y: X is equinumerous with a subset of Y. Gr(X,Y): Y <= X and not X <= Y.

## 1. Cantor's theorem (p39 r04-r07; again p41 r10-r13)
Statement: Gr(P(X), X) for every set X. Cited, not proved on p39.
1. Definition of "greater" (p39 r16-r18): L04, letters L05, first version L06.
2. Theorem: finite sizes L02; for any X by the diagonal set, L03 (mine); against a one-to-one map from P(X) into X by the club argument, L28, L29.
3. Consequence (p39 r19): every number is exceeded by another, L07.
Verdict: *complete as read* as a citation; the proof is supplied on p41 in the story of the clubs. The restatement on p41 is *complete with the changes of L24/L25*.

## 2. The totality of all numbers is contradictory (p39 r20 - p40 r02)
1. V is the union of representing sets, one for each number (p39 r21-r22): L09.
2. Every representing set is a subset of V (r23): L08.
3. Every represented number a <= v (p40 r00-r01): L10.
4. For a take b > a; a <= b <= v, and v <= a would give b <= a; so v > a (r01-r02): L11.
5. v is itself a number, so v > v: contradiction (r02): L12.
Verdict: *complete as read*. Unspoken: the choice of representatives, transitivity of <= (step 4), and that v is one of the represented numbers (step 5).

## 3. The variant with ordinals (p40 r03-r07)
The set of all ordinals would be an ordinal, hence its own element: L13.
Verdict: *gap*: only mentioned, no proof on the page; the lemma was tested for rank < 4 only.

## 4. The totality of all objects of thought is contradictory (p40 r13-r18)
S: all objects of thought; T: all subsets of S.
1. T is a subset of S (r16): L16.
2. Gr(T, S), so T is not equinumerous with any subset of S (r17-r18): L17.
3. Take T as the subset: T is not equinumerous with itself (r18): L18. Letters: L19.
Verdict: *complete as read*. That the identity refutes step 3 is left to the reader. The transfer to Dedekind and Frege (L14, L15) is a judgement, not a step.

## 5. Russell's paradox and the three assumptions (p41 r01-r14)
1. Cantor's proof for S, with the identity as the map (mine), forms R = {x : x is a totality, x not in x} (r01-r05): L20, L21.
2. Assumptions (1) every totality is a thing, (2) being a totality is determined, (3) the things under a predicate form a totality. By (2) and (3) R exists, by (1) R is a thing, so R in R iff R not in R: L22. Each assumption does work: L23.
Verdict: *complete as read*, the derivation in step 2 being mine; the page asserts that the assumptions suffice.

## 6. The clubs (p41 r15-r27)
Statement: no one-to-one map h leads from all totalities of persons to persons: L26; the ban on sharing is needed: L27.
1. D = {h(V) : h(V) not in V} (r23-r25): negation L30. The clause lacks its participle on the paper.
2. h(D) not in D gives h(D) in D (r26-r27): L28.
3. h(D) in D gives h(D) = h(V) with h(V) not in V; h is one-to-one, so V = D and h(D) is not in D (r27): L29. Negations: L31.
Verdict: *complete with the changes of L32/L33*. Step 3 uses the ban on sharing silently. The empty totality must count as a club: otherwise one person alone can satisfy the law (L26). For n >= 2 persons it is impossible either way, since 2^n - 1 > n. "As read" the first main clause lacked its verb; no mathematics was wrong.

## 7. Statements about sets as transformed predications (p42 r10-r20)
1. a in M iff E(a): L36.
2. All elements of M have E_1 iff whatever has E has E_1: L37, indices L38.
3. The rose: L39.
Verdict: the examples are *complete as read*; the general claim (r10-r11) is *not proved* and not decidable by a sample (L40). It holds for statements in which M occurs only after "belongs to".

## The lecture account
No calculation contradicts `lecture/lecture.md` on these pages.
