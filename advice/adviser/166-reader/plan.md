# Study 166 · Can isolated ink supply the answer?

Starting at `e7ad2fdb`, Alice through H113. In [165](../165-numeral/README.md)
I knew the true numeral. Asking about the first disagreement between the
two leading pages looked promising, especially with a way to reject
both candidates. This test supplies actual machine readings. I know the
labels and results from earlier work. This is a development experiment.

## Read the marks first

* Shuffle the 14 isolated marks at each of 25 placements on 35.19–22
  together. Use the existing tight binary masks. No position, proof,
  key, list context, ranking or proposed answers go to the readers.
  Reuse each answer whenever that same crop occurs in the simulations.
  Record the prediction digest before inspecting outcomes.
* Use two sets of examples, one per numeral 1–11. The first comes
  from 35.11–16, the same definitions the proof search uses. The
  second uses the page numbers 1–9 of 163 and 10–11 of 161 with
  its corner cleanup. Keep both sets at center. Compare histograms
  of oriented gradients using cosine similarity averaged over two
  views, square and aspect preserved. Take the best label or pass
  if tied. No training on target crops.
* Compare Tesseract as in 162, taking its isolated reading if exactly
  one of 1–11 and passing otherwise. Keep invalid text distinct from
  a definite third numeral. Freeze the readers before predicting.

## Ask the question

Use 165's rankings and weights. Shuffle the two proposed numerals and
verify that reversing the order changes nothing. Map a definite
reading to A, B or neither. A pass keeps the winner. Otherwise take
the unique best compatible page, passing if impossible or tied.

For the primary rule, use the answer only when both example sets predict the
same numeral. Compare either set alone, Tesseract, agreement only on
the three-way answer, and passing on "neither" even when the two
names agree. For a wrong-ink control shift the primary readings by
one original source slot cyclically, before moving the numbers in
the simulations. Some neighboring labels might coincide.

Report isolated hits, errors and passes, and exact pages, gains and
losses on all 100 one-premise changes, the two intact controls and
the actual page. Include how often neither helps or harms. Look for
a recurrent source of errors and inspect the 4 on 35.22 and 3 on
35.21. I expect agreement to suppress some false corrections but to
miss genuine opportunities. Require improvement over unaided under
both normalizations on the changes, at least one intact repair and
no damage to intact or actual readings before suggesting wider use.
No changes to edition or benchmarks.
