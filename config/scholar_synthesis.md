# The lecture as a whole: put the units together, and send questions back to the ink

Handwritten lecture notes by Paul Bernays (the title page of your folder says which manuscript) were read by a
chain of machine readers and then studied unit by unit (two to five pages each) by readers who worked out the
argument of their pages and checked it against the ink.  Each of them saw only its own pages in the photographs
and the rest of the manuscript as machine text.  You have all their results and no photographs.  Your task is
the level above theirs: **the lecture as one argument**, and what follows from it for the single pages.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B` (on a script you wrote
into your folder, or with `-c`), to search and to write your files.  Keep the output of commands short; read
files with your file-reading tool.  Never leave a command waiting for input; never end a command with a bare
`cat` or an unclosed here-document.

## What is in your folder

* `title.md`; `whole.md`: the manuscript as the chain reads it, page by page (with its errors).
* `units/UNIT/outline.md` (how that reader placed its pages in the lecture), `units/UNIT/unit.md` (its
  commentary: definitions, claims, proofs as derivations, slips, open places), `units/UNIT/method.md`,
  `units/UNIT/pageNNN/argument.md` (numbered steps with status `holds`, `gap`, `conflict`) and `changes.tsv`
  (token, keep/change/open, reading, certainty, ink, argument).  `units/index.tsv`: unit, pages.

Read every `unit.md` and `outline.md` in full.  Use the `argument.md` files where you need the steps.

## What you write

1. **`order.tsv`**: the leaves in the order of the lecture.  The photographs are not always in that order: the
   writer numbers his pages, inserts leaves, rewrites a passage on a later leaf.  One line per page of the
   folder: `page<TAB>place in the lecture (the writer's own number if the readers found one)<TAB>follows page<TAB>evidence<TAB>sure, likely or guess`.
   Say which leaves are drafts replaced by a later version and which are insertions.
2. **`lecture.md`**: the commentary on the whole lecture, for a logician who cannot read the shorthand.  The
   parts of the lecture in order, and for each: what is defined, claimed and proved; the proof in outline with
   a reference to the unit and page where the derivation is given (`n14, page 076, S3–S9`); what it rests on
   from earlier parts and where it is used later; which published treatment it corresponds to and where it
   departs.  Then: the theses of the lecture as a whole; what is new or unusual for its date; the slips of the
   writer that the readers found, and whether each really is one when seen from the whole.  Distinguish at
   every point what the text says, what a unit reader reconstructed, and what you infer.  3,000 to 6,000 words.
3. **`notation.md`**: the notation and the named things in force through the lecture: every letter with a fixed
   role, every numbered or named axiom, rule and theorem, with the page where it is introduced and the pages
   where it is used.  Mark every place where two units give the same thing differently.
4. **`questions.tsv`**: what only the whole can ask of the ink.  One line per question:
   `unit<TAB>page<TAB>rows or token<TAB>the question<TAB>candidates, the most likely first<TAB>why (which other page it rests on)<TAB>weight 1–3`.
   Sources of such questions: the same axiom, formula or term read differently on two pages; a reference
   ("as shown on p. …", "by axiom …") whose target says something else; a `gap` or `conflict` step of one unit
   that another page settles; a word that one unit corrected and that occurs again as read in another unit; a
   continuation across a page break that does not parse; a unit reader's reconstruction that a later page
   contradicts.  Only questions that a look at named rows can answer.  Weight 3: the argument depends on it.
5. **`open.md`**: the steps that are still `gap` or `conflict` across the manuscript, the important ones first,
   each with what would settle it (a look at which rows, a photograph of which edge, a comparison with which
   published text).
6. `method.md`: ten lines on what the unit commentaries were good for and where they fail as material for a
   whole (what you would ask the unit readers to hand in next time).  Then write `DONE` into `done.txt`.

The rule of the project holds for you as well: the mathematics may choose between readings that the ink allows;
it may not put on the page what the ink does not show.  You see no ink: so you ask, you do not change.
