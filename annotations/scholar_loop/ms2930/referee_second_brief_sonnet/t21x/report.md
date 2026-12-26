# Referee report: the definitions of infinity (R277-R279)

**Verdict: stands, with a gap** (certainty 93).

## The statement
It is the page's. 120 r10-r12 and 124 r10 give D1; 124 r12-r13 gives D2; 120 r14-r15 and 124 r17 give D2W. I looked at the rows: the ink of 120 r14 has the four-variable clause W (the ledger's text.md of p. 120 does not have to be relied on). `answer.md` does not say what Umkeind means; p. 123 r16 makes it one-valued in both directions, so Y in D2 is a one-one function. Section 5 ("a one-one f") needs exactly this and has it.

"Definition of infinity" means no finite model (section 3) and a model in every infinite domain (section 4, with countable choice). Both are proved. The arrows and their irreversibility go beyond the page and are labelled as results of the reader.

## The gap: section 5, "D1, but not D2W"
The layers L_n are said to be pairwise disjoint "because on N never K(x,x)". That does not give it. Take J: e->a->b and e->b. K is irreflexive everywhere, yet b lies in L1 and L2 (J06).

It closes with what the proof already has. By 2.2, J(x,u) and J(y,u) give x≡y, and every L_n is closed under ≡ (L0 = E by the definition of ≡, later layers because J respects ≡). Let v be in L_m and L_n with m<n. The J-predecessors of v in L_{m-1} and L_{n-1} are equivalent, so one of them lies in both. Going down, L0 meets L_{n-m}. But a member of L_{n-m} has a predecessor and so is not in E.

## Smaller points
* 5, "Not finite, but not D1": "F has a last thing m" fails for empty F. Then totality puts a successor in the empty F, a contradiction at once (or enlarge F).
* 2.5 uses that K is unchanged under ≡ in both places. Step 2 says this only of J. It follows from 2.2 and 2.3; the program has it as K5, the text does not.
* 2.6: "anything in E" needs E non-empty, the third clause of D2W.
* 2, closing remark: "the case which the footnote leaves out" says more than can be known, since 124 r19 and r21 are unread.

The other steps follow. Section 4 is correct with countable choice. In section 5, the third model is right; the transfer to set theory without atoms rests on the cited Jech-Sochor theorem, which I did not check beyond noting that the statements concern only the domain and its subsets and relations.

## The first reader's programs
All 14 pass. The step checker is a sound Herbrand search, and the unfolding of K and N matches the text. K10 says "the constructed order" but tests a formula typed by hand; it does equal the construction on a window (J10). K12-K14 are finite parts and say so. None of them tests the disjointness in section 5.

## My own program (`checks/run_all.py`, 10 of 10 pass, about 40 s)
All 602616 relations with W on 1-6 things (generator compared with brute force up to 4): no D2W model; x<y is irreflexive, transitive and contains Y on N; K respects ≡; the layers are disjoint. Also: D1 and D2 have no model up to 4; no invariant D1 relation in the first model with up to 2 fixed atoms; a finite window of the third model.

These tests are finite. Totality together with a thing without predecessor cannot occur there, so the infinite parts rest on reading the argument. I ran no test of my own on the ordered-atoms model.
