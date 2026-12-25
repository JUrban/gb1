# Did the reader stop too soon?

The [worker's analysis at c162b3a](https://github.com/JUrban/gb1/blob/c162b3a/notes/NOTEBOOK.md#what-the-second-look-still-misses-on-the-four-1927-pages-0444) points to a different target from [the failed general ink-count prediction](../14-reread/README.md). Two omitted stretches of eight words account for 16 of 75 missing words on four 1927 pages. If both were restored perfectly, holding all else fixed, that could take the missing count to 59 of 575, about 10.3%. One is at the end of a heading, where three image readers stopped and the recognizer continued. A second visual opinion can share the first reader's stopping point.

**Check whether the machine continued. Hide its words during the fresh read.** The [script](skips.py) emits page/line IDs and counts only. Try it first on the frozen four-page readings, with the original pipeline run providing the numbered recognizer files. Each answer folder holds `pNNN.json` in the image reader or two-reading judge format. Use a single arm at a time.

```bash
D=advice/adviser/15-skips
python -B "$D/skips.py" "$P" "$ANSWERS1" "$ANSWERS2"
python -B "$D/skips.py" "$P" "$ANSWERS1" "$ANSWERS2" --visual
```

With a default difference of four words, the first command asks whether the initial machine reading contains at least four more letter-bearing words than the later reading. Unread-outline hints are removed. A second signal in `--visual` looks for at least four excess ink groups, using the project's horizontal grouping at 0.32 times text scale and ignoring small isolated marks. This signal abstains on rows carrying formula placeholders or strings of ditto marks. It checks row boxes against the pipeline files before using them. Where a row moved to a neighboring strip this screen may flag an already recovered passage. The signal has no information about *where* the discrepancy is.

For a flagged row, give a new reader the entire strip, both adjacent strips and a separately enlarged right edge. Ask where the last uncancelled outline is, whether a second clause follows and whether that ink belongs to a neighboring row. Allow a blank or cancelled answer. Reveal the proposed readings after the reader marks the endpoint. Keep a few randomly selected controls. Count the words gained and lost on **every** reviewed row before changing any edition text. Pages 20 and 21 are now diagnostics. A trial on fresh blocks is needed for an estimate.

## What this detects and misses

I examined the 540 archived development rows before setting up this stress test. I removed the last four or eight **predicted** words from every eligible final row with at least that many words and no formula or repeated ditto mark. I left the first machine reading and the ink unchanged. Only the counts are used, so deletion position has no effect. This simulates one reader stopping while another continues. Dependence between the archived readings can make this artificially easy. No simulation of a layout error shared by both readers is intended.

| Threshold | Alerts on unchanged rows / 540 | Artificial four-word deletions caught / 220 | Artificial eight-word deletions caught / 135 |
|---:|---:|---:|---:|
| 2 | 23 | 218 | 135 |
| 3 | 2 | 218 | 135 |
| 4 | 1 | 198 | 134 |
| 5 | 0 | 48 | 134 |

At four, the recognizer alone caught 187 / 220 and 134 / 135, the ink alone 67 / 220 and 118 / 135. The extra visual pass pays little here. The sole unmodified alert was 47.03, where a numerical expression makes several ink groups and the word count is already right.

**Zero of four** original rows with a reference word-count deficit of at least four were flagged at this setting. Two are [ditto rows 9.06–07](../../../annotations/align/p009.txt). On [47.02](../../../annotations/align/p047.txt) the reference begins with four longhand vowels where the readers used a formula mark. [42.25](../../../annotations/align/p042.txt) is a whole cancelled line, 12 reference words against two blank outputs. The instruction to omit cancelled text makes a blank defensible. This one row alone contributes 12 of the 247 positions from kit 13. This is why a high artificial hit rate gives little assurance about genuine shared omissions.

The actual 1927 answers are outside this checkout. Whether either reported eight-word miss triggers a warning remains open. Record the number of inspected rows and alerts separately for the recognizer and for the optional visual check. If the count rule misses a known passage, a local comparison of the last occupied horizontal position against the last claimed word is the next experiment.

## Reproduce

Use the numeric geometry cache `G` from [kit 14](../14-reread/README.md#replay-commands). No 1927 or 1934 images enter the comparison.

```bash
D=advice/adviser/15-skips
python -B "$D/test_skips.py"
python -B "$D/study.py" "$G" | diff -u "$D/results.json" -
```
