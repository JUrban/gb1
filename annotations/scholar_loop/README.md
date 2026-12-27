# The scholar loop: what its readers wrote

Made by `scripts/scholar_publish.py` from the readers' folders; nothing here is edited by hand.  The method, the
stages and what each is measured to do: `reports/scholar_loop.md`.  Registration and result of every experiment:
`notes/NOTEBOOK.md`, entries H35 to H75.  Every folder has a `PROVENANCE.json` (stage, brief, model, readers,
tokens, sources).

    ms2930/   Mathematische Logik 1929/30 (on the expert transcription; six pages are held back and are in no folder)
    ms1927/   the 1927 notebook (on our own machine reading)

    units/                 stage 1: the argument of every page, proposals, the loop record
    lecture/               stages 3 and 5: the account of the whole lecture, notation, order, questions
    questions_informed/, questions_plain/     stage 4: the lecture's questions at the ink, two arms
    false_questions/       the control of stage 4: questions that argue for a wrong word
    ledger/                stage 6: every claim a program can decide, the programs, the proofs
    ledger_control/        the control of stage 6: formulas changed on purpose (PLANTED.tsv in each reader's folder)
    unread_ledger/, unread_plain/     formulas hidden as unread (HIDDEN.tsv), two arms
    results/               stage 7: the table of results, the faults on the paper, corrections of the account
    results_second/        the same by a second reader who did not see the first
    next/                  stage 8: one reader for each open matter of the table of results; results_amended.tsv
    argue/                 stage 8b (H62): one reader for each matter no program decides; answer.md, steps.tsv (the
                           argument step by step: on the page, supplied, from the lecture), results_amended.tsv
    argue_referee_sonnet/, argue_referee_opus/     the referees of those answers (report.md, referee.tsv, steps.tsv); for
                           1929/30 two an answer, for 1927 one and a second where the script rule calls one
    argue_search/, argue_search_referee_sonnet/     H63 (1929/30): three of those matters argued again by readers with a search
                           over the rows of the whole lecture; first.md (the view before the first search), search_log.tsv
    inkcheck/h64/          H64 (1929/30): the ink predictions of those three answers, checked by two judges who were told
                           nothing of the argument (spec.json, key.json, the judges' answers, score.json)
    mend_argue/            stage 10d (H65, 1927): the writers of five argued answers answer every step the referee
                           marked, with a search over the whole notebook: first.md, answer_v2.md, steps_v2.tsv, mend.tsv
                           (for each mark also what the ink shows and where the missing condition was found)
    mend_argue_referee_sonnet/           the referees of the mended answers
    mend_argue_referee_control_sonnet/   the control (H66): referees of the same answers as they were before mending
    referee/               stage 9: a referee for each proof of stage 8; folders ending in x were given a proof with an
                           error put in on purpose (flaw.tsv says which)
    referee_second_brief/  H47, H48: the brief that tests every step against what it cites (steps.tsv); for 1929/30
                           on errors made to order (folders ending in x) and on the proofs as handed in
    referee_first_brief_on_the_same_plants/     H47: the first brief on the same errors
    referee_third_brief/   H49: a brief with a fifth column (does the result rest on the step); not adopted
    referee_second_brief_sonnet/   H49: the second brief with claude-sonnet-5-6 as the referee, on the same proofs
    mend/                  stage 10 (H50, H52): the writer answers each marked step (mend.tsv: mended, corrected,
                           struck, kept), the proof after it (answer_v2.md), the table it was given
    mendref/, mendref_sonnet/      the mended proofs before a new referee (H50: Opus; H52, H54: Sonnet)
    mend_false_mark/       H53, the control of stage 10: each table holds one mark that is false (false.tsv)
    mend_round2/, mendref_round2_sonnet/     H56: a second round, on every mark the Sonnet referee of the mended
                           proof made (true proofs only), and a new Sonnet referee on what came back
    mendref_with_labels_sonnet/    H57: the referee of a mended proof is given the labels of the first table
    mendref_short_prompt_control_sonnet/    H58: the same referee without the labels, under the 15-minute prompt
    sweep/                 H70 (by scripts/scholar_publish_sweep.py): one Sonnet reader for the results of each unit that
                           the table still had as stated and only tested, or not checked; lines.tsv (the reader's
                           own word for each result line: proved, proved by hand, refuted, nothing to prove, not
                           reached), items.md, results_amended.tsv (the table after the sweep), scope.tsv where a
                           new status needs a note on what exactly fails
    sweep_referee_opus/    the Opus referees of those answers: one for each item with a line that has a proof or a
                           refutation and a proposed status
    sweep_reread/, sweep_reread_referee_sonnet/     1927: the one item whose answer did not stand, read again by an
                           Opus reader, and its Sonnet referee; both lines of the item are held
    sweep_last/, sweep_last_referee_sonnet/         H75, 1927: the one line the sweep's reader had not reached, read by
                           an Opus reader, and its Sonnet referee
    sweep_decide/          H75, 1927: a reader who decides between the two opposite answers to one item (sweep/u03 and
                           sweep_reread/o01, each with its referee): answer.md, first.md (written before it opened
                           them), decide.tsv (where they part; every marked step), lines.tsv, the programs
    results_latest.tsv     the table of results as it stands after all rounds: 11 columns; the status of a line is
                           column 10 where that is not "-", column 7 otherwise
    laid_down/             H73, H73b (by scripts/scholar_publish_noproof.py): what the page does with a line (laid down,
                           or claimed), asked blind of an Opus and of a Sonnet referee for the lines a sweep reader
                           called "nothing to prove", with hidden controls: the lines as given, both answers,
                           key.tsv, the counts, results_amended.tsv (the table after this stage: with the status "laid down by the page"
                           and, for 1927, "stated, proved by a reader in a narrower form" of H74)
    ms2930/doubts.md, formula_doubts.tsv      the doubts on the transcription, with the calculation beside them
    ms2930/agenda_doubts.tsv                  what the readers of stage 8 entered at the ink

**How to read these files.**  Everything here is the work of readers of one family (`claude-opus-5-6`; in the
folders whose name ends in `_sonnet`, and for the writers of the false marks, `claude-sonnet-5-6`; each
PROVENANCE.json names the model).  A reading
"shown in the ink" is that family's testimony and no more; the 1929/30 transcription is never changed, and every
proposal on a transcribed row is a doubt for an expert to judge.  A proof "supplied by a reader" or "proved by
hand" in `ledger/` and `results/` has been checked by nobody but its writer, apart from the calculations its
`checks/run_all.py` runs; the proofs in `next/` have each been read by one referee of the same family
(`referee/`), and the report says how many errors put in on purpose such referees find.

**1927.**  The folders of the units h01, h02 and n01 to n22 cover pages on which this project measures readings
against a working transcription that is kept private.  Whoever measures on those pages should not read these
files word by word; the same holds for the argued answers of 1927 and everything made from them (`argue/`,
`argue_referee_*/`, `mend_argue*/`) and for the sweep of 1927 (`sweep*/`, `laid_down/`, `results_latest.tsv`), whose matters reach into those pages.

The 1934 manuscript went through the same stages; its files are not published, only counts (see the report).
