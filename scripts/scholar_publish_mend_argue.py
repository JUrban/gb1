#!/usr/bin/env python3
"""Puts a mending round of argued answers (stage 10d, H65) and its referees' reports into the repository.

    python scripts/scholar_publish_mend_argue.py MEND DEST --manuscript ms1927 --entry H65 --tokens TOKENS.json \
        [--score mendscore_h65.json] [--referee NAME=FOLDER=MODEL=WHAT ...]

MEND is the folder `scholar_loop.py mend REF MEND --brief scholar_mend_argue.md --search ROWS` built; DEST is the
stage folder under annotations/scholar_loop/MANUSCRIPT (a folder that exists is refused).  Only what the menders
and the referees wrote is copied: the first view, the mended answer with its table, the answers to the marks, the
verdict line, readings, programs, the log of searches.  No photographs, no page texts, no tools.  A referee folder
goes to DEST_referee_NAME; WHAT is `mended` (the referees of the mended answers) or `unmended` (the control: a
second draw on the answers as they were).  TOKENS.json: {"menders": {"g01": 123, …}, "NAME": {"g01": 123, …}}.
"""
import argparse, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scholar_publish_argue import HERE, MODELS, copy_some, prov


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mend"); ap.add_argument("dest"); ap.add_argument("--manuscript", required=True); ap.add_argument("--entry", required=True)
    ap.add_argument("--tokens", required=True); ap.add_argument("--score", action="append", default=[], help="a file of counts in MEND to copy")
    ap.add_argument("--referee", action="append", default=[], help="NAME=FOLDER=MODEL=WHAT (model opus or sonnet; what: mended or unmended)")
    a = ap.parse_args()
    tok = json.load(open(a.tokens)); os.makedirs(a.dest, exist_ok=False)
    idx = json.load(open(os.path.join(a.mend, "readers", "index.json"))); rows = ["# mender, the answer it mends, the steps the first referee marked"]
    for x in idx:
        copy_some(os.path.join(a.mend, "readers", x["reader"]), os.path.join(a.dest, x["reader"]),
                  ("first.md", "answer_v2.md", "steps_v2.tsv", "mend.tsv", "verdict_v2.tsv", "changes_v2.tsv", "done.txt", "search_log.tsv"))
        rows.append(f"{x['reader']}\t{x['of']}\t{', '.join(x['marks'])}")
    open(os.path.join(a.dest, "index.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    for f in a.score:
        shutil.copyfile(os.path.join(a.mend, f), os.path.join(a.dest, f))
    t = tok.get("menders", {})
    prov(a.dest, manuscript=a.manuscript, model=MODELS["opus"], stage="mender of an argued matter: the writer answers every step the referee marked, and says of each what the ink shows and where the missing condition was found",
         brief="config/scholar_mend_argue.md", registered_and_reported=a.entry, readers=len(idx),
         readers_had="the first reader's folder and hand-in, the first referee's report and table of steps, and a search over the rows of the whole notebook (config/scholar_search/; first.md is written before the first search, search_log.tsv is every call)",
         sources=[os.path.relpath(os.path.abspath(a.mend), HERE)], tokens=dict(readers=len(t), tokens=sum(t.values()), each=t, model=MODELS["opus"]))
    for spec in a.referee:
        name, folder, model, what = spec.split("=")
        assert what in ("mended", "unmended"), what
        dst = os.path.join(os.path.dirname(os.path.abspath(a.dest)), os.path.basename(a.dest.rstrip("/")) + "_referee_" + name); os.makedirs(dst, exist_ok=False)
        ridx = json.load(open(os.path.join(folder, "readers", "index.json"))); rr = ["# referee folder, the answer it referees, the steps the first referee had marked"]
        for x in ridx:
            copy_some(os.path.join(folder, "readers", x["reader"]), os.path.join(dst, x["reader"]), ("report.md", "referee.tsv", "steps.tsv", "done.txt", "search_log.tsv"))
            rr.append(f"{x['reader']}\t{x['of']}\t{', '.join(x['marks_before'])}")
        open(os.path.join(dst, "index.tsv"), "w", encoding="utf-8").write("\n".join(rr) + "\n")
        for f in ("refsplit.json",):
            if os.path.exists(os.path.join(folder, f)):
                shutil.copyfile(os.path.join(folder, f), os.path.join(dst, f))
        t = tok.get(name, {})
        had = ("the item, the pages and photographs of its units, the account, the tables, the same search, and the mended answer with its table of steps, verdict and programs; nothing of the first referee and not the mender's answers to the marks"
               if what == "mended" else
               "the item, the pages and photographs of its units, the account, the tables, the same search, and the first reader's answer as the first referee had it (control: a second draw without mending)")
        prov(dst, manuscript=a.manuscript, model=MODELS[model],
             stage="referee of a mended argued matter" if what == "mended" else "control: a second referee of the unmended argued matter",
             brief="config/scholar_referee_argue.md", registered_and_reported=a.entry, readers=len(ridx), readers_had=had,
             sources=[os.path.relpath(os.path.abspath(folder), HERE)], tokens=dict(readers=len(t), tokens=sum(t.values()), each=t, model=MODELS[model]))
    print("written:", a.dest, "and", len(a.referee), "referee folder(s)")


if __name__ == "__main__":
    main()
