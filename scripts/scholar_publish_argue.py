#!/usr/bin/env python3
"""Puts the answers to the hard matters (kind `argue`, H62) and their referees' reports into the repository.

    python scripts/scholar_publish_argue.py NEXT DEST --manuscript ms2930 --entry H62 --tokens TOKENS.json \
        [--referee NAME=FOLDER=MODEL ...]

NEXT is the folder `scholar_loop.py nextturn … --sections b` built; DEST is the stage folder under
annotations/scholar_loop/MANUSCRIPT (a folder that exists is refused).  Only what the readers wrote is copied: the
item, the answer, the table of steps, the verdict line, readings at stake, programs.  No photographs, no page
texts, no tools.  TOKENS.json: {"readers": {"g01": 123, …}, "NAME": {"g01": 123, …}} as the completion notices
count them.  Each folder gets a PROVENANCE.json.
"""
import argparse, json, os, shutil

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6"}


def copy_some(src, dst, names):
    os.makedirs(dst, exist_ok=True)
    for f in names:
        if os.path.exists(os.path.join(src, f)):
            shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
    ck = os.path.join(src, "checks")
    for f in sorted(os.listdir(ck)) if os.path.isdir(ck) else []:
        if f.endswith((".py", ".txt")) and os.path.getsize(os.path.join(ck, f)) < 200_000:
            os.makedirs(os.path.join(dst, "checks"), exist_ok=True); shutil.copyfile(os.path.join(ck, f), os.path.join(dst, "checks", f))


def prov(folder, **kw):
    kw = {**dict(pipeline="scholar loop (meaning and ink, with calculation)", harness="Claude Code sub-agents, one folder a reader, no network, at most two at a time",
                 notebook="notes/NOTEBOOK.md", report="reports/scholar_loop.md"), **kw}
    json.dump(kw, open(os.path.join(folder, "PROVENANCE.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("next"); ap.add_argument("dest"); ap.add_argument("--manuscript", required=True); ap.add_argument("--entry", required=True)
    ap.add_argument("--tokens", required=True); ap.add_argument("--referee", action="append", default=[], help="NAME=FOLDER=MODEL (opus or sonnet)")
    a = ap.parse_args()
    tok = json.load(open(a.tokens)); os.makedirs(a.dest, exist_ok=False)
    idx = json.load(open(os.path.join(a.next, "readers", "index.json"))); rows = ["# reader, kind of item, section and number in open_v3.md, units, pages"]
    for x in idx:
        copy_some(os.path.join(a.next, "readers", x["reader"]), os.path.join(a.dest, x["reader"]), ("ITEM.md", "answer.md", "steps.tsv", "verdict.tsv", "changes.tsv", "done.txt", "first.md", "search_log.tsv"))
        rows.append(f"{x['reader']}\t{x['kind']}\t({x['section']}) {x['number']}\t{', '.join(x['units'])}\t{', '.join(map(str, x['pages']))}")
    open(os.path.join(a.dest, "index.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    for f in ("nextscore.json", "results_amended.tsv"):
        if os.path.exists(os.path.join(a.next, f)):
            shutil.copyfile(os.path.join(a.next, f), os.path.join(a.dest, f))
    t = tok.get("readers", {})
    search = ", and a search over the rows of the whole lecture (config/scholar_search/; first.md is the view written before the first search, search_log.tsv every call)" \
        if idx and os.path.exists(os.path.join(a.next, "readers", idx[0]["reader"], "tools", "search.py")) else ""
    prov(a.dest, manuscript=a.manuscript, model=MODELS["opus"], stage="argue: one reader for each matter of the table of results that no program decides",
         brief="config/scholar_argue.md", registered_and_reported=a.entry, readers=len(idx),
         readers_had="the item with the lines of the tables it cites, the ledger readers' folders of up to four units (pages, photographs, first reader, ledger, programs), the account, the tables, a checker" + search,
         sources=[os.path.relpath(os.path.abspath(a.next), HERE)], tokens=dict(readers=len(t), tokens=sum(t.values()), each=t, model=MODELS["opus"]))
    for spec in a.referee:
        name, folder, model = spec.split("=")
        dst = os.path.join(os.path.dirname(os.path.abspath(a.dest)), os.path.basename(a.dest.rstrip("/")) + "_referee_" + name); os.makedirs(dst, exist_ok=False)
        ridx = json.load(open(os.path.join(folder, "readers", "index.json"))); rr = ["# referee folder, the answer it referees, the answer's verdict"]
        for x in ridx:
            copy_some(os.path.join(folder, "readers", x["reader"]), os.path.join(dst, x["reader"]), ("report.md", "referee.tsv", "steps.tsv", "done.txt"))
            rr.append(f"{x['reader']}\t{x['of']}\t{x['verdict']}")
        open(os.path.join(dst, "index.tsv"), "w", encoding="utf-8").write("\n".join(rr) + "\n")
        if os.path.exists(os.path.join(folder, "refscore.json")):
            shutil.copyfile(os.path.join(folder, "refscore.json"), os.path.join(dst, "refscore.json"))
        t = tok.get(name, {})
        prov(dst, manuscript=a.manuscript, model=MODELS[model], stage="referee of an argued matter: every step against what it cites and against the page",
             brief="config/scholar_referee_argue.md", registered_and_reported=a.entry, readers=len(ridx),
             readers_had="the item, the pages and photographs of its units, the account, the tables, and the first reader's answer, table of steps, verdict and programs" + (", the reader's first view and search log, and the same search" if search else ""),
             sources=[os.path.relpath(os.path.abspath(folder), HERE)], tokens=dict(readers=len(t), tokens=sum(t.values()), each=t, model=MODELS[model]))
    print("written:", a.dest, "and", len(a.referee), "referee folder(s)")


if __name__ == "__main__":
    main()
