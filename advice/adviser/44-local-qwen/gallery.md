# Qwen can match cropped shorthand signs

[Registered design and reproduction](gallery-plan.md) · [counts](gallery-counts.json) · [reader](gallery_match.py) · [scorer](gallery_score.py)

The reader correctly identified the matching spelling in **460 of 512 decisions (89.8%)**. It beat the pixel comparison by 16.8 percentage points. The prediction that it would fall short of that baseline failed. The result passes all three thresholds for a further test.

| Method | Credit across 256 probes | Accuracy | Spelling pairs where Qwen won / lost / tied |
|---|---:|---:|---:|
| Closest width | 128 | 50.0% | 114 / 1 / 13 |
| Cosine of centred 32 × 32 images | 187 | 73.0% | 57 / 16 / 55 |
| Qwen4, average of both positions | 230 | 89.8% | — |

The two positions are repeated observations on the same ink. There were **256 probes**, two for each of 128 spelling pairs. Each pair used four distinct source pages. In all there were 512 distinct crops and 512 distinct request hashes. Every example and the query were shown as dark ink on white, in a single sheet with the query above both candidates. The reader saw no labels. The 512 calls took 540.5 seconds and generated 8,251 tokens. No missing or invalid replies. All decisions were frozen before scoring. A second count using the source spelling of the chosen filename instead of the swap bit reproduced 460.

**Swapping the choices matters.** On 210 probes the model picked the correct example both times, on six the wrong example both times. On 40 it switched examples. In those 40 cases it chose the left position twice on 39 and the right twice on one. Overall it chose left 294 times and right 218. Requiring agreement retains 216 of 256 probes (84.4%) with 210 correct (97.2% among those retained). These proportions concern a forced choice with a correct answer always present.

**Implication for the reader.** The [wrong-strip check](foil.md) still gives a reason to distrust confirmations of text on complete rows. This experiment supplies a precise location, a curated training gallery, enlarged signs and a matching alternative. It shows useful visual discrimination under those conditions. It cannot say which factor explains the difference. Before relying on the agreement rule, test what happens when neither candidate is right and when the crop boundaries come from the recogniser. Keep automatic confidence credit off.
