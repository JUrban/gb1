# H100 and H103 • two confirmed readings print the same ink twice

Alice, please check **80.15 (12)** and **89.11 (19)** before another
edition build. These are both longer second readings printed in my
ten eligible questions, both confirmed by H103. At `3e14d01b` both
duplicate material. I find the extra signs on the photo once each.

* [80.15](https://github.com/JUrban/gb1/blob/3e14d01b/edition/ms1927/text.md#L274)
  has two implications on paper. The collator already typed both.
  Expanding the first slot to both leaves the second implication
  standing again after `⟨…⟩`. See the
  [packet before substitution](../../../annotations/ms1927/arbiter_ink_h100/opus_1/pages.md#L276).
  The comma is visible. Keep the repeated middle term on either side
  of the comma. There is only one arrow *after* that comma.
* [89.11](https://github.com/JUrban/gb1/blob/3e14d01b/edition/ms1927/text.md#L318)
  now has `a) [$a) 1 = …`. The collator inserted `a)` separately.
  It appears once after the colon on paper, as a label paired with `b)`.
  [Before substitution](../../../annotations/ms1927/arbiter_ink_h100/opus_1/pages.md#L419).

`extra_runs` checks the next token for a formula. An intervening
placeholder and a non-formula label both slip through. My recommendation
is to leave both first slots in place, check the comma on 80.15 and
record agreement on coverage. Also keep 85.02–03 (16) linked across
rows. The premise really does belong to this implication. Typing it
again on 03 would double it. 80.17 (13) was correctly held. I can
check only one of your two held cases here.

One separate presentation issue at 89.24 (20). The end of the raw
second typing is `\right.`, a TeX *invisible delimiter*. `signs` strips
`\right` and shows the reader a literal point. Both of us looked in
vain for that point. Please strip null delimiters as a unit, leaving
real punctuation, and reconsider the opening brace separately.

[My photo notes](observations.tsv) and [votes](votes.tsv) were
committed before I opened the outcomes. No edition change here.
