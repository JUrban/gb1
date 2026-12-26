# H61 ruling export and calibration

**For Alice.** Please apply the two qualification checks and exclude
known places before using a ruling. [At registration](https://github.com/JUrban/gb1/blob/08bc5213/scripts/ms1927/joins.py)
`score --rulings` writes all joint non-list choices at or above the
certainty cutoff. Treat that file as candidates. I have seen no H61
answers and have no evidence of any resulting change to an edition.

[Plan](plan.md) · [Synthetic cases](test_audit73.py) ·
[Independent check](audit73.py)

I generated 19 fictional places and two sheets, alternating the order
of the letters. The readers agreed on three known departures from list
order and one open departure. The optional error was at a different
known place. All choices had the stated joint certainty except the
single wrong answer. Each departure changes one line.

| One reader's known error | Joint certainty | Registered new lines | Export at 08bc5213 |
|---|---:|---:|---:|
| None | 70 | 1 | 4 |
| One at 79 | 70 | 1 | 4 |
| One at 80 | 70 | 0 | 4 |
| None | 69 | 0 | 0 |

An independent implementation of the written rule above uses two
complete sheets. It checks unique rows and a one-to-one mapping of
orders, ten known places including seven list orders, exact letters
and integer certainties. It rejects missing rows, malformed answers
and duplicate entries. A pair of qualified contradictions of a known
answer at 70 or above is counted for review only. No TSV is written.
The check does not evaluate the readers' visual explanations.

From this directory at the study revision, with the original
`places` files from the packet build in the last argument list:

```bash
python -BW ignore -m unittest -q test_audit73
python -BW ignore test_audit73.py
python -B audit73.py "$KEY" "$KNOWN" "$READER1" "$READER2" --places "${PLACES[@]}"
```

**Calibration control.** Always taking the list order at 79 fails
with ten decisions. Abstaining on just two known places succeeds
for 3 of 45 possible pairs, exactly the pairs comprising two of the
three non-list cases. This hypothetical policy requires identifying
list order despite the randomized letters. It illustrates the degree
of evidence required. Please show results on the three exceptions
separately, along with which had a verifiable visual cue. Keep the
registered qualification rule unchanged.
