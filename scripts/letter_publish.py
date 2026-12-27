#!/usr/bin/env python3
"""Copies of a locator run and of a letter check for the repository: text only, no picture.

    python scripts/letter_publish.py locate DEST OUT --entry H76 --tokens '{"opus": 1, "sonnet": 2}' [--truth TRUTH.json]
    python scripts/letter_publish.py check DEST OUT --entry H77 --tokens '{"opus": 1, "sonnet": 2}' --spec SPEC.json [--uses USES.tsv] --placed "…"

locate: rows.md (the skeletons as the locators got them), places_NAME.tsv, marks.json (the boxes of the marks and the
typed letters of the blanks, which no locator saw), score.json, TASK_as_given.md, PROVENANCE.json.
check: spec.json, uses.tsv, answers_NAME.tsv, key.json (which item is which place, which no judge saw), score.json,
TASK_as_given.md, PROVENANCE.json.
"""
import argparse, json, os, shutil

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("kind", choices=("locate", "check")); ap.add_argument("dest"); ap.add_argument("out"); ap.add_argument("--entry", required=True)
    ap.add_argument("--tokens", required=True); ap.add_argument("--truth"); ap.add_argument("--spec"); ap.add_argument("--uses"); ap.add_argument("--placed", default="")
    ap.add_argument("--seed", default="N"); ap.add_argument("--note", help="a caution or a verdict to go into PROVENANCE.json")
    a = ap.parse_args(); tok = json.loads(a.tokens); os.makedirs(a.out, exist_ok=True)
    names = sorted(n for n in os.listdir(a.dest) if os.path.isdir(os.path.join(a.dest, n)))
    hand = "places.tsv" if a.kind == "locate" else "answers.tsv"
    for n in names:
        shutil.copyfile(os.path.join(a.dest, n, hand), os.path.join(a.out, hand.replace(".", f"_{n}.")))
    shutil.copyfile(os.path.join(a.dest, names[0], "TASK.md"), os.path.join(a.out, "TASK_as_given.md"))
    shutil.copyfile(os.path.join(a.dest, "score.json"), os.path.join(a.out, "score.json"))
    shutil.copyfile(os.path.join(a.dest, "host-only.json"), os.path.join(a.out, "marks.json" if a.kind == "locate" else "key.json"))
    prov = dict(registered_and_reported=a.entry, notebook="notes/NOTEBOOK.md", harness="Claude Code sub-agents, one folder each, no network",
                **{("locators" if a.kind == "locate" else "judges"): {n: dict(model=MODELS[n], tokens=tok[n]) for n in names}})
    if a.kind == "locate":
        shutil.copyfile(os.path.join(a.dest, names[0], "rows.md"), os.path.join(a.out, "rows.md"))
        prov.update(pipeline="placing the letters of a typed formula on the page (scripts/letter_locate.py)", brief="config/letter_locate.md",
                    locators_had="the brief, the skeleton of each row (the typed row with every variable letter replaced by a numbered blank), tiles of the page strip with numbered marks and rulers; no letter of a blank",
                    pictures="not in Git; rebuilt by scripts/letter_locate.py build from the page image, the stored row boxes and the typed rows")
        if a.truth:
            prov["centres_placed_by_hand"] = "advice/adviser/81-cuts/positions81.py, by scripts/letter_locate_truth.py"
    else:
        shutil.copyfile(a.spec, os.path.join(a.out, "spec.json"))
        if a.uses:
            shutil.copyfile(a.uses, os.path.join(a.out, "uses.tsv"))
        sp = json.load(open(a.spec)); use = lambda u: sum(p["use"] == u for p in sp["places"])
        pages = lambda u: sorted({os.path.basename(p.get("image", sp.get("image", "")))[:-4] for p in sp["places"] if p["use"] == u})
        general = sp.get("brief") or sp["classes"] != ["x", "y"]
        prov.update(pipeline="blind letter check (scripts/letter_check.py)", brief="config/letter_judge_any.md" if general else "config/letter_judge.md", positions=a.placed,
                    judges_had=f"the brief, {use('shown')} labelled letters, {use('hidden') + use('asked')} unlabelled ones ({use('hidden')} hidden controls, {use('asked')} asked) each also enlarged; no formula, no page, no row",
                    pages=dict(asked=pages("asked"), hidden=pages("hidden"), shown=pages("shown")),
                    cuts="grey, paper and darkest ink at fixed levels" if sp.get("normalise") else "as photographed, in colour",
                    pictures=f"not in Git; rebuilt by: python scripts/letter_check.py build spec.json DEST --judges opus,sonnet --seed {a.seed}")
    if a.note:
        prov["note"] = a.note
    json.dump(prov, open(os.path.join(a.out, "PROVENANCE.json"), "w"), indent=1)
    print(f"{a.kind}: {len(os.listdir(a.out))} files -> {a.out}")


if __name__ == "__main__":
    main()
