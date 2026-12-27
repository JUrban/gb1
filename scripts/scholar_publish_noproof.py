#!/usr/bin/env python3
"""Puts the blind stage "laid down, or claimed?" (H73, H73b) into the repository.

    python scripts/scholar_publish_noproof.py FIRST SECOND DEST --manuscript ms2930 --tokens TOKENS.json

FIRST and SECOND are the folders of `scholar_loop.py noproof` for the first referee and for the second
(`--same`), scored with `noproofscore FIRST --second SECOND --amend`.  DEST is the stage folder under
annotations/scholar_loop/MANUSCRIPT.  Copied: the brief as given, for each folder the lines as the referees got
them and both referees' answers, the key (which lines were asked and which were hidden controls, with the status
the table had), the counts, and the table with the new status.  No page texts.  TOKENS.json:
{"first": {"n01": 123, …}, "second": {"n01": 123, …}} as the completion notices count them.
"""
import argparse, json, os, shutil

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    p = argparse.ArgumentParser(); p.add_argument("first"); p.add_argument("second"); p.add_argument("dest"); p.add_argument("--manuscript", required=True)
    p.add_argument("--tokens", required=True); p.add_argument("--first-model", default="claude-opus-5-6"); p.add_argument("--second-model", default="claude-sonnet-5-6")
    a = p.parse_args(); tok = json.load(open(a.tokens)); os.makedirs(a.dest, exist_ok=True)
    idx = json.load(open(f"{a.first}/readers/index.json")); key = json.load(open(f"{a.first}/key.json"))
    shutil.copyfile(f"{a.first}/readers/{idx[0]['reader']}/TASK.md", f"{a.dest}/TASK_as_given.md")
    for x in idx:
        d = f"{a.dest}/{x['reader']}"; os.makedirs(d, exist_ok=True)
        shutil.copyfile(f"{a.first}/readers/{x['reader']}/LINES.tsv", f"{d}/LINES.tsv")
        for src, name in ((a.first, "answers_first.tsv"), (a.second, "answers_second.tsv")):
            f = f"{src}/readers/{x['reader']}/noproof.tsv"
            if os.path.exists(f):
                shutil.copyfile(f, f"{d}/{name}")
    with open(f"{a.dest}/key.tsv", "w", encoding="utf-8") as f:
        f.write("# folder, line, asked or hidden control, the status the table had (never shown to a referee)\n")
        for e in key["key"]:
            f.write(f"{e['reader']}\t{e['line']}\t{e['kind']}\t{e['status']}\n")
    for src, name in ((f"{a.first}/noproofscore.json", "score_first_referee.json"), (f"{a.first}/noproofscore2.json", "score_two_referees.json"), (f"{a.first}/results_amended.tsv", "results_amended.tsv")):
        if os.path.exists(src):
            shutil.copyfile(src, f"{a.dest}/{name}")
    json.dump(dict(pipeline="scholar loop, stage 8f: a blind look at what the page does with a line (laid down, or claimed)", entry="H73, H73b", manuscript=a.manuscript,
                   brief="config/scholar_noproof.md", commands=["scholar_loop.py noproof SWEEP FIRST --seed N", "scholar_loop.py noproof SWEEP SECOND --same FIRST", "scholar_loop.py noproofscore FIRST --second SECOND --amend"],
                   first_referee=dict(model=a.first_model, tokens=tok.get("first", {}), total=sum(tok.get("first", {}).values())),
                   second_referee=dict(model=a.second_model, tokens=tok.get("second", {}), total=sum(tok.get("second", {}).values())),
                   harness="Claude Code sub-agents, one folder a referee, no network, no programs, at most two at a time", seed=key.get("seed"),
                   what_a_referee_saw="TASK.md, LINES.tsv (number, pages, title, statement, statement for the checker), the text of the pages the lines cite; no status, no note, no table, no ledger, no photographs, no answer of anyone",
                   notebook="notes/NOTEBOOK.md", report="reports/scholar_loop.md"), open(f"{a.dest}/PROVENANCE.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(idx)} folders -> {a.dest}")


if __name__ == "__main__":
    main()
