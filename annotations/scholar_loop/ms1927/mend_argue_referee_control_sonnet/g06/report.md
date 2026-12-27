# Referee report, g06

**Verdict: stands, with a gap** (certainty 78). The first step that does not follow from what it cites is S13. No result is overturned.

## The statement

C1 to C4 are what pages 21, 25 and 69 say, with the same hypotheses (the axioms of pages 5 and 9). The reading of "extra assumption" as "not supplied by the construction" is fair, and the reader says it leaves the other sense open. The proof that no finite system satisfies the axioms is the reader's supplement, labelled as such.

## Steps

The doubtful ones:

* **S2** (where: in part). Page 21 says the axioms of number theory seem directly clear. It does not limit this to the first three, and the leaf inserted for page 21 goes on to induction.
* **S8** (overstated). "Do not supply" is stronger than page 24, which finds it at least very questionable and methodically unsatisfactory.
* **S12, S13.** Page 32 r07-r10 already says the things are used up in the second order; S12 leaves this out and S13 is only in part "supplied". S13 excludes a further b (m>k) but not m<k. Closing: after m interchanges, places 1..m hold b1..bm; the thing numbered m+1 is one of the things, so is some b_j, which already has number j. S14 needs only the case that is argued.
* **S14, S16, alternative citation.** Dedekind's definition cannot stand "in place" of independence from order. It names a system infinite; it does not show that such a system cannot be counted by a numeral. That needs the counting theorem (pigeonhole). `verdict.tsv` repeats this "or".
* **S16.** Axioms 2-4 hold in the empty system, which is finite. The proof also picks β without showing there is one, and needs axiom 1 (closure), which it does not cite. Closing: take "there is at least one magnitude" as a tacit premise (page 10 speaks of starting from a unit magnitude), and cite axiom 1. Commutativity is covered by axiom 2.
* **S6.** True for non-empty stocks, which is all the procedure forms.

Outside the steps:

* Round 1 of `answer.md` says the induction needs the word read as "daraus". "Das folgende durch Anhängen von 1 entstehende Zahlzeichen" already ties the new figure to the old one, so K05 refutes a reading nobody would make. I cannot certify the word.
* Page 6, not cited, also says finite systems exist once axiom 2 or 3 is dropped.
* The citations of pages 57 and 59 check out. Pages 20-21 have no photograph here, so S1, S2, S5 and S7 rest on an unchecked reading.

## The reader's programs

All ten pass; three test less than claimed:

* K05 is a fixed assertion about an artificial reading.
* K08 (labelled for S10, meant for S13) is pigeonhole, which cannot fail, and does not test S13's inference.
* K10's clause "on a fixed domain one always is" is a tautology.

K01, K02, K06, K07 and K09 are honest finite samples. K09 starts at one element, so it does not show the empty case.

## My checks (`checks/run_all.py`, eight lines, all pass)

No finite model of axioms 1-3 up to 6; one-to-one implies onto up to 6; the empty system meets axioms 2-4 of page 9; no non-empty model of axioms 1-4 up to 3; without closure a one-thing model of 3 and 4 exists; interchanges for up to 6 things; the K10 tautology; the text of pages 6 and 21.

## Status in the table

**R058: "proved on the page with a repair" is not the right word.** Nothing in the page's argument is repaired. The claim that the numerals are never exhausted, so that a closed totality is an assumption, is argued on pages 21 and 25: **proved on the page**. The clause "no finite domain satisfies the successor axioms" is, as the reader says, on neither page, so it is not even "stated" there. It should be struck from R058, or listed separately as a reader's supplement.

The reader's overall word, "sound with a supplement", is right.
