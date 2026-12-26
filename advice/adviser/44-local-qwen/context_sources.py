"""Audit contextual source links after the full notebook gate. Never emit manuscript text."""
from argparse import ArgumentParser
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import context_record as cr
import notebook_gate as gate
import notebook_receipts as nr
from reader_ledger import checked
from transfer import order, decode, require, sha


STOP = "2026-12-26T06:15:00+00:00"
TEAMS = ("r1", "r2", "r3", "r4")
MAPS = {"r2": {"B062", "B021", "B038"}, "r3": {"A052", "A036", "A005"}}
ADDENDUM = "additional context reported by original reviewer from memory within the same assignment"


EARLY_NOTES = {
    "0b958d77739c1b2370d0aab1d70bad4969e10e857b6ebf968eb8ec56d53f41c0",
    "ba07a63e9a816e233f59e92f81ec2a823c7225df9377e898017abab34b9d572d",
}


def groups():
    result = {}
    for letter, cuts in (("A", [11,22,33,47,60,71,82,92,102,117]), ("B", [10,20,30,41,52,63])):
        keys = sorted(k for k in order() if k.startswith(letter))
        start = 0
        for high in cuts:
            end = keys.index(f"{letter}{high:03d}")+1
            result[f"c{len(result)+1:02d}"] = keys[start:end], keys[max(0,start-2):end+2]
            start = end
    return result


def utc(t):
    dt = datetime.fromisoformat(t)
    require(dt.tzinfo == timezone.utc, "UTC required")
    return dt


def check_plan(group, plan, first, ledger_hash, tool_hash, instruction_hash):
    pages, visible = groups()[group]
    team = plan["reader_team"]
    require(team in TEAMS and plan["group"] == group and plan["pages"] == pages and
            plan["model"] == cr.MODEL and plan["end_utc"] == STOP and
            utc(plan["issued_utc"]) < utc(STOP), "Different assignment")
    require(not MAPS.get(team, set()).intersection(visible), "Audit page visible to same reviewer")
    expected = {p:first[p] for p in visible}
    require(plan["first"] == expected and plan["ledger"] == ledger_hash and
            plan["tool"] == tool_hash and plan["instruction"] == instruction_hash, "Changed sources")


def source_links(plan, page, stamp, rev_hash, receipt_hash, assignment_hash, direct, notes):
    require(page in plan["pages"] and utc(plan["issued_utc"]) <= utc(stamp) < utc(plan["end_utc"]),
            "Wrong assignment time")
    links = {}
    def add(other, h, kind):
        require(other != page and other not in links and other in plan["first"] and
                plan["first"][other] == h, "Unbound or duplicate contextual source")
        links[other] = {"first":h, "via":kind}
    for k, h in direct.items():
        add(k, h, "record")
    for filename, file_hash, note in notes:
        require(note["model"] == cr.MODEL and note["stage"] == "contextual" and
                note["reader_team"] == plan["reader_team"] and note["review_group"] == plan["group"] and
                note["page"] == page and note["kind"] == ADDENDUM and
                note["revision_sha256"] == rev_hash and note["ledger_receipt"] == receipt_hash and
                note["assignment"] == assignment_hash and utc(note["recorded_utc"]) >= utc(stamp),
                "Unbound amendment")
        (k,h), = note["added_context"].items()
        require(filename == f'{plan["group"]}-{page}-{k}.json', "Incorrect filename")
        add(k, h, "addendum")
        links[k]["note_sha256"] = file_hash
    return links


def names(page):
    return nr.stages(1927 if page[0] == "A" else 1934)


def read(path):
    raw = path.read_bytes()
    return decode(raw), sha(raw)


def scan(root, base, ledger):
    pages = order()
    hashes, _ = gate.prepare(root, base, ledger, pages)
    require(len(hashes) == 1041, "Missing receipts")
    private = checked(root, base/"astra-private")
    reader = checked(root, base/"astra-reader")
    original, initial_hash = read(private/"all-first.json")
    sealed, seal = read(private/"all-context.json")
    require(original["receipts"] == {p:hashes[names(p)["first"]+"/"+p] for p in pages},
            "Different first pass")
    require(set(sealed["versions"]) == set(groups()) and set(sealed["files"]) == set(pages),
            "Wrong final inventory")
    tool = cr.digest(Path(cr.__file__))
    instructions = cr.digest(private/"context-v1/REVIEW.md")
    first = {p:cr.digest(reader/"readings"/(p+".json")) for p in pages}
    supplements = {p:[] for p in pages}
    for f in sorted((private/"context-amendments").iterdir()):
        require(f.suffix == ".json" and not f.is_symlink(), "Unexpected addendum file")
        note, key = read(f)
        supplements[note["page"]].append((f.name, key, note))
    require(EARLY_NOTES <= {key for notes in supplements.values() for _,key,_ in notes},
            "Missing early addendum")
    results = {}
    for g, (assigned, _) in groups().items():
        folder = reader/"review"/g
        plan, assignment = read(private/f"issued-{g}.json")
        check_plan(g, plan, first, initial_hash, tool, instructions)
        require(assignment == sealed["versions"][g] == cr.digest(folder/"assignment.json") and
                cr.digest(folder/"tools/context_record.py") == tool and
                cr.digest(folder/"REVIEW.md") == instructions, "Changed assignment")
        for p in assigned:
            rec = hashes[names(p)["context"]+"/"+p]
            obj, rev = read(reader/"revisions"/(p+".json"))
            require(rev == sealed["files"][p] == cr.digest(folder/"revisions"/(p+".json")),
                    "Changed revision")
            cr.audit(folder,p)
            links = source_links(plan,p,obj["created_utc"],rev,rec,assignment,obj["context_sha256"],supplements[p])
            results[p] = dict(reader_team=plan["reader_team"], group=g, assignment=assignment,
                              first=first[p], revision=rev, receipt=rec, context=links)
    require(set(results) == set(pages) and gate.complete(ledger,pages)[0] == hashes, "Different final roster")
    return dict(model=cr.MODEL, pipeline=cr.PIPELINE, all_first=initial_hash, all_context=seal,
                tool=tool, instructions=instructions, pages=results)


def summary(report):
    results = report["pages"]
    return dict(pages=len(results), readers=dict(Counter(r["reader_team"] for r in results.values())),
                coverage=dict(Counter(k[0] for k in results)),
                sources=dict(Counter(v["via"] for r in results.values() for v in r["context"].values())))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for k in ("root", "base", "ledger"):
        cli.add_argument("--"+k, type=Path, required=True)
    cli.add_argument("--private", action="store_true", help="emit full private metadata for the receipt")
    a = cli.parse_args()
    try:
        report = scan(a.root, a.base, a.ledger)
    except Exception as exc:
        sys.exit("Context audit withheld. Check seals, assignments and addenda. "+type(exc).__name__)
    print(json.dumps(report if a.private else summary(report), indent=2, sort_keys=True))
