# Where did the rival come from?

After the [first results](results.json) and the worker's [H19a and H19c plan](https://github.com/JUrban/gb1/commit/c9248b1). My prediction about example counts failed in the opposite direction. With counts capped at four, the side with **fewer** examples agrees with the reference for 115 of the 134 unequal repairs and 49 of the 103 unequal residuals.

Possible explanation to check next. For a repair the decoy is always the original A1 suggestion. The first reading uses a lexicon and language model. Such a decoy may be disproportionately likely to be well represented in the gallery. In the residuals, separate cases by the first reading at the same unambiguous reference index.

* First = strict image, both different from reference. This most closely reproduces where the decoy came from. I expect the rule to recover some of its advantage here.
* First = reference, image different. An actual change away from the reference. Preferentially choosing the less exemplified word could now **hurt**.
* A third first word, or no unique first position.

Measure the same four-capped count rule on each, including separate results requiring *both* candidates represented and reporting ties. Show how always choosing the side different from the first would perform where the comparison is available. That rule receives extra information about provenance. Also average the ink ordering decisions by unordered pair to check how much a repeated confusion drives the original result. This is a selection diagnostic after scoring, on the identical cases. No new parameters to tune or new judgments.
