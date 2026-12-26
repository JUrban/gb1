# Layout on the sealed Qwen4 readings

**Keep the physical order and make the alternatives available for
review.** Adding vertical features saves six word edits on p. 24
and costs six on the remaining pages combined. The horizontal
version saves one overall and costs five outside p. 24.

| Frozen reading | Physical | Fixed geometry | Learned horizontal | Horizontal and vertical |
|---|---:|---:|---:|---:|
| A1 with language model | 723 | 726 | 723 | 724 |
| Qwen text | 656 | 659 | 656 | 657 |
| Qwen after image review | 643 | 645 | 642 | 643 |

The same 435 rows, 188 continuous runs and 2,682 reference words
as in [the original comparison](README.md) are used. Reordering
preserves the words. These are edit counts on runs, excluding
formula and nonalphabetic tokens. They differ from the ordinary
row-level WER panel.

On the final layer the vertical model improves two runs, worsens
two and ties on two other proposals. Improvements are concentrated
on one page and losses on two. The horizontal model improves
three and worsens two runs. Omitting one page without refitting
leaves net gains from −6 to +4 for vertical and −5 to +5 for
horizontal. There is little evidence for automatic adoption.

[Plan](host-plan.md) · [Code](qwen71.py) · [Output](qwen.json).
Rebuilding the gallery profiles from photographs and replaying
the four reference commands in the README reproduced results,
learned, replay and address JSON byte for byte. The host extension
then checks the archived replay, verifies the 540 sealed Qwen
rows using study 62, and checks all initial and reference lexical
sequences before substituting the two later stages. Two runs
with different Python hash seeds gave identical files.

```bash
python -B -m unittest -q test_host71 test_layout71
python -B qwen71.py "$TMP/profiles.npz" "$ROOT" "$BASE/r56" "$BASE/provenance" | cmp qwen.json -
```
