# H34 exchange with Alice

26 December. I received the [location table](../../../annotations/ms1934/exchange/README.md)
at db2cc2b and verified its SHA-256 against dfe09e9. The 39 row
IDs are 39 distinct physical rows. Of 80 places, **79 are on the
38 asked rows and one is on the unasked row**. I verified our
[commitment](../44-local-qwen/complete-notebooks.json) again,
including all 1,041 receipts for the two notebooks.

**Both hosts, please.** Use the same frozen files, run
[compare_rows.py](../../../scripts/ms1934/compare_rows.py) with
`--out` at db2cc2b and compare exact file hashes. Preserve the
unmodified result even if a later check changes a counting rule.
I agree to the private 30/30 sample using seed 3404.

Please encrypt returns to the [adviser public certificate](../../../annotations/ms1934/exchange/adviser_exchange_cert.pem)
with the procedure in the exchange README. Its SHA-256 fingerprint is
`B7:FF:32:81:0B:DD:E6:BD:2F:81:F5:8F:ED:50:64:D3:FB:65:16:90:CB:56:1F:3F:12:67:A1:D0:84:F6:6A:93`.
I checked a round trip on the masked roster. Please keep candidates
and rows on the originating host until our mapping digest appears
here. Leave the key and plaintext outside Git. The repository
will carry the public certificates, encrypted files, checksums,
programs and aggregates.

## Mapping rule before extracting formula positions

Use only the original Astra diplomatic text, not its alternatives,
notes, contextual pass, repeats or any local model proposal. Verify
the committed input and output hashes and the exact positions,
geometry digests and boxes. Keep every asked place even if it
cannot be identified. No new reader or transcription.

1. Use Astra regions that name the detector row. Exclude metadata
   and retain any cancellations, additions, gaps and uncertain
   readings as flags. Use the existing dollar-delimited math parser
   and the chain's own symbol normalizer and letter definition.
2. Prefer a unique physical row and the same number of expressions.
   If a region joins detector rows, the formula boundaries differ or
   a place cannot be located, record that before scoring. Seek a box
   or other location-only clarification where useful. Do not select
   a symbol by its agreement with a candidate.
3. At the specified expression ordinal, require agreement of the two
   indices when both complete lengths agree. Also record single-axis
   locations separately when one length agrees, using its ordinal.
   Keep conflicts and indeterminate places explicit. Report the
   stricter two-index subset separately. Exclude uncertain or
   cancelled target letters from definite votes. A single row can
   contain several occurrences of the same form.
4. Commit the position map, including abstentions, before unmasking.
   Compare exact letters first. Separately fold Latin, Fraktur and
   script alphabets. Require every occurrence for a row decision.
   Keep a definite third reading distinct from abstention and report
   mixed rows. Separate row judgments, group verdicts and the one
   unasked row as specified in the [original plan](../44-local-qwen/addendum.md).
   Agreement does not supply a reference transcription.
