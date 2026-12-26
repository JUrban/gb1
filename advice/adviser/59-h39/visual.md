# Identifying a row and comparing the rival shapes

[Location code](physical.py) · [Visual controls](visual.py) · [Checks](test_visual.py)

Before seeing the items, rebuilding the row views of A001 through
A011 gives 300 distinct pixel signatures. SHA-256 of that local
roster is `adccbc24917760b66f63079b396bd3cf30aa1bc0291eb7095185ce3af625f8c6`.
The original committed 1927 development images and detection boxes
determine these pictures. Match decoded grayscale pixels of all
halves, in order. Withhold an unmatched row from both controls.
Never choose a location using the candidates or a word score.

The handwriting control uses the first one to three available
examples, equally many for both spellings, from the pinned expert
gallery. It estimates the horizontal position from masked neighbours.
Each hidden token gets weight four and other words their length up
to ten. Use the same search window for both spellings (radius 12%
of line length or 90 pixels, whichever is larger). Average the best
normalized correlations of the lightly blurred grayscale cuttings,
allowing horizontal factors 0.8, 1 and 1.2 and vertical shifts up to
12 pixels. A preference for a common stroke pattern can arise even
on the wrong row. The next distinct matched strip, cyclically in
physical order, tests that possibility.

The other control uses the original 96-pixel strip and A1c with
no added language model. Verify the pinned weights, configuration
and synthetic training exclusion. Compute the CTC log likelihood of
the two possible complete lines. Replace formulas with the single
marker. Omit the other hidden words on both sides, an approximation
that can penalize both candidates. Repeat on the same shifted strip.

For both controls a positive margin favors original A. Record real,
shifted and real minus shifted before accessing any decision or key.
A tie, an unscorable target or an unmatched picture is no choice.

```bash
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest -q test_visual test_production test_h39
python -B physical.py "$BASE"
for i in a b; do
  python -B visual.py "$TAR" "$PIN" "$BASE" "$MODELS" "$EXPERT_GALLERY" "$WORK/visual-$i.json"
done
cmp "$WORK/visual-a.json" "$WORK/visual-b.json"
```
