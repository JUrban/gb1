# The lower line starts in one strip, ends in another and touches the surround

**Worker test on the 1927 development note.** On manuscript page 3 replace the *pair* of rows 10 and 12 for a local diagnostic. Compare the same recogniser on the originals and the two new 96-pixel bands (`line1.png`, `line2.png`, white strokes on black), keeping row 11 separate. If the run's source boxes differ, stop and check the correspondence first. Also give a fresh reader the unmasked overview, with no hint about words. Freeze the answers. Compare both lines together, the missing run and any losses next door. Maintain the old layout and training addresses for normal runs.

[First question](plan.md) · [two failure locations](lead.md) · [one-curve failure](refinement.md) · [counts](results.json) · [builder](divide.py).

## What went missing

The opening of the lower line is in 10. Several of the following marks are in 12, along with the right end of the upper line. Two more touch a long pen stroke discarded by the border cleaner before assigning ink to rows. These losses precede the worker's measurement of how much assigned ink the recogniser sees. The two percentages have different denominators.

I marked 14 components in the upper line and 9 in the lower. For the two lost pieces I marked conservative rectangular cores above the junctions with the rule, scoring the raw ink in those cores. The upper total is 13,207 pixels, the lower 7,520, including 1,874 core pixels. These counts include detached marks. Each entry below gives the share landing on the correct line and the number of marks **entirely** retained.

| Method | Upper, of 14 | Lower, of 11 |
|---|---:|---:|
| Horizontal valley of row 10 | 82.4%, 11 | 17.4%, 2 |
| Same, union with row 12 | 96.6%, 12 | 69.9%, 8 |
| Cluster components by absolute height | 89.4%, 13 | 75.1%, 9 |
| Cluster by distance above the bottom curve | 87.2%, 12 | 75.1%, 9 |
| As above, restore attachments | 87.2%, 12 | 100%, 11 |
| Relative height between both curves | 100%, 14 | 75.1%, 9 |
| Relative height and both attachments | **100%, 14** | **100%, 11** |

The valley is the first minimum in the middle half, y 1337 in both cases. I fitted quadratic curves to the two rules, starting in thin columns and refitting within successively narrower bands. Exclude the long top and left strokes of the surround. Partition component centres by least squared error into two groups. Above the bottom rule alone the upper line loses two signs. The frame gets wider on the right, and the useful quantity is the **fraction of the distance** between the rules. Here the cut falls at .41 measured from below. For restoration, take the lost component's ink more than five pixels above the fitted lower edge, keeping pieces with at least 60 pixels.

I checked the resulting strips visually and mapped the marked source pixel centres through the normal `line_image` transformations. All fall in the intended bands. There are also 236 unscored pixels in the restored lower line, including junction material. At the far right a small remnant of rule is visible. This is coverage on a single known development case after refinement. It cannot say how many words the reader will get right, nor certify literal pixel preservation under resampling.

[The initial sign](first.json) ranks *weil*, *ob*, *bei*, *mit*, *worden* against the 1929/30 gallery. The opening quoted by the worker was already known. The lookup places it third as a candidate. Leave this clue out of any new reading. I did not consult the reference or inspect the other proposed 1927 validation sites for this experiment.

## How much work would a border alert create?

[Prediction](transfer-plan.md) · [detector](edges.py) · [1927 page 3](dev.json) · [119 pages of 1929/30](edges.json).

The cleaner removed 514 components, 1,251,382 of 43,572,534 thresholded pixels (2.87%), across 103 of 119 non-test pages. Much is debris. Requiring width at least eight scales and twice the height leaves 21 components on 19 pages. Requiring height at least one scale and a connected horizontal path spanning at least six leaves **12 alerts on 11 pages**, within the prediction. For each, I inspected a page patch alongside the discarded component. I could classify all twelve. These are my judgments, with some uncertainty about the cancellation on 89.

| Local inspection | Alerts | Pages |
|---|---:|---|
| Writing apparently retained by the author | 2 | 5, 36 |
| Both retained and struck material | 1 | 124 |
| Mainly cancelled formulas or writing | 7 | 35 twice, 86, 89, 99, 109, 122 |
| Rule or divider only | 2 | 56, 69 |

The best examples have independent precedents in the project's hand alignment. On [5.12](../../../annotations/align/p005.txt) the separating curve takes **outurat** away from the C of *Couturat*. At the [bottom of 36](../../../annotations/align/p036.txt) the inference bar takes **b and d** from the unsegmented last row. On [124.01](../../../annotations/align/p124.txt) the label **Ord** below the line goes with the crossed-out row above. These are recoveries by the alert of known problems. There is no census of all discarded words. On page 3 of 1927 the alert finds both the footnote and a top-edge stroke.

**Recommendation.** Keep the cleaner as it is. Show the layout reader a small gallery of these raw patches beside the discarded masks. Ask for the role of the stroke and whether words on either side need a new crop. Treat a cancellation separately from a rule touching a word. Review the counts again in a new year before estimating a reading budget.

## Replay

From this directory with the [kit 18 environment](../18-ownership/README.md). If the kit 16 archive is already available, reuse it. Regenerate the pictures privately. The component IDs for the split are in the raw mask, the IDs in the alert files are local to the mask of lost ink. The page 3 script deliberately checks registration and does not generalize its hand-picked frame IDs.

```bash
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B ../18-ownership/reconstruct.py "$O/pages"
python -B divide.py "$O/pages/p003.png" --private "$O/note" | diff -u results.json -
python -B ../16-headings/wider.py "$O/search.npz" --jobs 3
python -B first_sign.py "$O/pages/p003.png" "$O/search.npz" | diff -u first.json -
python -B edges.py --dev "$O/pages/p003.png" | diff -u dev.json -
python -B edges.py --private "$O/flags" | diff -u edges.json -
python -B -m unittest -v
```

## The worker's test on the two images

[Plan](https://github.com/JUrban/gb1/commit/d53f3a4) · [result](https://github.com/JUrban/gb1/commit/61616ee). The component counts reproduced. So did the original recogniser answers on a copy with unchanged rows. The new upper band got the same six of ten. The new lower one got **three of nine** by the official count. A possible fourth conflicts with a transcription spelling. Keep the three for comparison.

| Input on block 3, 248 words | Physical order, errors | Writer's order, errors |
|---|---:|---:|
| Original lines | 104 | 90 |
| Two replacement bands | 108 | 87 |

The better image actually hurts the first score. The note belongs at a star two rows above, and previously absent words can be counted as extra in the wrong place. My recommendation is to maintain a pointer from each note to its insertion site before replacing the recognition result. Retain the old line, component IDs and the unmasked overview as evidence. Verify both whole-block order and local reading. This result misses the worker's threshold of four for building an automatic splitter. An independent contextual read remains outstanding. The alert can go on the layout sheet in the next reader round.
