# Join two referees' tables of one proof

Two referees went through two versions of one proof, and each entered every step in a table under labels of its
own.  `first_steps.tsv` is the first referee's table of the proof as first handed in (columns: label; is the
claim true; what the step cites; does the claim follow from exactly that).  A **marked step** is a line whose
fourth column begins with `no`.  The writer of the proof answered every mark (`mend.tsv`) and handed the proof
in again (`answer_v2.md`).  `second_steps.tsv` is a new referee's table of `answer_v2.md`.  That referee had
not seen the first table and names and cuts the steps in its own way.

**Your task:** for every marked step of `first_steps.tsv`, find the line or lines of `second_steps.tsv` that
treat the same step of the proof (the same claim at the same place of the argument), and report what the
second referee entered there.  You do not judge the proof, and you do not judge either referee.

## Rules

Open nothing outside your folder and write nothing outside it.  Edit none of the files you were given.  No
network, no git, no sub-agents.  You need no program; if you use one, only `/project/rocm-venv/bin/python -I -B`.
Never leave a command waiting for input.

## What to hand in

`join.tsv`: one line for each marked step of `first_steps.tsv`, in the order of that table, four tab-separated
columns.

1. The label of the marked step, exactly as in `first_steps.tsv`.
2. The labels of the lines of `second_steps.tsv` that treat this step, each exactly as it stands there, joined
   by ` | `.  Use `answer_v2.md` to see where the step is.  Write `-` if no line treats it (the step was struck,
   or the second referee passes over it).
3. One of: `follows` (the fourth column of every one of those lines begins with `yes`); `marked again` (the
   fourth column of at least one of them begins with `no`); `not treated` (column 2 is `-`).
4. For `marked again`: `same matter` if the second referee's objection is the first referee's objection again
   or concerns what the writer changed in answer to it, `another matter` if it objects to something the first
   mark did not touch.  Otherwise `-`.

Last, `done.txt` with one line.
