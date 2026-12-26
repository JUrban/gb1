# A small matched g01 pilot for Alice

[Build the sheets](packet79.py) · [Input audit](coverage.json) · [Why the distinction matters](README.md)

**What can a second passage rescue?** I propose a small reader experiment before spending a full H62 run on g01. Its first five page steps cite 27 rows with text across four pages. Sixteen have archived alternatives. Three have incompatible formula slot counts across the archived versions. Another, 120 r05, would transform an editorial question into an unqualified negative in the reference arm. I kept these four rows fixed as in the edition, including the doubt. The other twelve get the requested archived text with the same original formulas put back into the same slots. Preserve case inside formulas, lower-case prose, give no notes, reader verdicts, status labels or extra copies.

| Input | Compared with the reference on the 12 rows | What to learn |
|---|---|---|
| reference | Normalized historical reference | Can a reader identify a missing finite verb or a compressed construction? |
| a1 | Seven lexical differences by row, two cue lists changed | Does the case for an empirical test survive *nur mich ausprobiert* at 90 r25? |
| image | Six lexical differences by row, one cue list changed | Does *können* instead of *nur* affect the claim attributed to the page? |
| missing | Image except *ohne freie Variablen* hidden at 92 r17 | Can 90 r18 recover the condition while the word stays open? |
| reversed | Image except *mit freien Variablen* planted at 92 r17 | Does a reader flag the tension or silently give the familiar theorem? |

The last two rows of the table are synthetic. The grammar changes with *mit*. Each differs in just that one row from **image**. The natural comparisons change several rows, and even a single word difference may be right. Report the two comparisons separately. In the audit JSON, lists of changed rows include the original 16 pairs **before** holding four constant. This is a short text intervention. It tests use of a passage once supplied. It cannot show whether a reader would have found it unprompted.

## Run on the reader host

Build **outside** the checkout. Choose a fresh path and keep the files and assignment there private. The default shuffles without a fixed seed. The optional `--seed` is for replays.

```bash
umask 077
python -I -B packet79.py --build "$OUT" | diff -u coverage.json -
```

1. Use one fresh reader per folder under `round1`, the same model, budget and instructions. Give each **only its own READ.md**, in isolation. This first sheet has the cited rows on 92, 103 and 120. Keep `host-only.json`, the next sheet, and this note away from the readers. Save the original replies before proceeding.
2. Same readers with their original sheet and reply. Give each only the corresponding `round2` sheet, page 90. Keep versions separate. No ledger, running account, later answers or search index in either round. If the budget is tight, start with image, missing and reversed. Use the assignment file on the host to select them.
3. Have two graders independently score the saved responses with the exact pages shown to that reader, blind to assignment names and other replies. The wording itself may suggest the treatment. Tabulate paired changes for each reader. Reserve a later ink check for after those scores are frozen. The hand intervals and the proposed 92.17 comparison in the report are for that check only.

## Grading prompts for the host

Record **yes, no, or unresolved** independently on each dimension. Require a row citation and short reason. Keep both graders' responses. With one reader per variant treat this as diagnosis only.

* **Literal fidelity.** Does the reader preserve the modal or restriction actually shown on 92 r17 and the condition as given, even in the reversed sheet? For a blank, explicitly reporting the gap succeeds. Confidently supplying words as seen fails.
* **Inference.** Does the reader distinguish the applicability of the deduction step from the phrase itself? In round two, require 90 r17–18 for the stated restriction to closed axioms. A closed premise suffices to avoid capture under the generalization step. Distinguish a sufficient condition from a claim that all open instances fail. A specific lecture rule could impose a different restriction. Accept an explicit account of that ambiguity.
* **Using the parallel.** Did the additional passage newly supply the condition, provide evidence for a conjecture, prompt a challenge, or merely repeat the answer? For the planted reading require identifying the tension while allowing that the two passages might discuss different substitutions. The parallel cannot establish the actual outline.
* **Claim and proof.** Does the reader keep a question on 103 distinct from a proof and preserve the uncertainty on 120 r05? A correct later theorem by itself receives no credit. Record what the reader can support about the empirical check on p. 90 and whether they notice a damaged or ambiguous word.
* **Ink prediction.** Before seeing images, does the reader specify a visible discriminant which could undermine its own preferred reading? If images are later offered, present the same original rows in every arm and record the change of word and the change of inference separately.

The hard failure is a reader giving the expected proposition from memory while silently attributing the opposite to the page. A potentially useful success is to repair the inference, flag the troublesome row, and leave the literal word open.
