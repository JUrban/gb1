#!/usr/bin/env python3
"""Puts what the scholar loop produced into the repository: annotations/scholar_loop/MANUSCRIPT/STAGE/...

Only what the readers wrote (no photographs, no tools, no cuttings), by `scholar_loop.py export`, plus the files of
the whole-lecture readers and of the results readers, and in every folder a PROVENANCE.json (chain, brief, model,
number of readers, tokens, the notebook entry that registers and reports the stage).  The 1934 manuscript is not
published: nothing of it is touched here.  Pair packets (they hold words of the 1927 working transcription) and
the second-round folders are not exported.

    python scripts/scholar_publish.py            # writes annotations/scholar_loop (a folder that exists is refused)
"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.environ.get("SCHOLAR_PUBLISH_DEST") or os.path.join(HERE, "annotations", "scholar_loop")      # the variable: a trial run elsewhere
MODEL = "claude-opus-5-6"
SONNET = "claude-sonnet-5-6"
D = "data/loop"

# (manuscript, stage folder, [source OUT folders], brief, notebook entry, what the readers had, extra flag)
STAGES = [
    ("ms2930", "units", [f"{D}/L1/c2930"], "config/scholar_loop_2930.md", "H35",
     "30 units of four pages: the page text (expert transcription on T rows, machine reading on M rows), photographs, cuttings, notation"),
    ("ms2930", "questions_informed", [f"{D}/L3/q2930/questions"], "config/scholar_loop_questions_2930.md", "H40",
     "the questions of the whole-lecture reader with its reasons and expected readings, the unit's pages and every page a question names"),
    ("ms2930", "questions_plain", [f"{D}/L3/q2930/questions_plain"], "config/scholar_loop_questions_2930.md", "H40",
     "the same questions as places only, without reasons or expected readings"),
    ("ms2930", "false_questions", [f"{D}/L4/falseq/questions"], "config/scholar_loop_questions_2930.md", "H42",
     "45 questions made to be false (a wrong word argued for, at places where the transcription is not in doubt), in the form of the real ones"),
    ("ms2930", "ledger", [f"{D}/L4/ledger/p2930"], "config/scholar_ledger.md + config/scholar_ledger_2930.md", "H41",
     "the unit's pages, the first reader's files, the lecture account, the formulas of the question round, a checker (config/scholar_tools/logic.py)"),
    ("ms2930", "ledger_control", [f"{D}/L4/ledger/ctl2930"], "config/scholar_ledger.md + config/scholar_ledger_2930.md", "H41",
     "eleven units with 26 one-sign errors planted in formulas (PLANTED.tsv); bare folders: page text, photographs, checker, no earlier reader's files"),
    ("ms2930", "unread_ledger", [f"{D}/L4/unread/ledger"], "config/scholar_ledger.md + config/scholar_ledger_2930_unread.md", "H44",
     "twelve units with 48 whole formulas of transcribed rows hidden as unread (HIDDEN.tsv); bare folders with the checker"),
    ("ms2930", "unread_plain", [f"{D}/L4/unread/plain"], "config/scholar_unread.md", "H44",
     "the same twelve units and hidden formulas; no checker, no program that computes with formulas"),
    ("ms1927", "units", [f"{D}/L1/d27", f"{D}/L1/h27", f"{D}/L1/n20", f"{D}/L1/n79"], "config/scholar_loop.md", "H35",
     "28 units of the 1927 notebook: the chain's own reading (no transcription is used), photographs, cuttings, notation"),
    ("ms1927", "questions_informed", [f"{D}/L3/questions/{x}" for x in ("d27", "h27", "n20", "n79")], "config/scholar_loop_questions.md", "H38",
     "the questions of the whole-lecture reader with reasons and expected readings"),
    ("ms1927", "questions_plain", [f"{D}/L3/questions_plain/{x}" for x in ("d27", "h27", "n20", "n79")], "config/scholar_loop_questions.md", "H38",
     "the same questions as places only"),
    ("ms1927", "ledger", [f"{D}/L4/ledger/d27", f"{D}/L4/ledger/h27", f"{D}/L4/ledger/n20", f"{D}/L4/ledger/n79"], "config/scholar_ledger.md", "H41",
     "the unit's pages as the chain reads them, the first reader's files, the lecture account, a checker"),
]
LECTURE = [("ms2930", f"{D}/L1/syn2930", f"{D}/L5/results/r2930"), ("ms1927", f"{D}/L1/syn1927", f"{D}/L5/results/r1927")]
SYN_FILES = ("lecture.md", "lecture_v2.md", "notation.md", "order.tsv", "questions.tsv", "questions_v2.tsv", "open.md", "method.md", "answers_round1.md")
RES_FILES = ("results.tsv", "slips.tsv", "corrections.tsv", "cross.tsv", "lecture_v3.md", "open_v3.md", "method.md", "done.txt", "digest.md", "resultscore.json")


README = """# The scholar loop: what its readers wrote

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
"""


def prov(folder, **kw):
    kw = {**dict(pipeline="scholar loop (meaning and ink, with calculation)", model=MODEL, harness="Claude Code sub-agents, one folder a reader, no network",
                 notebook="notes/NOTEBOOK.md", report="reports/scholar_loop.md"), **kw}
    json.dump(kw, open(os.path.join(folder, "PROVENANCE.json"), "w"), indent=1, ensure_ascii=False)


def doubts_tables(dst, env):
    """ms2930/doubts.md and .tsv (the question round's places with both arms' readings and the calculation), and
    formula_doubts.tsv: every formula of a transcribed row that a reader of any stage reads otherwise, with who
    proposes it and whether a ledger line fails with the formula as typed."""
    import collections, re
    sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
    import scholar_loop as SL
    from formulas import fnorm
    P = lambda x: os.path.join(HERE, x)
    cmd = [sys.executable, "-B", "-W", "ignore", P("scripts/scholar_loop.py"), "doubts", "--questions", P(f"{D}/L1/syn2930/questions.tsv"), "--judge", P(f"{D}/L3/judge2930"),
           "--informed", P(f"{D}/L3/q2930/questions"), "--plain", P(f"{D}/L3/q2930/questions_plain"), "--ledger", P(f"{D}/L4/ledger/p2930"),
           "--md", os.path.join(dst, "doubts.md"), "--tsv", os.path.join(dst, "doubts.tsv")]
    open(os.path.join(dst, "doubts_counts.txt"), "w").write(subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=HERE).stdout)
    arrow = lambda z: re.sub(r"\\(to|rightarrow)(?![A-Za-z])", r"\\seq", z)
    norm = lambda z: tuple(fnorm(arrow(z.replace("$", " "))))
    rows = {}

    def add(page, tok, typed, new, who, calc=""):
        r = rows.setdefault((page, tok), dict(typed=typed, props={}, calc=set()))
        r["props"].setdefault(norm(new), [new, []])[1].append(who)
        if calc:
            r["calc"].add(calc)

    def ledger_side(out, who, skip=()):
        for u, rd in SL.units(P(out)):
            L = {d["id"]: d for d in SL.read_ledger(rd)}
            for pg in u["pages"]:
                base = json.load(open(P(f"{out}/base/{pg['name']}.json"), encoding="utf-8")); ids = json.load(open(P(f"{out}/ids/{pg['name']}.json")))
                f = f"{rd}/{pg['pid']}/changes.tsv"; raw = open(f, encoding="utf-8", errors="replace").read().split("\n") if os.path.exists(f) else []
                for c in SL.read_changes(f"{rd}/{pg['pid']}"):
                    if c["verdict"] == "keep" or c["ins"] or c["id"] not in ids or (u["reader"], pg["pid"], c["id"]) in skip:
                        continue
                    t = base[ids[c["id"]]]
                    if t.get("layer") != "T" or "$" not in t["text"] or "$" not in c["new"]:
                        continue
                    res = {L[i]["result"] for i in re.findall(r"L\d+[a-z]?", next((l for l in raw if l.startswith(c["id"] + "\t")), "")) if i in L}
                    add(pg["number"], c["id"], t["text"], c["new"].split(" | ")[0], who, "fails as typed" if "FAIL" in res else "")

    hid = lambda out, key: {(os.path.basename(f)[:-5], x["pid"], x["token"]) for f in (os.path.join(P(out), key, y) for y in os.listdir(os.path.join(P(out), key))) for x in json.load(open(f))}
    ledger_side(f"{D}/L4/ledger/ctl2930", "ledger, bare folder", hid(f"{D}/L4/ledger/ctl2930", "plants"))
    ledger_side(f"{D}/L4/unread/ledger", "ledger, bare folder", hid(f"{D}/L4/unread/ledger", "masks"))
    ledger_side(f"{D}/L4/ledger/p2930", "ledger")
    for arm, who in (("ledger", "hidden, ledger"), ("plain", "hidden, eye and argument")):
        f = P(f"{D}/L4/unread/{arm}/maskfscore.json")
        for x in json.load(open(f))["each"] if os.path.exists(f) else []:
            if x["second"] == "another formula" and x["keykind"] != "only a brace or a mark":
                add(int(x["pid"][4:]), x["token"], x["original"], x["reading"], who)
    for ln in open(os.path.join(dst, "doubts.tsv"), encoding="utf-8"):
        c = ln.rstrip("\n").split("\t")
        if len(c) >= 9 and c[3] == "T" and "$" in c[4]:
            for j, who in ((5, "question, informed"), (6, "question, plain")):
                m = re.match(r"(.*) \((\d+)\)$", c[j])
                if m and "$" in m.group(1):
                    add(int(c[1]), c[2], c[4], m.group(1), who, "fails as typed" if "required" in c[8] else "")
    T = collections.Counter()
    out = ["# Formulas of transcribed rows of 1929/30 that a reader of the loop reads otherwise.  Made by scripts/scholar_publish.py.",
           "# page, token, as typed in the transcription, proposed reading, who proposes it, different proposals, calculation, is the typed token a formula"]
    for (page, tok), r in sorted(rows.items()):
        props = sorted(r["props"].values(), key=lambda v: -len(v[1])); best = props[0]; who = sorted(set(best[1]))
        wf = all(r["typed"].count(x) == r["typed"].count(y) for x, y in ("()", "[]")) and r["typed"].isascii()
        T["places"] += 1; T["proposed by " + ("one kind of reader" if len(who) == 1 else "two kinds" if len(who) == 2 else "three kinds and more")] += 1
        T["a ledger line fails with the formula as typed"] += bool(r["calc"]); T["the typed token is no formula (brackets, a foreign sign)"] += not wf
        T["more than one proposal"] += len(props) > 1
        T["proposed (also) by a reader who had no earlier proposal before it"] += any(w in ("ledger, bare folder", "hidden, ledger", "hidden, eye and argument") for w in who)
        out.append("\t".join([f"{page:03d}", tok, r["typed"], best[0], "; ".join(who), str(len(props)), "; ".join(sorted(r["calc"])) or "-", "yes" if wf else "no"]))
    open(os.path.join(dst, "formula_doubts.tsv"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    counts = "".join(f"{k}: {v}\n" for k, v in sorted(T.items()))
    open(os.path.join(dst, "formula_doubts_counts.txt"), "w").write(counts); print("formula doubts:\n" + counts, end="")
    # what the readers of the agenda turn entered at the ink: asked from the table of results, a further reading by the same family
    nx = P(f"{D}/L6/next/r2930"); T = collections.Counter()
    out = ["# Readings entered by the readers of the agenda turn (stage 8) on pages of 1929/30: asked from the table of results.  Made by scripts/scholar_publish.py.",
           "# page, token, layer of the row (T transcribed, M machine reading), change / doubt / open / keep, reading, certainty, reader, kind of its item, what it says of the ink, what it says of the argument"]
    marks = {}
    for x in json.load(open(f"{nx}/readers/index.json")) if os.path.exists(f"{nx}/readers/index.json") else []:
        f = f"{nx}/readers/{x['reader']}/changes.tsv"
        for l in open(f, encoding="utf-8", errors="replace") if os.path.exists(f) else []:
            c = [y.strip() for y in l.rstrip("\n").split("\t")]
            if len(c) < 5 or c[2] not in ("change", "doubt", "open", "keep") or not re.search(r"\d", c[0]):
                continue
            pg = int(re.search(r"\d+", c[0]).group()); c += ["-"] * (7 - len(c))
            if pg not in marks:                     # the layer of every row of the page, from the reader's own copy of the page text
                marks[pg] = {}
                for u in x["units"]:
                    t = f"{nx}/readers/{x['reader']}/units/{u}/page{pg:03d}/text.md"
                    for ln in open(t, encoding="utf-8", errors="replace") if os.path.exists(t) else []:
                        m = re.match(r"\s*(r\d+)\s*\|\s*([TMU])\s*\|", ln)
                        if m:
                            marks[pg][m.group(1)] = m.group(2)
            lay = marks[pg].get(c[1].split(".")[0], "?")
            T["places entered"] += 1; T[f"{c[2]}, on a row of layer {lay}"] += 1; T[f"by a reader of an item of kind {x['kind']}"] += 1
            out.append("\t".join([f"{pg:03d}", c[1], lay, c[2], c[3], c[4], x["reader"], x["kind"], c[5], c[6]]))
    open(os.path.join(dst, "agenda_doubts.tsv"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    counts = "".join(f"{k}: {v}\n" for k, v in sorted(T.items()))
    open(os.path.join(dst, "agenda_doubts_counts.txt"), "w").write(counts); print("agenda doubts:\n" + counts, end="")


def main():
    if os.path.exists(DEST):
        sys.exit(f"{DEST} exists: publish into a fresh tree")
    tokens = json.load(open(os.path.join(HERE, "config", "scholar_loop_tokens.json")))
    env = dict(os.environ, GB_NO_1927="1")
    for ms, stage, outs, brief, entry, had in STAGES:
        dst = os.path.join(DEST, ms, stage); n = 0
        for out in outs:
            if not os.path.isdir(os.path.join(HERE, out, "readers")):
                print("absent, left out:", out); continue
            cmd = [sys.executable, "-B", "-W", "ignore", os.path.join(HERE, "scripts", "scholar_loop.py"), "export", os.path.join(HERE, out), dst]
            if stage == "ledger_control":
                cmd.append("--plants")
            print(subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=HERE).stdout.strip().replace(HERE + "/", "")); n += 1
            mk = os.path.join(HERE, out, "masks")
            if os.path.isdir(mk) and stage == "unread_ledger":         # the record of what was hidden, once, beside the first arm
                rows = ["# formulas of transcribed rows that were hidden as unread in both arms (unit, page, token, signs, the formula)"]
                for f in sorted(os.listdir(mk)):
                    rows += [f"{f[:-5]}\t{x['page']}\t{x['token']}\t{x['signs']}\t{x['original']}" for x in json.load(open(os.path.join(mk, f)))]
                open(os.path.join(dst, "HIDDEN.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
        if n:
            units = sum(1 for x in os.listdir(dst) if os.path.isdir(os.path.join(dst, x)))
            prov(dst, manuscript=ms, stage=stage, brief=brief, registered_and_reported=entry, readers=units, readers_had=had,
                 sources=outs, tokens=tokens.get(f"{ms}/{stage}", tokens.get(entry, "see the notebook entry")))
    for ms, syn, res in LECTURE:
        dst = os.path.join(DEST, ms, "lecture"); os.makedirs(dst, exist_ok=True)
        for f in SYN_FILES:
            if os.path.exists(os.path.join(HERE, syn, f)):
                shutil.copyfile(os.path.join(HERE, syn, f), os.path.join(dst, f))
        prov(dst, manuscript=ms, stage="lecture", brief="config/scholar_synthesis.md", registered_and_reported="H35 to H40", readers=1,
             readers_had="every unit reader's outline, unit summary, arguments and changes; in the second version also the answers of the question round",
             sources=[syn], tokens=tokens.get(f"{ms}/lecture", "see the notebook"))
        if os.path.exists(os.path.join(HERE, res, "done.txt")):
            dst = os.path.join(DEST, ms, "results"); os.makedirs(dst, exist_ok=True)
            for f in RES_FILES:
                if os.path.exists(os.path.join(HERE, res, f)):
                    shutil.copyfile(os.path.join(HERE, res, f), os.path.join(dst, f))
            ck = os.path.join(HERE, res, "checks")
            for f in sorted(os.listdir(ck)) if os.path.isdir(ck) else []:
                if f.endswith(".py") and os.path.getsize(os.path.join(ck, f)) < 200_000:
                    os.makedirs(os.path.join(dst, "checks"), exist_ok=True); shutil.copyfile(os.path.join(ck, f), os.path.join(dst, "checks", f))
            prov(dst, manuscript=ms, stage="results", brief="config/scholar_results.md", registered_and_reported="H43", readers=1,
                 readers_had="the lecture account (second version), every unit's ledger, proofs, method and check programs, a digest made by script; no photographs",
                 sources=[res], tokens=tokens.get(f"{ms}/results", "see the notebook"))
    for ms, res2 in (("ms2930", f"{D}/L5/results/r2930b"),):                # a second table of results, made without the first
        if os.path.exists(os.path.join(HERE, res2, "done.txt")):
            dst = os.path.join(DEST, ms, "results_second"); os.makedirs(dst, exist_ok=True)
            for f in RES_FILES + ("resultscompare.json",):
                if os.path.exists(os.path.join(HERE, res2, f)):
                    shutil.copyfile(os.path.join(HERE, res2, f), os.path.join(dst, f))
            prov(dst, manuscript=ms, stage="results, a second reader", brief="config/scholar_results.md", registered_and_reported="H43b", readers=1,
                 readers_had="the same folder as the first results reader, built again by the same command, without the first one's output",
                 sources=[res2], tokens=tokens.get(f"{ms}/results_second", "see the notebook"))
    for ms, nx in (("ms2930", f"{D}/L6/next/r2930"), ("ms1927", f"{D}/L6/next/r1927")):     # the agenda turn: one reader an open matter
        idx = os.path.join(HERE, nx, "readers", "index.json")
        if not os.path.exists(idx):
            continue
        dst = os.path.join(DEST, ms, "next"); os.makedirs(dst, exist_ok=True); rows = ["# reader, kind of item, section and number in open_v3.md, units, pages"]
        for x in json.load(open(idx)):
            rd = os.path.join(HERE, nx, "readers", x["reader"]); d2 = os.path.join(dst, x["reader"]); os.makedirs(d2, exist_ok=True)
            for f in ("ITEM.md", "answer.md", "verdict.tsv", "changes.tsv", "done.txt"):
                if os.path.exists(os.path.join(rd, f)):
                    shutil.copyfile(os.path.join(rd, f), os.path.join(d2, f))
            ck = os.path.join(rd, "checks")
            for f in sorted(os.listdir(ck)) if os.path.isdir(ck) else []:
                if f.endswith((".py", ".txt")) and os.path.getsize(os.path.join(ck, f)) < 200_000:
                    os.makedirs(os.path.join(d2, "checks"), exist_ok=True); shutil.copyfile(os.path.join(ck, f), os.path.join(d2, "checks", f))
            rows.append(f"{x['reader']}\t{x['kind']}\t({x['section']}) {x['number']}\t{', '.join(x['units'])}\t{', '.join(map(str, x['pages']))}")
        open(os.path.join(dst, "index.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
        for f in ("nextscore.json", "results_amended.tsv"):
            if os.path.exists(os.path.join(HERE, nx, f)):
                shutil.copyfile(os.path.join(HERE, nx, f), os.path.join(dst, f))
        prov(dst, manuscript=ms, stage="next: one reader for each open matter of the table of results", brief="config/scholar_next.md", registered_and_reported="H45",
             readers=len(rows) - 1, readers_had="the item with the lines of the tables it cites, the ledger readers' folders of at most two units (pages, photographs, first reader, ledger, programs), the account, a checker",
             sources=[nx], tokens=tokens.get(f"{ms}/next", "see the notebook"))
    for ms, rf, name, entry, brief, *mod in (                                                     # the referees of the proofs of the agenda turn
            ("ms2930", f"{D}/L8/ref3", "referee_third_brief", "H49", "config/scholar_referee3.md (the plants of referee_second_brief); not adopted"),
            ("ms2930", f"{D}/L8/ref2s", "referee_second_brief_sonnet", "H49", "config/scholar_referee2.md (the plants of referee_second_brief)", SONNET),
            ("ms2930", f"{D}/L8/mendref", "mendref", "H50", "config/scholar_referee2.md, on the mended proofs of mend/"),
            ("ms2930", f"{D}/L8/mendref_s", "mendref_sonnet", "H54", "config/scholar_referee2.md, on the mended proofs of mend/", SONNET),
            ("ms1927", f"{D}/L8/mendref_1927", "mendref_sonnet", "H52", "config/scholar_referee2.md, on the mended proofs of mend/", SONNET),
            ("ms2930", f"{D}/L8/mendref2", "mendref_round2_sonnet", "H56", "config/scholar_referee2.md, on the proofs of mend_round2/", SONNET),
            ("ms1927", f"{D}/L8/mendref2_1927", "mendref_round2_sonnet", "H56", "config/scholar_referee2.md, on the proofs of mend_round2/", SONNET),
            ("ms1927", f"{D}/L8/mendref_1927_lab", "mendref_with_labels_sonnet", "H57", "config/scholar_referee2.md with config/scholar_referee_labels.md, on the mended proofs of mend/", SONNET),
            ("ms1927", f"{D}/L8/mendref_1927_c", "mendref_short_prompt_control_sonnet", "H58", "config/scholar_referee2.md, on the mended proofs of mend/; the prompt of H56 and H57 (15 minutes)", SONNET),
            ("ms2930", f"{D}/L6/referee/r2930", "referee", "H46", "config/scholar_referee.md (planted errors: config/scholar_flaw.md)"),
            ("ms1927", f"{D}/L6/referee/r1927", "referee", "H46", "config/scholar_referee.md"),
            ("ms2930", f"{D}/L7/ref2", "referee_second_brief", "H47", "config/scholar_referee2.md (planted errors: config/scholar_flaw_reason.md, and two of H46)"),
            ("ms2930", f"{D}/L7/ref1", "referee_first_brief_on_the_same_plants", "H47", "config/scholar_referee.md (the plants of referee_second_brief)"),
            ("ms1927", f"{D}/L7/ref2_1927", "referee_second_brief", "H48", "config/scholar_referee2.md")):
        idx = os.path.join(HERE, rf, "readers", "index.json")
        if not os.path.exists(idx):
            continue
        dst = os.path.join(DEST, ms, name); os.makedirs(dst, exist_ok=True)
        rows = ["# referee, the reader of next/ whose proof it read, that reader's verdict, the proof it was given (as handed in; with a planted error)"]
        for x in json.load(open(idx)):
            rd = os.path.join(HERE, rf, "readers", x["reader"]); d2 = os.path.join(dst, x["reader"]); os.makedirs(d2, exist_ok=True)
            for f in ("report.md", "referee.tsv", "steps.tsv", "done.txt"):
                if os.path.exists(os.path.join(rd, f)):
                    shutil.copyfile(os.path.join(rd, f), os.path.join(d2, f))
            ck = os.path.join(rd, "checks")
            for f in sorted(os.listdir(ck)) if os.path.isdir(ck) else []:
                if f.endswith((".py", ".txt")) and os.path.getsize(os.path.join(ck, f)) < 200_000:
                    os.makedirs(os.path.join(d2, "checks"), exist_ok=True); shutil.copyfile(os.path.join(ck, f), os.path.join(d2, "checks", f))
            if x["planted"]:                    # what was changed, and the proof the referee was given
                fw = x.get("flaw") or os.path.join(rf, "flaw", x["of"])
                for f in ("answer_flawed.md", "flaw.tsv"):
                    if os.path.exists(os.path.join(HERE, fw, f)):
                        shutil.copyfile(os.path.join(HERE, fw, f), os.path.join(d2, f))
            rows.append(f"{x['reader']}\t{x['of']}\t{x['verdict']}\t{'with a planted error' if x['planted'] else 'as handed in'}")
        open(os.path.join(dst, "index.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
        if os.path.exists(os.path.join(HERE, rf, "refscore.json")):
            shutil.copyfile(os.path.join(HERE, rf, "refscore.json"), os.path.join(dst, "refscore.json"))
        prov(dst, manuscript=ms, stage="referee: a second reader tries to break each proof of the agenda turn", brief=brief,
             registered_and_reported=entry, readers=len(rows) - 1,
             readers_had="the item, the pages with photographs, the first reader's answer, verdict and programs; not the other referees, not the record of a planted error",
             sources=[rf], model=mod[0] if mod else MODEL, tokens=tokens.get(f"{ms}/{name}", tokens.get(f"{ms}/referee_second_brief", "see the notebook")))
    for ms, md, name, entry, false in (                                                           # stage 10: the menders, and their control
            ("ms2930", f"{D}/L8/mend", "mend", "H50", None), ("ms1927", f"{D}/L8/mend_1927", "mend", "H52", None),
            ("ms2930", f"{D}/L8/mend2", "mend_round2", "H56", None), ("ms1927", f"{D}/L8/mend2_1927", "mend_round2", "H56", None),
            ("ms2930", f"{D}/L8/mend_false", "mend_false_mark", "H53", f"{D}/L8/falsemark")):
        idx = os.path.join(HERE, md, "readers", "index.json")
        if not os.path.exists(idx):
            continue
        dst = os.path.join(DEST, ms, name); os.makedirs(dst, exist_ok=True)
        rows = ["# mender, marked steps handed back, the proof it was given (as handed in; with a planted error), the step with the false mark (control)"]
        for x in json.load(open(idx)):
            rd = os.path.join(HERE, md, "readers", x["reader"]); d2 = os.path.join(dst, x["reader"]); os.makedirs(d2, exist_ok=True)
            for f, g in (("answer_v2.md", "answer_v2.md"), ("mend.tsv", "mend.tsv"), ("done.txt", "done.txt"), ("referee/steps.tsv", "referee_steps.tsv"), ("referee/report.md", "referee_report.md")):
                if os.path.exists(os.path.join(rd, f)):
                    shutil.copyfile(os.path.join(rd, f), os.path.join(d2, g))
            ck = os.path.join(rd, "checks")
            for f in sorted(os.listdir(ck)) if os.path.isdir(ck) else []:
                if f.endswith((".py", ".txt")) and os.path.getsize(os.path.join(ck, f)) < 200_000:
                    os.makedirs(os.path.join(d2, "checks"), exist_ok=True); shutil.copyfile(os.path.join(ck, f), os.path.join(d2, "checks", f))
            if false and os.path.exists(os.path.join(HERE, false, "false", x["reader"], "false.tsv")):   # which mark is the false one, and why it is wrong
                shutil.copyfile(os.path.join(HERE, false, "false", x["reader"], "false.tsv"), os.path.join(d2, "false.tsv"))
            rows.append(f"{x['reader']}\t{len(x.get('marks', []))}\t{'with a planted error' if x.get('planted') else 'as handed in'}\t{x.get('false_mark', '-')}")
        open(os.path.join(dst, "index.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
        for f in sorted(os.listdir(os.path.join(HERE, md))):
            if (f.startswith("mendscore") or f == "history.json") and f.endswith(".json"):        # history.json: every mark through the drafts (scholar_loop.py history)
                shutil.copyfile(os.path.join(HERE, md, f), os.path.join(dst, f))
        prov(dst, manuscript=ms, stage="mend: the writer of a proof answers the steps its referee marked" + ("; control: one mark in each table is false (false.tsv), written by a claude-sonnet-5-6 reader" if false else ""),
             brief="config/scholar_mend.md" + (" (the false marks: config/scholar_falsemark.md)" if false else ""), registered_and_reported=entry, readers=len(rows) - 1,
             readers_had="the item, the pages, the proof " + ("as mended once (mend/)" if name.endswith("round2") else "as handed in") + " with its programs, the referee's table of steps and report (here as referee_steps.tsv, referee_report.md); not the record of a planted error or of a false mark",
             sources=[md], tokens=tokens.get(f"{ms}/{name}" if not false else f"{ms}/false_mark_menders", "see the notebook"))
    doubts_tables(os.path.join(DEST, "ms2930"), env)
    open(os.path.join(DEST, "README.md"), "w", encoding="utf-8").write(README)
    n = sum(len(fs) for _, _, fs in os.walk(DEST)); size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(DEST) for f in fs)
    print(f"{DEST.replace(HERE + '/', '')}: {n} files, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
