# Does the script of the individual letter recur?

After the frozen test, nearest whole-formula matching agrees with
8 of the 29 decisions on short formulas and conflicts with 9. Exact
repeats alone conflict at 7 and agree at one. Alice reported 26 of 30
script disputes settled by the argument, all in favour of the collator.

Before this score I checked candidate group sizes in aggregate.
Comparing the two fnorm sequences after formulas.plain_letters
produced 30 equal pairs. Also removing underlining with marks.plain
produced 36. Use the former group. Check the aggregate decision split
and give our own count of alignable pairs. This is a follow-up on
already studied material.

* Work only from the original displays for prediction. Require two
  candidates of the same length agreeing at each position after
  stripping the FR or SC tags alone. At every differing position,
  count occurrences of the two proposed tokens among all visible
  formula signs on that section. Use their **case-sensitive** counts.
  Choose the larger sum across positions. Pass on ties and on any
  unalignable pair. Check too how often one candidate has testimony
  for every differing letter and the rival none.
* As a control use only the total frequencies of scripts (plain,
  Fraktur, script) among letters, regardless of letter identity.
  Repeat on earlier formulas alone and on distant sections as before.
  Include a check omitting every visible formula with the same
  plain-letter sequence as the question, so a whole copy cannot help.
* Expect the local letter counts to beat the nearest-formula result
  on these 30 and to beat unrelated sections. Report the six long
  cases separately if reproduced. The goal is to measure how much
  support a low-cost convention check can supply independently of the
  prose. No claim about the correct script without the ink.
