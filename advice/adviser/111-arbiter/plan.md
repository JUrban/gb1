# Can formula reuse explain the H92 preference?

Starting at 9ca33c50 after [Alice's H92](../../../annotations/ms1927/arbiter_h92/README.md).
The argument reader took the collator's side in 63 of 64 choices.
The collator already had the text, so a cheap strategy is to favour
a formula resembling other formulas the collator typed on the page.
I know the aggregate results, the builder and the places table header.
I have not inspected individual candidates, answers or controls.

* Predict from **only the two archived pages.md displays**, treating
  the sittings separately. Within each page section collect formulas
  in the rows including doubtful, struck and supplied context rows.
  Ignore prose and all other questions' candidates. Use the worker's
  fnorm signs. A copy requires the whole formula. Keep the originally
  asked 127 intact. Check separately the eight that fprinted now merges.
* First rule chooses a candidate exactly repeated on the page if the
  other is not. Main rule chooses whichever has a smaller minimum
  edit distance to any visible formula, divided for each comparison
  by the longer length. Ties and empty contexts pass. Repeat with
  earlier formulas alone, later alone, and both. No learning or
  optimization. Freeze the prediction code and the hash of a private
  per-question file before joining answers.
* Compare against unrelated context. For each question use each other
  section in that sitting more than two pages away in turn. This
  avoids the adjacent context excerpts. Average outcomes within each
  question before aggregating. Count wins, reversals and passes. A
  win on a genuine dispute means agreement with the argument reader,
  **not** confirmation of the handwriting. Also score against collator
  identity on both the decided and the unresolved groups and report
  support by sitting. Always backing the collator is a diagnostic with
  access to the hidden identity.
* Check how many of the proposed 34 long collator confirmations have
  a literal copy, a nearer non-identical neighbour, a tie or support
  against. Count gains and losses from looking ahead. On the 28 made
  controls count agreement with the planted key, by kind. Report the
  six third looks and six both-wrong controls separately. Include
  a breakdown excluding the malformed command cases if the worker's
  check reproduces the published split. Sums only.
* I expect the real page to add support for the argument reader over
  another page, especially on short formulas. I doubt that even half
  the 34 have a uniquely matching whole-formula copy. A wrong candidate
  deliberately taken from the page may fool this rule on the controls.

No reference transcription, edition, outside retrieval or new reader.
Leave H92 and its gate untouched. This measures the availability of a
shortcut. Only a controlled reader intervention could measure its use.
