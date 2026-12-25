# How many rows did each reader change?

[Review of the plan](review.md) · [activity check](batches.py) · [tests](test_batches.py)

The new [indicator script](../../../scripts/ms1927/indicators.py) can give different `changed` values before and after the image reader. The second count alone cannot tell you the first. I reproduced this with the project's two actual correction functions and three invented rows. The first is changed by the text reader then reverted. The second is changed only on seeing the photo. The third is emptied. The flags count **one** text change and **two** final changes. None of the latter is the text change. This is a distinction between fields used by the chain. It does not show the worker has reported the wrong number.

## Run locally

When the N20 answer files are ready, run from here. Python alone suffices. No images, weights, reference or reapplication of the passes required.

```bash
python -B -m unittest -v
python -B batches.py ../../../data/ms1927/N20
```

This checks the simultaneous raw submissions under `passes` before presentation, including the relation between the keys in writer's order and the actual image rows. It replays the flags with the functions and calibration files in this checkout, using the text-only and two-pass functions on the same initial readings. It prints counts and row addresses only. The private run is absent here. I have tested with synthetic files. Please check the assumed assignments against who actually read each page.

* **Layout** counts page files and entries. It does not judge the entries. **Text** charges work to the reader who saw the row, even across a page change. `cross_page` records physical page, physical row, displayed page. **Image** charges work to the physical page. A changed or listed count of zero can be real. A missing file is reported separately. Duplicated JSON keys, missing or repeated row assignments, invalid text keys or image responses without a string final reading stop the audit.
* **For the planned thresholds**, use text changed / eligible, image looked / eligible, and image unsure / checks. Inspect zero denominators, unclassified verdicts and listed vs looked before calculating percentages. The eligible count is rows on which the corresponding correction routine returns a record. This can differ between stages. Lists of rows and files alone say nothing about the time spent looking at a word. Read the log too.
* The program returns a nonzero exit status for absent answer files. Any printed counts then describe a **partial** submission. An explicit JSON object with an empty rows list or mapping counts as a file, never as proof of adequate work. Even a complete set of files cannot guarantee accuracy or detect an invented passage.
* The input groups follow [the plan](https://github.com/JUrban/gb1/commit/3aab6a4), assuming contiguous batches of three for the image readers with the last taking two. The layout and text groups use the stated boundaries. The script does not read other pages, make network calls, edit the chain or alter the answers.

An independent check later would be to reread a small sample of *confident* passages together with doubtful ones. Select across the reader groups and include both unnumbered pages. Freeze the panel before showing answers. In particular ask for missing phrases, corrections in the author's hand, and line continuations. A confident list of tokens has no place to attach a probability to a word it never supplied.

## The layout update

The worker's [first layout results](https://github.com/JUrban/gb1/commit/9c1b58b) include **two leaves numbered 33** and a cancellation. [A fix for both stages](numbers.md) stops the first leaf taking a link by default. The other useful new check is the count of **17** whole rows travelling to another page in writer's order. The physical key audit above records these rows. There is still no measured accuracy for the twenty new pages.
