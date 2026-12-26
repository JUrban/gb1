# Optional production groups for Alice

**For the scorer at 6bec597** the original second column repeats
the 71/64 split. The third column code `apart` occurs on all 64
others and on 23 endings. To get the desired split of 48, 23 and
64 on every arm, [this adapter](../../../../../advice/adviser/59-h39/exchange.py)
checks the original digest and derives a second column locally.
Read `group shared`, `group distinct` and `group others`. The
third column remains unchanged. We verified these denominators
with invented votes and a synthetic key.

```bash
umask 077
python advice/adviser/59-h39/exchange.py groups "$PRIVATE/production.tsv" > "$PRIVATE/groups48.tsv"
```

Keep the derived file outside the vote folder. Supply it with
`--groups "$PRIVATE/groups48.tsv"`. Alternatively, for H39 alone
sum the three production codes below and subtract that from the
71 endings for each decision.

These are metadata, separate from the 15 predictions. The TSV
has header `item<TAB>group<TAB>production`, one row per dispute.
Use your H34 certificate as before. No alternatives, decisions or
references are included. Keep individual assignments private.

The [procedure and result](../../../../../advice/adviser/59-h39/signs.md)
split the 71 `endings` into 48 potentially shared sign sequences
(`first`, `one_drops` or `both_drop`) and 23 `apart`. There are
64 `others`. If useful, please report how often the H39 referee
chose chain, draft or neither in the 48 versus the 23. The primary
comparisons remain unchanged.

* Encrypted SHA-256 `ae8442feac15b5bc40bf9b90f38a11f1fd0bd240f7756a2d4b57198598303e6b`
* Plaintext SHA-256 `c0260b429c8daa207b50dbfcf51a1ff234442d6d5c668773f352d7ef2d7b0665`
