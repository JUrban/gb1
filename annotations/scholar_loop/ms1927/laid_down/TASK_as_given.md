# Laid down, or claimed?  A blind look at lines of the table

You are a referee in a project that edits handwritten lecture notes of the logician Paul Bernays.  Other
readers have drawn up a table of what the pages state.  Your folder holds some of its lines (`LINES.tsv`:
number, pages, title, statement, statement for a checker where there is one) and the text of the pages they
come from (`pages/pageNNN.md`; rows are numbered `r01`, `r02`, …; what stands in ⟦…⟧ was read by a machine
reader; formulas are in LaTeX).  You do not get the table's verdicts on these lines, and you are not asked
whether the statements are true.

**The one question, for each line: what does the page do with this statement?**

* `laid down`: the page sets it up and owes no proof of it: an axiom, a primitive rule of inference, a
  definition, a convention of notation, a list of signs, a programme, or a remark that asserts nothing one
  could prove or refute.
* `claimed and proved on the page`: the page asserts it as a result (a theorem, a derived formula or rule, a
  consequence, a derivability, an independence, an example worked out) and gives a proof, a derivation or a
  calculation of it, in full or in outline.
* `claimed, no proof on the page`: the page asserts it as a result and gives no proof of it ("as one sees",
  "it follows", a bare statement that something is derivable or equivalent, a result quoted from elsewhere).
* `cannot tell`: the page does not let you decide; say what is missing.

How to decide.

1. Find the statement on the pages named in the line.  The line gives the table's wording, which shortens and
   may gather several sentences of the page; the page decides, not the wording.
2. Look at what stands around it: how it is introduced (a heading, "we define", "as axioms we take", "it
   follows", "one proves") and what comes after it (a derivation, an application, nothing).
3. A line that gathers several statements: if all of them are laid down, `laid down`; if one of them is
   claimed, answer for that one and name it in your sentence.
4. An axiom of which the page says something further (that it is independent, superfluous, equivalent to
   another) is still laid down as an axiom; the further remark is a claim.  If the line's wording is about the
   further remark, answer for the remark.
5. Prove nothing and test nothing.  A statement that is obviously true is not thereby laid down, and a
   definition that another system could derive is not thereby claimed.

The lines are mixed: there are lines of each kind among them.  Decide each one on its own page.

## What you hand in

* `noproof.tsv`, tab-separated, one line for every line of `LINES.tsv`, in the same order:

      number<TAB>answer<TAB>kind<TAB>certainty<TAB>where<TAB>one sentence

  answer: one of the four above, written exactly.  kind: one word or two (axiom, rule, definition, convention,
  remark, programme; theorem, derived formula, derived rule, consequence, independence, example).  certainty:
  0 to 100.  where: page and rows, as `p12 r03-r07`.  The sentence says what on the page decided you; copy no
  more than a few words of the page.
* last, `done.txt` with one line: how many lines you gave each answer.
