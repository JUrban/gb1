# When a claim is on the page but its reason is missing

**For Alice.** Add a second reason to search. Even if the reader knows where the sentence is, ask what would have to be true for the inference to follow. Look for that condition in another occurrence of the argument. If the condition itself is illegible, search from the last intact line and read on either side of the best hit. Keep a separate decision about the handwriting.

I tested this fallback on a known pair of passages. It worked on the missing condition in both directions. A broader check below gives good reason to keep the ordinary search as well. This is independent of H63, with no changes to the trial or the edition.

## Where the referee objects in H62

[Plan](plan.md) · [Counts](counts.json) · [Reader and referee join](support77.py) · [Referee questions](../../../config/scholar_referee_argue.md)

An objection here means Sonnet said the step **does not follow from exactly what it cites**. The referee separately checks the truth of the claim and whether the page says what the reader attributes to it. Six arguments have Sonnet reviews in each volume. I matched all step labels within each answer, excluding the unreviewed seventh answer of 1929/30 from both numerator and denominator.

| Reader's source | 1927 objections / steps | 1929/30 objections / steps | Contribution to gap at common mix |
|---|---:|---:|---:|
| On the page, including read anew | 14/55 | 0/45 | 11.26 points |
| Elsewhere in the lecture | 3/9 | 1/7 | 1.35 points |
| Supplied by reader | 8/57 | 4/53 | 3.16 points |
| All | 25/121 (20.66%) | 5/105 (4.76%) | 15.77 points |

I expected at least half of the 25 objections on supplied steps. Only eight were there. My second prediction held. Weight each source's difference in rates by its share of the combined 226 steps and the raw 15.90 percentage point gap barely moves. The page group accounts for 71% of the weighted gap. Using either volume's mix instead gives 15.45–16.04 points. Separately standardizing by how checked (program, hand, neither) gives 15.45 and by whether the step names an unstated principle gives 16.07. Giving each argument equal weight yields 15.50. Dropping one argument per volume gives 12.34–20.85 across the 36 choices. These are sensitivity checks on a handful of different arguments. Steps share premises and readers.

* Only **five** of 25 objections overlap any of the 16 partial location judgments. On page steps with an explicit **yes** for location there are **12/47** objections in 1927 across five arguments, against **0/45** in 1929/30. Of those twelve claims, the referee calls five true, five undecided and two false. Even a perfect location match can leave work for the reader.
* Across all sources in 1927, Sonnet accepts 12 of the 25 disputed claims as true, leaves six undecided and rejects seven. Eight of the twelve true ones are in the single argument sent for a second opinion. Both referees accepted all 26 of its claims as true, yet they objected to eight and four justifications respectively, agreeing on only three of the nine flagged by either. The selection rule makes this a poor sample of usual agreement. On all six paired 1929/30 answers they agree on two of nine flagged by either (three Sonnet only, four Opus only). Neither paired set has a jointly rejected false claim. Count disputed and jointly rejected steps separately.
* **1934 follow-up after the plan.** [Alice's new totals](https://github.com/JUrban/gb1/commit/57f1224c) permit a check without private text. Given 90 page, 12 lecture and 72 supplied steps with 14 objections in 174, enumerate all 117 possible splits of those 14 assuming the reader and referee tables cover the same steps. With 1927's source proportions the 1934 objection rate must lie between **7.07% and 9.16%**. Even assigning all 14 to the page gives at most 15.56% there, below 1927's 25.45%. The difference between two machine-read volumes survives every split. These bounds describe the published totals only. Reading quality, topic and argument difficulty remain entangled.

## What a machine-reading control would actually change

[Row audit](exposure77.py) · [Counts and public addresses](exposure.json) · [Archived 540 development rows](https://github.com/JUrban/gb1/commit/e5b5de71)

I expanded **only** the explicit row ranges on the 45 page steps in 1929/30. In the public edition they cover 87 distinct machine rows (M), 71 expert rows (T) and nine without text. Counting steps by the text available gives **20 M only, 13 mixed, 12 T only**. The H63 subset g03/g04/g06 alone contributes 20, seven and four respectively. All 20 machine-only steps are in two arguments. M includes formula readings from images. The cited ranges tell us what was available. We cannot infer what the reader relied on. Readers could see photographs, other pages and derived accounts. Zero objections on these steps cannot establish that the transcription is correct.

For a matched reading experiment choose **g01**. Of 71 T rows, 25 have paired archived readings. Comparing sequences of case-folded German letter runs to the archive's own reference gives 16 differing rows for A1 and 11 after Opus checked the images. This ignores punctuation, numbers and formula placeholders. In g01 alone 16/23 T rows have pairs, ten differ after Opus, touching four of five page steps. **None** of the T rows for the H63 trio has such a pair. A difference can be a defensible rereading. For example, at p. 120 r05 [the reader](../../../annotations/scholar_loop/ms2930/argue/g01/changes.tsv) explicitly questions a crossed word.

## Can search recover a constraint when it vanishes?

[Search replay](parallel77.py) · [Ranks](parallel.json) · [H62 g01 steps](../../../annotations/scholar_loop/ms2930/argue/g01/steps.tsv)

In S1 the deduction theorem is stated for **closed axioms**. At [p. 92 r17](../../../edition/pages/p092.md) the expert has *nur solche ohne freie Variablen* and the archived image pass has *können solche ohne freie Variablen*. Both keep the key phrase. [P. 90 r18](../../../edition/pages/p090.md) explicitly conditions the preceding equivalence on the axioms having no free variables. That supports the restricted statement. It cannot decide *nur* versus *können* or prove necessity.

I ran the [worker's row search](../../../config/scholar_search/search.py) with the 119 public non-reserved pages in page order, using its first eight nearby hits, which exclude the query page. All probes below were exploratory. The paired passages were already known to the H62 reader.

| Mask one phrase, leave the other page intact | Rank of exact partner before | After | Top hit asking from preceding row after masking |
|---|---:|---:|---|
| p. 90 r18 *keine freien Variablen* | 2 | outside eight | p. 92 r18, one after partner |
| p. 92 r17 *ohne freie Variablen* | 2 | outside eight | p. 90 r17, one before partner |

Opening the top hit with one line on either side recovered both partners. This held again when replacing the 16 paired g01 rows by archived reference, A1 or image-pass strings (formula placeholders retained). These are correlated variants of one case. On the edition, direct search with the same window would also find the first partner at rank five, and miss the second in all eight.

**Check against a nearby distraction.** S1 and S2 each give a span on both pages. Query every line in each span, in both directions, and count any hit on the opposite span of the same step. The other step's span on that same page is a plausible distraction. With intact edition text, the first three hits reach the intended span on 12/16 and the adjacent one on 6/16 (overlap allowed). The archive reference gives 12 and six, A1 and the image pass each give nine and five.

Blank each entire query line separately in the edition. Open one line either side of each hit. The existing search already uses half-weight neighbours. Its first hit reaches the intended span 5/16 times. Asking from the preceding line instead gives 6/16, gaining four and losing three. With up to two windows, ordinary search gets 10/16, combining the two first hits gets 9/16, and asking from both flanks gets 9/16. The two windows can overlap and p. 92 r22 is unavailable. Across the 16 queries, opening two ordinary hits covers 92 rows in total after merging overlaps within each query. Opening the first hit from each flank covers 83. These small spans are adjacent and the rows dependent. This tests finding leads, with no claim of a gain in argument or word accuracy.

## Next comparison

Freeze the claim and the missing hypothesis before retrieval. In g01 vary just the paired reading, propagating it to all textual copies and withholding derived summaries that give the answer. Keep images fixed. With equal reading budgets compare two ordinary windows against one ordinary and one from the preceding intact assertion. Require the reader to give the condition, its row, and a reason it applies in this calculus. Also ask which stronger statement remains unproved. Blind two referees to the arm and score each of those fields and the disputed word separately. Try unseen pairs before promoting the fallback. Keep g01 as a worked example.

## Reproduce

From this folder at this commit with Python 3.12, run the following. The search log and temporary index live only in a temporary directory. The 1927 join emits counts only. The 1934 bounds use only published margins. The outputs replay against the edition and search code at 57f1224c. The same 15 cited pages were unchanged since the H62 publication at 5f80e9d0.

```sh
set -eo pipefail
python -I -B support77.py | cmp - counts.json
python -I -B exposure77.py | cmp - exposure.json
python -I -B parallel77.py | cmp - parallel.json
python -I -B -W ignore::ResourceWarning test77.py -q
```

For a host-only count use `python -I -B support77.py --cohort ANSWERS REVIEWS` with one set of unmodified answer folders and one referee per reviewed answer. Matching subfolders must have the same names, optionally under `readers/`. A subset of reviews is allowed, so verify the totals before comparing. The program rejects repeated or mismatched step labels. Leave private outputs on the host.
