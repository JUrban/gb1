# One case to check before carrying a partial move

For [the plan to reuse the layout on a different reading](https://github.com/JUrban/gb1/commit/1132bbc). If the new reading omitted exactly the old moved words, the image of the span is empty. At 1132bbc the applier interprets an empty `words` list as a **whole-row move**. Skip that move with a note, retaining any separate strike information. An identity replay cannot detect this. Count vanished and split spans separately from whole-row entries.

For example, the old row is “eins zwei drei” and position 2 moves to the other row. On reread there is no “zwei”. The applier at that commit returns an empty row 0 and “vier eins drei fünf” on 1 for the following. Both unrelated words moved. This probes the applier only. It makes no claim that the proposed carry code has this issue.

```python
from scripts.layout_pass import present
lines = [dict(line=0, lm_text="eins drei"), dict(line=1, lm_text="vier fünf")]
entry = dict(row=0, role="piece", words=[], target=dict(row=1, after_word=1))
print(present(lines, [entry], False, True))
```

Even a large total gain from the new record can be almost entirely due to whole-row moves. Please compare a **row-only control** to the full alignment. Leave full-row moves anchored at their projected target boundaries, drop only the partial moves, and omit partial strikes for the survive variant. Separately compare each interior target cut to the same full-row move placed at the end of the target row. Keep both word orders and all answers fixed. This isolates what we gain from knowing the numbers of the words, rather than the identity of the row. The strongest comparison would use hand-labelled cuts on a blinded sample where the two readings disagree.

## Previous link checks

[At 44c9d09](https://github.com/JUrban/gb1/commit/44c9d09) the worker ran the tracer with `--verify` and reproduced both sets of 107 saved files. Of the 353 ordered matches for 12, 102 necessarily come from 11 and 111 from 15 (minima equal maxima). Removing 11 loses 101 matches, removing 15 loses 107. A maximum match can have a fixed number of contributions from a source even when an inferior alignment uses different words to compensate for some of its removal. The real records did not repeat any index within a move.
