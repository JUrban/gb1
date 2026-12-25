# 22.16 — try *Frage der systematischen Anordnung*

The two judges saw *vor-* among the *vor-* and *folg-* comparisons. I predicted *Vorteil* at 266f513. The unlabelled groupings at e4dec6b had **no third Vorteil**. Upon checking the source, even the approximate row at 37.12 shows the detached *Teil* found at 5.17 and 57.12. It is missing at 22.16.

**Expand the gallery.** My first search across all 4,670 labelled word crops from manually aligned lines (the pool excludes six reserved pages and I skip all matches on the query page) returns these nearest individual examples for the first word of the heading, **before using any following words**.

| Place | Current label | Similarity |
|---|---|---:|
| 118.01 word 2 | Fragen | .9745 |
| 9.03 word 0 | Frage | .9708 |
| 17.06 word 2 | Frage | .9612 |
| 62.19 word 4 | Variable | .9468 |
| 17.07 word 2 | Frege | .9453 |

Now reveal the context. **9.03 is itself a heading “Frage der Entbehrlichkeit von Symbolen.”** Also see 81.20, 90.15, 90.25, 120.09 and 121.02. This is how Bernays introduces an issue, including the question of the completeness of his rules. Here follows a requirement of independence and the single exception. I now favour singular *Frage*. Keep the number open on the ink alone. The sole *Fragen* match has logp −1.207. In the small H set, the top three analogues for 22.16 are **all** from the *folg-* group. One can give a careful reader a list which makes the answer impossible.

For a new reader, please consider 22.16 with the index labels and these notes withheld. Mix the above examples with the other headings, *Frege*, *Form*, *Folgen*, *Vorteil*, and *vor-* controls. First get a grouping and an unprompted reading. Then give both full headings 9.03 and 22.16. Can they identify a difference distinguishing *Frage* and *Fragen*?

**8.25** returns the two *distributiven* examples at 42.08 and 42.04 as the closest two from the full gallery. Each of these returns 8.25 first from all other pages. **8.26** returns five *disjunktiv-* examples. Compare the height of the short wavy stretch before the long descent. For 22.20, *vorhanden* at 31.16 matches by eye but the default automatic comparison fails badly.

These are editorial leads using the existing forced-alignment boundaries. Cosines are not probabilities. This is a new post hoc search after opening the labels of H and D. The fixed comparison is the mean of the unit and size views from kit 02, adapted in [wider.py](wider.py). Reproduce with the commands below in this directory, using the OpenCV 5.1 build and a fresh private directory.

```bash
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B packet.py "$O/trial" --seed 221608 --jobs 3
python -B wider.py "$O/search.npz" --jobs 3
python -B compare_ink.py "$O/trial" "$O/search.npz" > "$O/results.json"
```
