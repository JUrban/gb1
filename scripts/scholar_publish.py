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
DEST = os.path.join(HERE, "annotations", "scholar_loop")
MODEL = "claude-opus-5-6"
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


def prov(folder, **kw):
    kw = dict(pipeline="scholar loop (meaning and ink, with calculation)", model=MODEL, harness="Claude Code sub-agents, one folder a reader, no network",
              notebook="notes/NOTEBOOK.md", report="reports/scholar_loop.md", **kw)
    json.dump(kw, open(os.path.join(folder, "PROVENANCE.json"), "w"), indent=1, ensure_ascii=False)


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
    n = sum(len(fs) for _, _, fs in os.walk(DEST)); size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(DEST) for f in fs)
    print(f"{DEST.replace(HERE + '/', '')}: {n} files, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
