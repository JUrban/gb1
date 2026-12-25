"""1934: the two positions taken out of the run after layout (24: a second photograph; 42: a blank back) get what the
chain has for them, the first reading and the layout answer, in EDITION/layout_only/, and an entry in pages.json.
usage: stopped.py EDITION_DIR"""
import json, os, shutil, sys
E = sys.argv[1]; R = "/project/data/ms1934/R1"; M = "/tmp/claude-1001/s/330651796628/scratchpad/m34"
man = json.load(open(R + "/pages.json")); num = json.load(open(M + "/numbers.json"))["pages"]
WHY = {24: "second photograph of the sheet at position 22 (its right edge cut off)", 42: "blank back of a sheet (show-through only)"}
P = [e for e in json.load(open(E + "/pages.json")) if e.get("page") not in WHY]; os.makedirs(E + "/layout_only", exist_ok=True)
for k, why in WHY.items():
    m = man[k - 1]; name = m["name"]
    head = (f"# 1934 manuscript (Logikkalkül), page {k} of the photographs ({m['photo']}): {why}\n\n"
            "> **Not carried through the chain.** This position was read by the recogniser and by the layout reader only; "
            "what follows is the recogniser's first reading as it stands, uncorrected. The layout reader's answer is in "
            f"`p{k:03d}_layout.json`.\n\n")
    lines = json.load(open(f"{R}/readings/{name}.json", encoding="utf-8"))["lines"]
    body = "| row | first reading |\n|---|---|\n" + "".join(f"| {l['line']} | {(l.get('lm_text') or '').replace('|', '/') or '(nothing read)'} |\n" for l in lines)
    open(f"{E}/layout_only/p{k:03d}.md", "w", encoding="utf-8").write(head + body)
    shutil.copyfile(f"{R}/passes/layout/answers/p{k:03d}.json", f"{E}/layout_only/p{k:03d}_layout.json")
    shutil.copyfile(f"{R}/readings/{name}.json", f"{E}/layout_only/p{k:03d}_first_reading.json")
    P.append(dict(page=k, name=name, photo=m["photo"], side=m["side"], file=f"layout_only/p{k:03d}.md", number=num.get(name), run="R1", stopped_after_layout=why))
P.sort(key=lambda e: e["page"]); json.dump(P, open(E + "/pages.json", "w"), indent=1)
print(len(P), "entries in pages.json;", sorted(os.listdir(E + "/layout_only")))
