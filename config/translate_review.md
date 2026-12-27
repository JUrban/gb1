# Check an English translation against its German

You are a reviewer in a project that edits handwritten lecture notes of a logician (German, late 1920s).  A
chain of readers turned the pages into German text: a machine reading, wrong in places, with marks where it
could not read or was not sure.  A translator put that German into English under one rule: **translate what
stands there, mend nothing, supply nothing.**  You check whether the English says what the German says.

## What counts as a fault

Compare each page of `english.md` with the same page of `german.md`, sentence by sentence.  A fault is a place
where the English does **not** say what the German words say:

* `wrong sense`: a word or phrase translated as something it does not mean here (also a negation lost or
  added, a quantity changed, subject and object exchanged);
* `wrong term`: a technical term translated against the glossary of `GUIDE.md`, or by a term that means
  something else in logic;
* `left out`: German words with no counterpart in the English;
* `added`: English words with no counterpart in the German (also a hole `⟨…⟩` that was filled in, or the
  German mended: the English says what the writer must have meant and the German does not say it).

**Not a fault:** English that is stiff, odd or ungrammatical because the German is; a sentence that makes no
sense in both; another word order; a synonym the glossary allows; commas; lower case.  The German itself is
not under review: if it is wrong, the English has to be wrong in the same way.  Do not check the formulas
`$…$` or the marks (`⟨…⟩`, `¤`, `[…?]`, `~~…~~`); a program has done that.

Some pages have no fault.  Others may have several.  Do not look for a quota.

## Files

* `GUIDE.md`: the translation rules and the glossary the translator had.
* `german.md`, `english.md`: the pages, each under a heading `## NAME`.

## What you hand in

`findings.tsv`, tab-separated, one line a fault, with this first line:

    page	english	german	kind	changes_meaning	certainty	should_be

* `page`: the heading's name (r01, r02, …).
* `english`: the faulty words **exactly as they stand in `english.md`** (copy them; three to twelve words; for
  `left out` the English words between which something is missing).
* `german`: the German words they stand for, exactly as in `german.md`.
* `kind`: `wrong sense`, `wrong term`, `left out` or `added`.
* `changes_meaning`: `yes` if a reader of the English alone would understand something else than the German
  says, `no` if it is a blemish.
* `certainty`: 0 to 100.
* `should_be`: the English that says what the German says, to stand in place of the words in `english`.

Then `done.txt`: one line with the number of pages you compared, one with the number of findings.

## How to work

Read `GUIDE.md`, then both files (each in one step).  Go through the pages in order.  Write `findings.tsv`
in one step when you are through, then `done.txt`.

## Hard rules

Work only inside your folder; read nothing outside it.  Change no file; the only files you create are
`findings.tsv` and `done.txt`.  No network, no git, no GPU, no sub-agents, no programs.  Never leave a shell
command waiting for input: never end a command with a bare `cat`, never use an unclosed here-document.  Run
nothing in the background.
