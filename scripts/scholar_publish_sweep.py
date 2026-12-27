#!/usr/bin/env python3
"""Puts the answers of the proof sweep (H70 and its later slices) and their referees' reports into the repository.

    python scripts/scholar_publish_sweep.py NEXT DEST --manuscript ms2930 --entry H70 --model sonnet \
        --tokens TOKENS.json [--list LIST] [--referee NAME=FOLDER=MODEL ...]

NEXT is the folder `scholar_loop.py nextturn LIST … --sections c` built from the list of `sweeplist`; DEST is the
stage folder under annotations/scholar_loop/MANUSCRIPT.  The sweep runs in slices, so DEST may exist: files are
copied over, nothing is removed, and only readers that have handed in (done.txt) are copied.  Only what the readers
wrote goes in: the item, the answer, the outcome lines, the verdict line, readings at stake, programs.  No
photographs, no page texts, no tools.  TOKENS.json: {"readers": {"u01": 123, …}, "NAME": {"u01": 123, …}} as the
completion notices count them.  Each folder gets a PROVENANCE.json.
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


def handed_in(folder, idx):
    return [x for x in idx if os.path.exists(os.path.join(folder, "readers", x["reader"], "done.txt"))]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("next"); ap.add_argument("dest"); ap.add_argument("--manuscript", required=True); ap.add_argument("--entry", required=True)
    ap.add_argument("--model", required=True, choices=sorted(MODELS)); ap.add_argument("--tokens", required=True); ap.add_argument("--list", help="the folder of `sweeplist`: its open_v3.md is copied as items.md")
    ap.add_argument("--referee", action="append", default=[], help="NAME=FOLDER=MODEL (opus or sonnet)")
    ap.add_argument("--note", help="a sentence for PROVENANCE.json where the run differs from the plain sweep (a decider between two answers)")
    a = ap.parse_args()
    tok = json.load(open(a.tokens)); os.makedirs(a.dest, exist_ok=True)
    idx = json.load(open(os.path.join(a.next, "readers", "index.json"))); done = handed_in(a.next, idx)
    rows = ["# reader, kind of item, section and number in the list of items, units, pages"]
    for x in done:
        copy_some(os.path.join(a.next, "readers", x["reader"]), os.path.join(a.dest, x["reader"]), ("ITEM.md", "answer.md", "lines.tsv", "verdict.tsv", "changes.tsv", "done.txt", "decide.tsv", "first.md"))
        rows.append(f"{x['reader']}\t{x['kind']}\t({x['section']}) {x['number']}\t{', '.join(x['units'])}\t{', '.join(map(str, x['pages']))}")
    open(os.path.join(a.dest, "index.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    for f in ("nextscore.json", "sweepscore.json", "results_amended.tsv"):
        if os.path.exists(os.path.join(a.next, f)):
            shutil.copyfile(os.path.join(a.next, f), os.path.join(a.dest, f))
    if a.list and os.path.exists(os.path.join(a.list, "open_v3.md")):
        shutil.copyfile(os.path.join(a.list, "open_v3.md"), os.path.join(a.dest, "items.md"))
    t = {k: v for k, v in tok.get("readers", {}).items() if k in {x["reader"] for x in done}}
    prov(a.dest, manuscript=a.manuscript, model=MODELS[a.model], stage="sweep: one reader for the results of each unit that the table still has as stated and only tested or not checked",
         brief="config/scholar_next.md (the item asks for one more file, lines.tsv)", registered_and_reported=a.entry, items=len(idx), readers=len(done),
         readers_had="the item with the lines of the tables it cites (statuses as amended by the earlier rounds), the ledger readers' folders of at most two units (pages, photographs, first reader, ledger, programs), the account, a checker",
         sources=[os.path.relpath(os.path.abspath(a.next), HERE)], tokens=dict(readers=len(t), tokens=sum(t.values()), each=t, model=MODELS[a.model]), **({"note": a.note} if a.note else {}))
    for spec in a.referee:
        name, folder, model = spec.split("=")
        dst = os.path.join(os.path.dirname(os.path.abspath(a.dest)), os.path.basename(a.dest.rstrip("/")) + "_referee_" + name); os.makedirs(dst, exist_ok=True)
        ridx = handed_in(folder, json.load(open(os.path.join(folder, "readers", "index.json")))); rr = ["# referee folder, the answer it referees, the answer's verdict"]
        for x in ridx:
            copy_some(os.path.join(folder, "readers", x["reader"]), os.path.join(dst, x["reader"]), ("report.md", "referee.tsv", "steps.tsv", "done.txt"))
            rr.append(f"{x['reader']}\t{x['of']}\t{x['verdict']}")
        open(os.path.join(dst, "index.tsv"), "w", encoding="utf-8").write("\n".join(rr) + "\n")
        if os.path.exists(os.path.join(folder, "refscore.json")):
            shutil.copyfile(os.path.join(folder, "refscore.json"), os.path.join(dst, "refscore.json"))
        rt = {k: v for k, v in tok.get(name, {}).items() if k in {x["reader"] for x in ridx}}
        with_lines = sum(os.path.exists(os.path.join(folder, "readers", x["reader"], "proof", "lines.tsv")) for x in ridx)
        prov(dst, manuscript=a.manuscript, model=MODELS[model], stage="referee: a second reader, of another model than the first, tries to break each answer of the sweep",
             brief="config/scholar_referee2.md", registered_and_reported=a.entry, readers=len(ridx),
             readers_had="the item, the pages with photographs, the first reader's answer, verdict and programs; its lines.tsv in " + str(with_lines) + " of " + str(len(ridx)) + " folders (the builder copies it from the second slice on); not the other referees",
             sources=[os.path.relpath(os.path.abspath(folder), HERE)], tokens=dict(readers=len(rt), tokens=sum(rt.values()), each=rt, model=MODELS[model]))
    print(f"readers published: {len(done)} of {len(idx)} items; referee folders: {len(a.referee)}")


if __name__ == "__main__":
    main()
