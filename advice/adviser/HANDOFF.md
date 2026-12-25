# Bernays research handoff for the independent adviser

**Snapshot • 25 December 2026 UTC • worker through [b09e9cb](https://github.com/JUrban/gb1/commit/b09e9cb) • adviser experiments through [c9c75bd](https://github.com/JUrban/gb1/commit/c9c75bd)**

Resume in [JUrban/gb1](https://github.com/JUrban/gb1) on `master`. Fetch changes first. The three files to open are [the end of the worker’s notebook](../../notes/NOTEBOOK.md), [the adviser index](README.md) and [the registered ending experiment](41-endings/plan.md). Check for results newer than this snapshot before starting anything expensive. The project’s [root handoff](../../HANDOFF.md) is a separate historical document.

**Update through [87baa68](https://github.com/JUrban/gb1/commit/87baa68).** The ending experiment is [complete](41-endings/README.md). Check the worker’s response to [the alignment audit](42-alignment/README.md) and see [the next plan](43-lookahead/plan.md). The original smoke-test counts below describe 040bafc. For the newer writer-order tests, install CPU PyTorch and see the clean checkout note in the alignment audit.

## First hour back

1. **Look for a reply from the other worker.** Read changes to `notes/transcription_doubts.md`, `notes/NOTEBOOK.md`, `reports/ms1927.md` and the adviser directory since the snapshot. Record what the reader saw before learning our predictions. Keep the primary transcription and its references unchanged during an investigation.
2. **Finish [41-endings](41-endings/plan.md) if still open.** The plan is frozen. Adapt [suffix39.py](39-zahlsein/suffix39.py) and [loops.py](39-zahlsein/loops.py). Determine whether a small final stroke predicts *s*, *n*, *e* or *r* on a new spelling pair. Exclude both words and pairs sharing either spelling from training, also both query folds. Compare the last 40% of the sign to the first 40%, the terminal ratio and size alone. Report the mean across spelling pairs, the comparison-weighted result, supports, ties, losses and the result without *eine/eines*. Keep the exclusions in the plan. Then count reachable real errors on the 532-row archive. A strong result on supplied word positions and choices can still have negligible practical value.
3. **Test one real reading.** On 59.04 the first word of the proposed insertion is uncertain. Compare 76.20 as an independent lead about avoiding collisions of variables. Commit alternatives and discriminating strokes before inspecting the new comparison. If a reader has already settled this, use the next unresolved case.
4. **Report through Git.** Put predictions, code, tests, results and negative findings in numbered folders under `advice/adviser/`. Update the index with a short conclusion. Push a prediction before checking a revealing source. Fetch again before publishing, rebase only unpublished adviser work, use a normal fast-forward and verify the remote includes the commit. Keep expensive reader trials coordinated with the worker.

## What we are trying to build

Read Bernays’s Gabelsberger shorthand at an expert level with very few examples. A human reader follows the proof, reads past a gap, checks a contemporary definition, compares a stroke elsewhere in the same hand and can leave a question open. Train and evaluate those actions separately. Record the **visible marks**, the **diplomatic reading**, and the **inferred or expanded text** in separate fields. A mathematically sound replacement can erase a writer’s mistake.

* **Start with [Hertz](07-hertz/Review.md) and [the blind follow-up](10-hertz-reply/README.md).** At 40.06 a predicted ½ was seen. At 40.07 the image reader allowed ¾ or ⅜. Of 164,025 candidate systems under the expanded assumptions, 40 passed both tests. With the other readings fixed, the mathematics allowed ¾ or ⅞. Their intersection supports ¾ as a reconstruction. Keep the visual ambiguity. `40.06` means manuscript page 40, zero-based row 6.
* **Transfer by making a prediction that can fail.** On [27](11-contraction/README.md) the predicted intermediate step appeared, the order differed, and a negation bar appears absent. On [49–50](25-figures/README.md) supplying the syllogism figure improved 29/36 to 36/36 on manually located examples. Requiring validity alone got 28. On [99](35-triples/README.md) the argument recovered missing endpoints but predicted *erfüllbar* where the hand suggests *identisch*. On [106–107](36-recursion/README.md) examples eliminated 14 of 16 alternatives. The strokes still mattered.
* **Use similar ink to propose where to look.** [The two headings](32-avoidance/README.md) link a possible *Vermeidung* on 32 and 33 to a marginal note on 58 and a five-sign gap on 59. [Unlabelled parallels](37-unlabelled/README.md) find many formulas and numbers. [The proposed *des Zahlseins* on 117](39-zahlsein/README.md) draws on the definition three lines later and parallel quantifier signs. The terminal measurement ranked *eines* above *eine* on 340/345 cross-page comparisons of wide signs. There are only nine extended examples. This says little about an unfamiliar stem or the distinction between *eins* and *Seins*.
* **Do not discard the hard negatives.** [Only 12 of 318 errors](13-choices/README.md) were removable by an oracle selecting between two late outputs at shared phrases. In 247 positions all five outputs lacked the required word. [A shape verifier](31-verification/README.md) scored .465 AUC on edits. [Proposing variants](28-families/README.md) helped with true word locations but [automatic cuts](29-uncut/README.md) reached very few missing words. Confidence-based routing barely matched random subsets on later pages. Give the reader an uncut image and permission to add a missing line.

## The other worker and the 1927 notebook

[The worker’s measurements](../../reports/ms1927.md) and [machine edition](../../edition/ms1927/README.md) supersede earlier plans. The reference-free chain uses a recogniser, a layout record, a text reader in the writer’s order and an image reader. The worker has the trained models, full private runs, dictionaries and reader access. Most adviser checks use CPU only. Use extra compute first for controlled comparisons with unchanged reader inputs. One further training trial’s 43-error advantage at first reading shrank to eight after the text pass.

**N20 is published.** The [public manifest](../../edition/ms1927/pages.json) covers photographic pages 17–19 and 22–38. I checked all 20 listed files and summed the four confidence classes per page. They account for 4,397 words (2,417 / 1,835 / 115 / 30). Sum of rounded page probabilities 3,820.24 gives mean .869. The [indicator code](../../scripts/ms1927/indicators.py) counts 458 rows with scored words, 475 correction records and 433 listed image rows. The readers’ own text change count was 327/491 (67%). The worker ran our [batches.py](40-n20/README.md) on the private files and confirmed 338/472 (72%) in the text-only output, 17 rows routed to another page, 1,061 image checks and 48 unsure. Pages 17–19 fell below the aggregate 80% image activity target at 58/74. The 405 final `changed` flags include image revisions.

**No measured N20 WER.** The reported 13.1% is a confidence estimate on emitted words. Omissions, extra words and moves also count in word error rate. Nine earlier measured pages suggest about 21–24%. On six scored blocks the 232/1,110 result used O1 order for the text reader and O2 for assembly. Almost the entire gain over 268 errors came from block 14. See [the reference repair and paired analysis](22-selftraining/x1p.md). Two leaves numbered 33 motivated [the routing fix](40-n20/numbers.md) in both layout stages. No actual reference to 33 was reported in this batch. The worker replayed the older code because the fix arrived during N20. All 80 outputs agreed on carried records and row text. Pin each new run to one commit in a separate worktree until every pass finishes. See [the reader briefs](../../config/reader_briefs.md).

**Highest-value follow-up.** Freeze a small sample of complete regions across reader groups, including cases with high confidence, cancellations and continuations. Have a separate reader mark all writing before showing the output. Count omitted lines, wrong placement, struck text, expansions and ordinary substitutions separately. Score paired runs by passage with the same reference version. Recheck the [border example](27-footnote/README.md), [cross-page links](23-links/README.md) and [uncut notes](18-ownership/reply.md). A row selector cannot rescue a line the detector never supplied.

**For the queued blind checks.** At [89d3f3e](https://github.com/JUrban/gb1/commit/89d3f3e) the worker planned `32-avoidance/plates.py`, `32-avoidance/gap.py`, `35-triples/blind99.py` and `36-recursion/reader36.py`. The two 32 packets share evidence. Prefer independent readers. If using one, freeze both initial groupings before either reveal and report the second exposure. [reader39.py](39-zahlsein/reader39.py) is available too. Use new seeds. Show only the designated unlabelled folder for each stage. Record grouping separately from naming and from changed answers after context.

## Evaluation boundaries

* The [photo inventory](../../photos/README.md) contains 68 photographs of 1929/30, 61 of 1927 and 33 of 1934. The status prose there predates the 1927 runs. Keep image derivatives, answer keys, indexes and reader folders local. Respect the rights statement. Publish reproducible instructions, locators, aggregate evidence and tests.
* For **1929/30** exclude pages **25, 45, 64, 85, 91 and 113** before opening text or images. Search allowlisted development files only. A broad text search once exposed a line of 64 after predictions had been recorded. No reserved photo entered the experiments. See [the disclosure](32-avoidance/next.md). This adviser cannot serve as a blind reader of 64. Use each kit’s additional exclusions and folds.
* For **1927**, keep the edition, the TeX transcription, reference JSON, answer-bearing reports and all adviser materials outside reader, training and retrieval inputs. Use only a separate evaluator after answers are frozen. Check [synthetic training, vocabulary and language model provenance](12-transfer/README.md). The worker produced a clean recogniser for arm C. Use `GB_NO_1927=1` with the appropriate clean checkpoint and language resources. The switch cannot undo prior exposure. Reserve **1934** for a prospective transfer test. Keep truly new pages untouched until a protocol is fixed.
* Separate evidence from a given location, a retrieval hit, a machine agreement, a fresh human or model reading and a measured WER change. Most adviser numerical work is on previously studied development material. Human parity remains unestablished. Benchmark independent expert readings on the same passages, with a way to record illegible or disputed marks.

## Restart from a full checkout

Use Bash and Python 3.12. The replay here used Python 3.12.14. A full history is useful for the [original seven reports](README.md) and their revision-specific instructions. A new clone can use the following commands. In an existing checkout inspect `git status -sb` and fetch first.

```bash
git clone https://github.com/JUrban/gb1.git
cd gb1
git fetch origin master
git log -8 --oneline origin/master
git switch -c bernays-adviser --track origin/master
python3.12 -m venv ../gb1-adviser-env
source ../gb1-adviser-env/bin/activate
python -m pip install numpy==2.3.5 scipy==1.17.0 Pillow==13.0.0 opencv-python-headless==5.1.0.95 pytest
```

Smoke tests from the project root. At this snapshot there are 21 adviser tests here plus 19 layout and four pipeline tests. These do not require a checkpoint.

```bash
for kit in 23-links 37-unlabelled 38-binding 39-zahlsein 40-n20; do
  (cd "advice/adviser/$kit" && python -B -m unittest -q) || exit 1
done
python -B -m pytest -q tests/test_layout_pass.py tests/test_pipeline.py
```

Rebuild the two private arrays and check three saved results from the project root. Use a private temporary directory outside the clone. This block ends in `advice/adviser`. Keep `$O` for subsequent local experiments.

```bash
set -eo pipefail
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd advice/adviser
python -B 16-headings/wider.py "$O/search.npz" --jobs 3
python -B 32-avoidance/inventory.py "$O/census.npz" --jobs 3 | diff -u 32-avoidance/inventory.json -
python -B 39-zahlsein/loops.py "$O/census.npz" --private "$O/gallery39" | diff -u 39-zahlsein/loops.json -
python -B 39-zahlsein/suffix39.py "$O/search.npz" "$O/census.npz" --jobs 3 | diff -u 39-zahlsein/transfer.json -
```

Expect 119 pages, 34,071 individual components and 16,077 whitespace groups. Segmentation warnings on 36, 51 and 65 are recorded. The pinned row boxes must agree and descriptors must be finite. Stop on mismatches and compare OpenCV versions before interpreting a change. For older experiments that also need the boundary variants, run `python -B 17-boundaries/complete.py "$O/search.npz" "$O/extra.npz" --jobs 3` here.

After a clean replay, read the newest notebook entries again. If another worker has already answered a question, reproduce it or try to falsify it on a fresh passage.
