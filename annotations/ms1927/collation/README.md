# The second pass on the 1927 notebook: what the editors and collators wrote

The answers of the readers of the second pass (`scripts/ms1927/collate.py`, `reports/ms1927.md` section 2g),
kept so that the published pages can be built again without a reader.

* `editors/editor_*/`: `text.md` is the running text the editor was given (the chain's reading, one row a
  line with an id), `places.tsv` the places the editor listed; `editor_*_rows.json` maps the row ids.
* `collators/NAME/pageNNN/`: `rows.tsv` is the reading the collator was given, `edits.tsv` what the collator
  wrote down (row, action, where, text, certainty, what was seen), `notes.md` the collator's remarks;
  `collators/NAME_index.json` names the pages of the packet.  The images of the packets are not kept: they
  are cut from the photographs by `collate.py packet`.
* `n79_dirs.txt`, `n20_dirs.txt`: the packet folders behind the 72 and the 20 published pages;
  `n79_v1_names.txt`: the ten pages collated with the first form of the packet; `edition_map.json`: page
  name to position among the photographs; `collator_prompt.txt`: the words each collator was started with.

Other folders under `collators/` are the trials of the pass on blocks with a transcription (`coll_*`,
`one_*`, `v2_*`, `off_*`: development and held-back blocks) and packets that were built and not used.
Nothing here was made with the transcription in sight; the pages of the held-back blocks are in it, so
whoever measures on those blocks should not read these files word by word.

To build the published pages again (CPU only, no reader):

    export GB_NO_1927=1
    D=annotations/ms1927/collation
    python scripts/ms1927/collate.py apply data/ms1927/N79 $(paste -sd, $D/n79_dirs.txt) --out /tmp/a79 --map $D/edition_map.json
    python scripts/ms1927/collate.py apply data/ms1927/N20 $(paste -sd, $D/n20_dirs.txt) --out /tmp/a20 --map $D/edition_map.json
    F=annotations/ms1927/formulas_second                      # the second reading of the formulas: adds a field to the lists
    python scripts/ms1927/formula_check.py data/ms1927/N79 /tmp/a79 $(paste -sd, $F/n79_dirs.txt) --map $D/edition_map.json --out /tmp/a79 --by claude-sonnet-5-6
    python scripts/ms1927/formula_check.py data/ms1927/N20 /tmp/a20 $(paste -sd, $F/n20_dirs.txt) --map $D/edition_map.json --out /tmp/a20 --by claude-sonnet-5-6
    L=annotations/ms1927/letters                              # the third look at single letters: changes the lists in place
    python scripts/ms1927/letters.py apply $L/KEY.json $L /tmp/a79 /tmp/a20 --by claude-opus-5-6
    V1=$(cat $D/n79_v1_names.txt)
    python scripts/ms1927/collate.py edition data/ms1927/N79 edition/ms1927 --applied /tmp/a79 --note edition/ms1927/note_collated.txt --skip $V1
    python scripts/ms1927/collate.py edition data/ms1927/N79 edition/ms1927 --applied /tmp/a79 --note edition/ms1927/note_collated_v1.txt --only $V1
    python scripts/ms1927/collate.py edition data/ms1927/N20 edition/ms1927 --applied /tmp/a20 --note edition/ms1927/note_collated.txt
    python scripts/ms1927/running_text.py edition/ms1927
    python scripts/provenance.py edition/ms1927 --facts annotations/ms1927/provenance_facts.json

`data/ms1927/N79` and `N20` are the chain's first readings of those pages (not in the repository: made by
`pipeline.py read` and `passes` from the photographs under `photos/`).
