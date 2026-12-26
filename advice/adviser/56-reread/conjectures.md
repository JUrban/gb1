# Is the second reader missing useful guesses?

26 December. Exploratory analysis after the [primary twelve-page
results](pilot-results.md), before scoring `best`. Use the same
12 pages, then the complete three folds for Opus and Qwen4 after
their primary comparison. Keep Astra to the original pilot here.

Each model's text pass already supplied an optional, more
conjectural reading, which was available to its image reader. Check
the actual complete rows. Fall back from best to strict to optical
as in `correct.py`. Use precisely the primary scoring rows and
reconcile every page with its sealed report. Require the historical
Opus best scores of 191, 194 and 218 on the complete panel.

* Count changed, better, tied and worse rows and how many errors
  the conjectures would save and cost against strict.
* For a distinct conjecture count whether ink took it, kept strict
  or produced a third reading. Break this down by whether the
  conjecture would have helped. A partial reuse is a third reading.
* Give a perfect whole-row selector the optical, strict and ink
  readings. How many more errors could it save with best too?
  Report the reverse contrast for ink added to the three text
  choices. These bounds cannot choose answers without the key.
* As a separate diagnostic, how often could a perfect chooser
  improve the optical reading with just its eight alternatives?
  How many further errors could it save from each reader's text
  and ink? Count only whole rows, with precisely the alternatives
  shown. This does not measure individual words' coverage.

Never pass a keyed choice, edit or example back to a reader. No
change to the primary series. No page or threshold selection.
