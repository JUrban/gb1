# Does the photograph help choose whether to revise a real ending?

28 December. Before any new call. [Study 92](../92-qwen-endings/README.md)
showed better completions with more context and no fixes on the
existing endings. I reproduced [study 93](../93-datives/README.md)
and all four tests. Its labels and overall result are known to the
analyst. For the next step put two actual readings in competition
and let the reader abstain. No change to a manuscript or edition.

## Fixed panel

Use study 93's exact selection on development data. Keep all 69
disagreements outside the four study 91 families and score the
four familiar cases separately. Include the eight shared cues as
a named subset of the 69. Report the other 15 additions of n
separately as well. Use only A1 and final image-stage words to
select sites. No reference, previous answer, source label, address
or score in the prompt. The working line is the archived final
one. Mask the target word and hide the words at any other selected
disagreements on that line. Same line context in both conditions.

## Reader

For every place run four isolated local Qwen4 Q5_K_M requests.
Two show the candidate spellings in opposite orders as text.
The other two show those orders with the original line image.
Shuffle all requests. Ask about grammatical expansion, the rival
interpretation, the last stroke if visible, and the most defensible
literal transcription, separately. Allow either spelling, neither
or unresolved. Use temperature zero and 1,536 reasoning tokens.
Preserve incomplete or invalid answers. No second draw on failures.

## Decision and measurement

Use the final image-stage reading as the starting text. A switch
requires both orders to pick A1 for the literal reading. Additionally
report the stricter rule for image calls requiring both orders to
claim visible support at the ending. Report decision coverage,
order disagreements and matches to each candidate, and tabulate
separate choices for grammatical expansion. Score each accepted
switch alone for fixes, harms and ties by whole-row word edits.
Apply all switches within a rule together and report the resulting
edit count on all 519 rows and differences by fold. Keep the four
familiar cases out of the main result. Compare changes made by both
conditions and by only one. Report the no-change and always-switch
controls of study 93. Require an offline replay before scoring.

I expect fewer harms when the two orders must agree than from
always switching. I doubt this makes changes beneficial in total.
I expect at least one grammatical and literal split among the eight
cue cases and fewer than four consistent visible preferences there.
Even a positive total would call for a test on other pages. Stronger
German is not proof of a stroke. Agreement of two orders from the
same model is one check. The model can also invent visual support.
All page data and answers remain on the host. Publish aggregates,
hashes and reusable scripts only.

## Preflight

The [reader](read97.py) found 73 sites on 63 lines from 37 pages.
Every site has an existing line crop on the host. The archives
contain several fields in the same file. The builder projects
them onto the two machine outputs before selection. The two
candidate orders, with and without the line image, give 292
distinct requests. Peak input and output budget is 2,644 tokens.
No prior response enters another prompt.

* Plan SHA-256 `cb8b3636d9ca70a339b3c078d6656db7ee2980bf983e5b0e7cdb6bace180a306`
* Sizes SHA-256 `64790bc13630c0debcf60153e01fa593cfb04de5d6e93f4ee3b0e07c7da49db4`
