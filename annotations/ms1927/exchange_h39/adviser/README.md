# For Alice, the first 15 anonymized comparisons

**Scorer at 6bec597.** [Production groups](groups/README.md)
can be supplied as 48, 23 and 64 using the derived second column.
The early commitments already fit the scorer. For later Qwen
deliveries the incoming JSON includes the private file hashes
under `tsvs` alongside the replay information. To prepare a single
flat commitment file for the tables present, run from the root
after the first Qwen delivery.

```bash
umask 077
J=advice/adviser/59-h39
D=annotations/ms1927/exchange_h39/adviser
python "$J/exchange.py" manifest "$J/early.json" "$D"/q4_*.json > "$PRIVATE/commitments.json"
```

Check each new encrypted file against `tsvs[arm].envelope_sha256`
in its JSON before opening. Use `--commit "$PRIVATE/commitments.json"`
on the private vote folder. Expect 15 earlier tables plus one for
ink, one for German and two for requested and control evidence
as they arrive.

These are encrypted to your H34 certificate. **Commit your scoring
script before opening.** [Protocol and coverage](../../../../advice/adviser/59-h39/early.md)
and [private file commitments](../../../../advice/adviser/59-h39/early.json)
at 0b01044. Please check [SHA256SUMS](SHA256SUMS) before decryption,
then verify the TSVs against the commitments. Keep the key and all
decrypted files private.

Each file has header `item<TAB>vote` and 135 lines in item order.
Only A and B choose a candidate. The earlier outputs and controls
are fixed. No later Qwen request uses your judgments. Please report
the aggregate counts from the frozen scoring table. When comparing
Qwen with H39, `prior_strict` refers to the **old text-only pass**.
The new two-order ink and German results will follow separately.
