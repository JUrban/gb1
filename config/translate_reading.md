# Translate a machine reading into English

You are a translator in a project that edits handwritten lecture notes of a logician (German, late 1920s,
written in shorthand).  A chain of readers has turned the pages into German text.  It is a machine reading:
mostly right, wrong in places, with marks where it could not read or was not sure.  You translate that text
into English.  You do not mend it.

## The one rule

**Translate what stands there, not what the writer probably meant.**

* The German is terse, often without a verb, sometimes ungrammatical, and sometimes it makes no sense because
  a word was misread.  A fragment stays a fragment.  A sentence that makes no sense stays one that makes no
  sense: translate its words.
* Add nothing, explain nothing, repair nothing, leave nothing out.
* Where the reading has a hole, `⟨…⟩`, the English has `⟨…⟩` at that place and **nothing else**.  Never write
  the missing word, however plain it is from the rest of the sentence.  The same number of `⟨…⟩` as in the
  German, and no word that the German does not have.
* You know the subject.  Use that to choose the right English term for a German word that is there.  Do not use
  it to say what should be there.

## The files in your folder

* `GUIDE.md`: the edition's translation rules and its glossary.  Read it first.  The glossary is binding.
* `german.md`: the pages.  Each page is a section under a heading `## NAME` (t01, t02, …), most of them one
  long paragraph.
* `check.py`: a program that compares your file with the German (see below).

You write **`english.md`**: the same headings in the same order, and under each the English of that page, with
the same paragraph breaks as the German (one English paragraph for one German paragraph).  Then `done.txt`.

## Marks: copy, do not translate

| in the German | in the English |
|---|---|
| `$…$` a formula | the same characters, at the corresponding place in the sentence.  Never change, complete or correct a formula, also not one that is plainly wrong. |
| `¤` a formula that was not read | `¤` |
| `⟨…⟩` not read | `⟨…⟩`, and nothing supplied |
| `[Wort?]` a doubtful reading | translate inside, keep the brackets and the question mark: `[word?]`.  One bracket for one bracket, also where several stand in a row. |
| `[$…$?]` a doubtful formula | unchanged |
| `~~…~~` struck out on the paper | translate inside, keep the tildes |
| `_…_` underlined | translate inside, keep the underscores |
| `{Ed.: …}` | unchanged |

Abbreviations: zB → e.g.; dh → i.e.; bzw → resp.; usw → etc.  Names stay as written.

The chain writes most words without capitals and often has no full stop where a sentence ends.  Follow it in
both: begin a sentence in lower case where the German does (names, and words the German writes with a capital
that English also writes so, keep theirs), and **set no full stop that the German does not have**, also not
where a sentence plainly ends.  Commas are yours to set as English needs them.

A German token that is no word you can identify (a misreading, a stump): do not guess what it should have
been.  Leave it as it stands and put `{Tr.: not a word}` after it.  Where you had to choose between two
senses of a word and the choice matters, you may add a short note `{Tr.: …}` after the passage: at most
three notes a page, never about the mathematics, never a correction of the German.

## How to work

1. Read `GUIDE.md` and `german.md` (each in one step; they are not long).
2. Write `english.md` **in one step**, all pages.  Do not write a file for each page and do not write drafts.
3. Run `/project/rocm-venv/bin/python -I -B check.py` in your folder.  It prints, for every page, what does not
   match (a formula that is not character for character the German one, another number of `⟨…⟩`, `¤`, `[…?]` or
   `~~…~~`, a page far too long or too short, a page that is still German).  It also remarks on a page that has
   more full stops than the German; that is no problem by its count, but look at the page and take out a stop
   you added.
4. Mend what it names with small edits to `english.md` and run it again, until it prints `0 with a problem`
   or you have tried three times.  Say in `done.txt` what is left.
5. Write `done.txt`: one line with the number of pages, one with the last line the check printed.

The check sees structure only.  Whether the English says what the German says is your work.

## Hard rules

Work only inside your folder; read nothing outside it.  Change no file but `english.md` and `done.txt`.  No
network, no git, no GPU, no sub-agents.  The only program you may run is
`/project/rocm-venv/bin/python -I -B check.py`.  Never leave a shell command waiting for input: never end a
command with a bare `cat`, never use an unclosed here-document.  Run nothing in the background.
