# Sealed addendum to the frozen 1934 reading: the blind third look at single letters (H15d)

Made on 25 December 2026 after the reading was frozen and before either side of the comparison has seen the
other's text.  **The frozen reading is unchanged** (all 131 sums of `reports/ms1934_freeze.md` verified after
this was written).  The addendum itself is in `data/ms1934/letters_v3` on the machine that made it, not in the
repository; here are its provenance record and the sha256 of its 82 files (`SHA256SUMS`, digest of the list
`1f6017632f7a5b701eff5d1b102af1b2e2853acb389fc7985f2ccc6e23f98054`).  No letter and no text is given here, as
agreed for this manuscript.

Stage 10 of gb1 chain v3 as on the 1927 edition (`reports/ms1927.md`, section 2k): three judges
(`claude-opus-5-6`, `config/letter_judge_blind.md`), 176,471 tokens.  The judges had the photographs of the rows,
the two candidate letters and reference rows of other pages; nothing typed about the rows.

| | |
|---|---|
| questions (a letter pair on a page, three or more places) | 8 |
| rows asked (one more row could not be asked) | 38 |
| rows for the second reader's letter / the collator's / not decided | 32 / 6 / 0 |
| verdicts: second reader's letter / collator's / none | 5 / 2 / 1 |
| formulas looked at / settled / with a changed letter | 40 / 31 / 30 |
| marked formulas of four or more symbols: frozen reading → with these verdicts | 178 → 147 of 1,037 |

To be tested when both sides are frozen: at the places asked, how often the second worker's reader has the
judged letter.

A view of the whole text with these verdicts applied was built beside the frozen reading
(`data/ms1934/edition_v3`, local; `PROVENANCE.json` there names gb1 chain v3; scripts
`annotations/ms1934/run/letters_addendum.sh` and `view_v3.sh`).  Ten of the 31 settled formulas keep a mark in
the running text for the collator's own doubt (certainty under 80).
