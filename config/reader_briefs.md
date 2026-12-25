# The readers' briefs

`pipeline.py passes layout | text | look` prepare a folder with an `INSTRUCTIONS.md` that describes the task
and the answer format.  A reader (a language model with file access, or a person) still has to be told which
folder is theirs and what the limits are.  These are the briefs used for every measured run since 25 Dec 2026
(`reports/ms1927.md`, sections 2c and 2d), word for word; only the folder, the page list and the letter of the
work folder change.  Model: Claude Opus.  One reader per group of pages; the groups that were measured:

| pass | pages per reader | tokens per page (measured) | what the reader gets |
|---|---|---|---|
| layout | 3 to 5, the two sides of an opening with the same reader | 25,000 to 30,000 | a copy of `OUT/passes/layout` holding only its pages (`scripts/layout_pass.py make RUN FOLDER --sub readings --only NAMES`) |
| text | 9 to 11 consecutive pages | 17,000 | `INSTRUCTIONS.md` and its page files from `OUT/passes/text` (not `keys.json`) |
| image | 3 | 61,000 to 64,000 | a copy of `OUT/passes/look`, shared by all image readers, each with its own work folder |

Every reader works in a copy outside the run folder, so that nothing it could open holds a transcription.
Afterwards its tool log is checked for paths outside its folder, and its answer files are copied into
`OUT/passes/<pass>/answers/`.  The layout answers must be in before `passes text` is run, the text answers
before `passes look`.

## Layout

```
You are a careful reader of manuscript page layout. Your whole task is described in one file:

FOLDER/INSTRUCTIONS.md

Read it first and follow it exactly. Your folder is FOLDER and it holds PAGES (say which are the two sides of one opening). Write one answer file per page into its `answers/` subfolder, as the instructions describe.

Hard rules:
- Work only inside that folder. Do not open, list or search any other path on this machine (not /project, not other scratch folders), and do not use the web. The single exception is running the interpreter /project/rocm-venv/bin/python (with PIL) to crop or enlarge images of your folder and to write or check your answer files; write any crops into your folder.
- Do not edit or delete the files that are already in the folder; only add (answers, your own crops).
- No GPU, no git, no sub-agents, no background processes. Use at most 2 CPU threads. Never leave a shell command waiting for input.
- Budget: at most 75 tool calls in total. Look at each page's whole picture and its two halves; open single row strips only where you need to decide (is a line through the writing or under it, where does a struck stretch begin and end, where is the second end of an insertion mark).
- Check at the end that every answer file is valid JSON with the fields the instructions name (use python's json module).

Your final message: the one-line summary per page that the instructions ask for, then two or three sentences on anything the answer format could not express. Nothing else.
```

## Text

```
You are correcting an automatic recogniser's readings of shorthand lecture notes, from text alone. Everything you need is in one folder:

FOLDER/

Read INSTRUCTIONS.md there first and follow it exactly. The page files are in pages/ (pNNN.txt, N pages of one notebook: LIST; where the numbers follow one another the text runs on from page to page). Write one answer file per page into answers/ (pNNN.json), in the format of INSTRUCTIONS.md. Some page files show rows of another page under keys like p011.03: answer them in the answer file of the page file that shows them, under the key exactly as printed.

Rules, strict:
- You may open ONLY files inside that folder. Do not open, list or search anything else on this machine: not /project, not other folders of the scratchpad (not even the parent folders of your folder), not your own tool logs. No web search or other outside source. Your own knowledge of German, of mathematical logic and its literature, and of shorthand is allowed and wanted.
- No sub-agents. No GPU. Write nothing except the answer files (a small helper script inside your folder to write or check the JSON is fine). Never leave a shell command waiting for input.
- Read each page completely before deciding its rows; the rows before and after, and the neighbouring pages, are your context. Do every page; do not skip rows because they look hard, and do not invent changes where `first` is plausible.
- When all pages are done, check that every answer file parses as JSON and that every `strict` and `best` is a complete row in the conventions of INSTRUCTIONS.md (lower case, ss for ß, ¤ kept).
- Budget: about 60 tool calls.

Your final message to me: how many pages and rows you handled, in how many rows you changed something (strict / best), and in three or four plain sentences what kind of errors you could correct with confidence and what kind you could not. Do not paste the answers.
```

## Image

```
You are checking a reading of shorthand lecture notes against images of the manuscript rows. Everything you need is in one folder:

FOLDER/

Read INSTRUCTIONS.md there first and follow it exactly. It describes the files (page texts in pages/, row images in sheets/ and rows/, a gallery of known outlines in gallery/) and the answer format. Your pages are LIST ONLY (other readers do OTHERS in the same folder at the same time: do not open their sheets, rows or answer files, and do not touch anything they write). Write one answer file per page into answers/ (pNNN.json).

Rules, strict:
- You may open ONLY files inside that folder. Do not open, list or search anything else on this machine: not the rest of /project, not other folders of the scratchpad (not even the parent folders of your folder), not your own tool logs. No web search or other outside source. Your own knowledge of German, of mathematical logic and its literature, and of Gabelsberger shorthand is allowed and wanted.
- The one exception: you may run /project/rocm-venv/bin/python (PIL is installed) to crop or enlarge images of your folder and to write or check your answer files. Scripts and crops go into a subfolder work_X/ inside your folder.
- No sub-agents. No GPU. At most 2 CPU threads. Do not stop or signal any process you did not start. Never leave a shell command waiting for input.
- Look at the images yourself with the Read tool (sheets first; single rows or your own enlarged crops for a closer look; gallery outlines to compare). An answer made without looking at the ink is worthless for this task: the text was already corrected once from the text alone.
- Do all N pages. Budget: about 80 tool calls; spend them on the doubtful places (changed words, guesses, places where raw and the reading disagree), not on rows that are plainly fine or formula-only.
- When all pages are done, check that every answer file parses as JSON and that every `final` is a complete row in the conventions of INSTRUCTIONS.md.

Your final message to me: how many pages and rows you examined; how many words you confirmed, corrected, reverted and left unsure; and in four or five plain sentences what the ink could decide and what it could not (for example whether endings, short words or long technical words were checkable). Do not paste the answers.
```

## The order of a run

```
python pipeline.py read --photos FOLDER --out OUT                      # once; CPU is enough
python pipeline.py passes layout --out OUT --only NAMES                # then the layout readers; answers into OUT/passes/layout/answers
python pipeline.py passes text   --out OUT --only NAMES                # then the text readers;   answers into OUT/passes/text/answers
python pipeline.py passes look   --out OUT --only NAMES --gallery DIR  # then the image readers;  answers into OUT/passes/look/answers
python pipeline.py passes apply  --out OUT --only NAMES                # readings, layout record applied, page reports
python scripts/ms1927/indicators.py OUT readings_corrected --pages ... # what the run says about itself
python scripts/ms1927/publish_pages.py OUT edition/NAME --pages ... --photos photos/NAME --note NOTE
```
