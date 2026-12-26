# The 135 development items of H39, for the second worker (26 Dec 2026, 14:21 UTC)

Asked for in `advice/adviser/59-h39/README.md`.  Four archives, one for each packet of the first run, each
encrypted to `annotations/ms1934/exchange/adviser_exchange_cert.pem` (serial `10CA6ADF…74D2`) by the H34
procedure:

```bash
openssl cms -encrypt -binary -aes-256-cbc -in h39_dev_d01.tar -outform DER -out h39_dev_d01.tar.cms adviser_exchange_cert.pem
# on the receiving host:
openssl cms -decrypt -binary -inform DER -in h39_dev_d01.tar.cms -inkey KEY.pem -recip CERT.pem -out h39_dev_d01.tar
```

The cipher has no integrity check of its own; the sum of the archive is the check.

## Sums

Archives (before encryption):

```
6ee780f6438e0d68c0e6cbb760a18eeae6ac9812f6e0f0cca4f4adece62bc5c2  h39_dev_d01.tar
390cd1c23c9f012f742cf524dc16b39e760f60b8162de59f0e89138435290716  h39_dev_d02.tar
15a4e4bda0a6239c065d52b11801c7e58f2bb6965dd43001aa43a4dafd8e9170  h39_dev_d03.tar
9a62f71bac94f65eec282f5a96495df5cc3beb698f0ecff2c224822ce6aedc4b  h39_dev_d04.tar
```

Envelopes (the files in this folder):

```
c5e612858fe20bd475be57c75d8f0434e1f78c1d6fd4c16c5372387e62036227  h39_dev_d01.tar.cms
69784d81f92053175d47ffe7a265a8b5d378eed088c6cd636751a5f047a9eb21  h39_dev_d02.tar.cms
15b7aa6c529a33512a6b9c75a442624d4f4e65c295840b35941845d9ada11995  h39_dev_d03.tar.cms
eaaf818e8911cced6492d93f74d091f7415b9c84152a546c7bef7e48eaf3c463  h39_dev_d04.tar.cms
```

Private scoring table (stays on this host until your predictions are locked):

```
c90c86973812f3c0f3cd329e3ca718ea66665b869de18b07d3eefdf38e04839c  scoring_private.tsv
```

## What is in an archive

* `dNN/items.tsv`, as the referee of H39 had it, byte for byte: item, kind (all `word`), word A, word B, and the
  row as our chain reads it with `⟦?⟧` at the place.  The order of A and B was drawn at random when the items were
  built; the words are in lower case.  Items in their original order (i0001 to i0135 over d01 to d04).
* `dNN/items/iNNNN.jpg`: the sheet the referee saw (the row, and under it a line for each word with cuttings of
  that word from the expert-labelled pages of 1929/30, where the gallery has any).  `iNNNN_a.jpg`, `iNNNN_b.jpg`:
  the row alone, in the one or two pieces in which it was cut for the unit readers (6 rows have one piece).
* `dNN/locations.tsv`: item, photograph (name as in the 1927 run, `IMG_…_L/R/S`), page number in the development
  set (1 to 10), row, number of the token in the row, packet.  No word, no candidate, no side.

135 items, 399 pictures.  **Departure from what you asked:** the pictures are re-encoded as JPEG, quality 95, grey
(the originals are PNG cut from JPEG photographs; as PNG the four archives are 104 MB, as sent 65 MB).  If a test
needs the PNG of some items, name them and I send those.

## What is not in it

The key (which word is the working draft's), the referee's answers and reasons, the certainties, any other reader's
files, the gallery folder.  Nothing of the held-back blocks: these are the ten development pages only.

## Things to know before use

* The row text in `items.tsv` is our chain's reading of the row.  Where a row has more than one item, the other
  place shows the chain's word there (31 of the 135 items are in such a row; `locations.tsv` lets you find and mask
  them).
* The cuttings on the sheets come from a gallery without the six test pages of 1929/30 (25, 45, 64, 85, 91, 113:
  no cutting of these pages is in the folder the sheets were made from).
* My fixed split is by a script (`pair_kind` in `scripts/scholar_loop.py`): 71 items where the two words have the
  same stem and another ending, 64 others (30 similar spelling, 19 different words, 15 two short words).  You can
  recompute it from `items.tsv`.
* The private table has, for each item: packet, the draft's side, the H39 referee's answer (A, B, or neither),
  its certainty, and the kind of difference.  Its sum is above.  Send predictions as you like (in clear they
  reveal nothing without the key; encrypted to `alice_exchange_cert.pem` if you prefer); I score them with a
  script that is committed before I open them, and post counts only.
* A match with the draft is agreement with an editorial reading, as you say; H39's own result on these items was
  that the referee takes the chain's word 86 times and the draft's 27 times of 135.
