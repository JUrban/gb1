# Referee's report: the letters a and x are not special (R154)

**Verdict: stands.** Certainty 94.

## The statement
It is the page's. I compared it with 66 r15–r25 and 62 r15–r20 and looked at the photographs of 66 r15 and r24.
* "b only at the argument place" is said of the whole of 𝔄→𝔅(b); after "Ferner:" the ink has that formula, then a single b among outlines (66 r15). I did not read the shorthand words anew.
* "y not in 𝔅(b)" is 66 r17. The page does not forbid y in 𝔄, nor does the proof.
* Conclusion 62 r17; other letters r18–r19; being-sign r20. All are covered.
* The theorem is one about proved lines (free letters are replaced throughout). The answer says so.
* Renaming is taken from page 59, not from the list on page 63. The page itself uses it (66 r24, 62 r16).

## The steps
* **Lemma 1.** Correct. One thing is tacit: "G(e) with a new free e is a shorter formula". By 63 r21, Qw G(w) comes from some formula G(a′) without w; a′ may also stand elsewhere in G, as in (x)R(x,a′) from R(a′,a′). To pass to G(e) one replaces only *some* a′. This closes at once: prove by the same induction that free letters may be replaced at any chosen places; atoms and connectives are clear, and for Qw one keeps the marked places apart. I count this as wording, not as a gap (J03).
* **Lemma 2.** Correct. Case w≠x: no intermediate line contains w, so Qw may be put back at every line; the scope never contains y beforehand, because an x-quantifier cannot stand inside another.
* **Steps 1–2.** c is new; 𝔄* has no a, 𝔅* has it only at the argument place.
* **Step 3.** Lemma 2 applies, as y is not in 𝔅*(a). It acts on the consequent only, as the insertion in 66 r24 says. Reading "exchange" as a one-way renaming is right: y is absent.
* **Step 4.** Both conditions of the schema hold.
* **Step 5.** b is gone and c was new, so only old a's return.
* **Step 6.** x→z, y→x, z→y: legal in this order. The enclosing quantifier is z during the middle part, so Lemma 2 applies with x and y exchanged. The end is 𝔅 itself, since y was not in 𝔅.
* **Being-sign.** Truly the same: only step 4 uses the shape of the line.

## The programs
`run_all.py` does not start from inside `proof/`: it looks for `logic.py` in `proof/tools`, which is not there. With the given `tools/` on the path all 12 checks pass. The folder's layout is at fault, not the proof.

The kernel is a true rule checker. K01–K02 are a sound complete case table, given that the steps act letter by letter. K04–K11 test what they say.

Two checks test less than claimed:
* **K03** says "every 𝔅(b)" up to its bounds, but an inner quantifier is always (Ex) and the only connectives are "or" and "not". My J01 supplies both quantifiers and "or", "and", "→", "not".
* **K12** says the rules of page 63 stay in force, but runs only the two schemata and one replacement of a letter. The claim is true (J08); the theorem does not use it.

## My own checks
Eight, all passing, written without the first reader's code (formulas as flat strings, scopes as intervals):
* J01: steps 1–6 on 25904 cases within small bounds, both schemata, b present or idle; the longest class with three of the seven 𝔄.
* J02: the same on 6000 deep random pairs, 5100 with x in 𝔅.
* J03: Lemma 1 in the stronger form.
* J04: Lemma 2, every order of the renamings, 2424 formulas.
* J05: search for a counterexample in all structures of one or two things: none in 1200 pairs.
* J06: each hypothesis is needed.
* J07: whole search space of the exchange: impossible with x, y alone, possible with a third letter.
* J08: K12 completed.

R154 may be noted as proved for all formulas; slip S25 remains a repair.
