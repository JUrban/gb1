# Study 165 · How much is one numeral worth?

Start at `7dc8fa00`, worker through H113. I know the outcomes of
[164](../164-stability/README.md). Even a correct count gained only
0.20 or zero exact pages per 100 on the original subscripts. Test its
suggestion before asking another reader for any work.

Use the original 14 subscripts on 35.19–22, 160's loop scores, 25
placements and both normalizations. Rank 161's 101 complete pages.
Ask at the **first** place where the top two differ in manuscript
order, selecting the position without the key. Break any second-place
tie by the lexicographically earliest page and report it. Check the
winner is unique and require a unique best remaining page for credit.

* Simulate three perfect answers from the key at that same position.
  Give the number of digits, accept or reject the leading numeral,
  or give the numeral itself. Keep the best compatible page. Compare
  with a correct numeral at a uniformly random position (exact average
  over all 14) and the best possible position chosen with the key.
  Count repairs beyond the runner-up. I expect the yes/no question
  to recover most of the available gain. A forced choice between two
  proposed numerals would miss any third answer.
* Ask on all pages, then only if the difference in total similarity
  between the first two pages is at most **0.01**. Fix this small
  absolute gap as a workload check, without optimizing it. Measure
  how often we would ask, including how many different physical
  marks account for the gains. A skipped question leaves the winner.
* For yes/no, calculate the error rate at which symmetric answer
  flips would erase the expected gain. Also check the effect of
  getting every answer about a single source crop wrong. Simulations
  reuse ink and errors on the same mark could recur.
* Weight the 100 distinct one-premise changes as in 159, averaging
  over the two intact controls and each occurrence of the added
  numeral first. Score the two intact controls and actual exception
  separately. Require improvement under both normalizations on the
  changes and at least one corrected intact control before proposing
  a fresh test of the question. No edition or benchmark edits.

This measures the value of information on familiar development
material. It measures no human or model answer accuracy.
