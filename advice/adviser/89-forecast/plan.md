# Predict the end of the word on 68.23

Starting at 284d5643, worker through d31bbbfa. I know c17's argument,
the reader's judgement and the restored photograph from study 88.
This is a retrospective check. Before any shape scores I looked up
the counts in the hand index. The four examples of *Umformung* are
all on p. 84. A same-word test confined to this word risks mistaking
one page's peculiarities for general performance.

1. Project ink mask, same six reserved pages excluded. Locate the sign
   in x = 1500–1684, y = 2720–2839 in the extended image. Only y < 2800
   is given to the matcher. Compare it with the largest connected
   writing in each hand-indexed window for *Umformung*, *Formeln*,
   *Importation* and *Exportation*, excluding listed doubts and page
   68. The main challenge is the first two words. *Formeln* scores
   as a single outline. A second check ignores the initial fifth of
   the visible width, allowing for a separate preceding *in*.
2. Fit one template per candidate using visible ink alone. Normalize
   to width 64 using the visible query and the complete template.
   Try isotropic scales 7/8, 1, 9/8 relative to this and translations
   of up to four pixels per axis. Choose the highest cosine of
   softly blurred ink. Without moving it, predict the next 32 rows.
   Record unseen squared error and the cosine over both regions with
   that same fit. Blur each side of the cut separately. I expect the
   *Umformung* match to predict the newly visible end better than
   *Formeln*. Inspect the best and the other three copies separately.
3. Check transfer with synthetic cuts through other known words.
   Use alphabetic forms of length 5–16 ending in -ung or -n, at least
   four hand labels on at least two pages, excluding the four options
   throughout. Hide the bottom quarter of the main component by height.
   For each query pit its own spelling against the most similar visible
   example of any eligible word with the opposite ending. Exclude all
   examples on the query page. Freeze the best visible fit on each
   side. Compare the choice before and after revealing the hidden
   quarter, plus which side better predicted just the hidden pixels.
   Count ties as half. Average within spelling, then within ending,
   then equally over endings. Report changes in both directions.
   My target is an increase of at least five percentage points over
   the visible choice, with neither ending worse.
4. These controls deliberately make the distractor hard. They give the
   correct candidate and its approximate position. They do not measure
   open transcription. No edition changes. Keep figures and caches out
   of Git.
