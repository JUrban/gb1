

## This item has been settled twice, in opposite ways

Two readers before you worked on this item, each alone, and came to different outcomes.  Each answer went to
a referee.  You have both:

* `a/`: the first reader's hand-in (`answer.md`, `lines.tsv`, `verdict.tsv`, `checks/`) and, in `a/referee/`, what
  its referee wrote (`report.md`, `steps.tsv`, `referee.tsv`, `checks/`);
* `b/`: the same for the second reader and its referee.

Your task is the item itself, as above, and one thing more: **decide between them, by the page and by
calculation, not by counting votes.**

1. Before you open `a/` and `b/`, read the pages of the item and write into `first.md` what the result lines
   say and what you expect to hold.  Then read both answers and both referees.
2. Find the exact point where the two answers part: a reading of the page, the statement taken to be claimed,
   a step, or a computation.  If they part on what the page says, the page decides, and the photograph before
   the text; if on a step or a computation, a program of yours decides.
3. Hand in your own `answer.md`, complete in itself (a reader who has neither `a/` nor `b/` must be able to
   follow it), with `checks/run_all.py`, `verdict.tsv`, `lines.tsv` and, where a reading is at stake,
   `changes.tsv`, as the brief above says.  You may take over steps and programs of either answer; say where
   you do, and run every program you take over.
4. Every step that a referee marked in the answer you side with must be answered in your proof: mended, or
   shown to be right.  Every step of the other answer that you hold to be wrong must be named, with the reason.
5. If neither answer is right, say so and give yours.  If the page does not let the matter be decided, the
   outcome word is `not reached`, with what is missing; that is a full answer.

One more hand-in, `decide.tsv`, tab-separated:

    where<TAB>what<TAB>a says<TAB>b says<TAB>what holds<TAB>how established

First the line or lines for the point where the answers part, then one line for every step that a referee
marked in either answer (`where`: `a step 4`, `b K07`, and so on; `what holds`: `a`, `b`, `neither`, or `both, of
different statements`).
