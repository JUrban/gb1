"""1934: the freeze record.  Checksums of every file of the local reading and counts, nothing of the text.
usage: freeze.py EDITION_DIR OUT.md [EXTRA.md]   (EXTRA.md: sections written by hand, put before the checksums; writes OUT.md and EDITION_DIR/../FREEZE.sha256; prints the counts)"""
import glob, hashlib, json, os, subprocess, sys
sys.path[:0] = ["/project/scripts/ms1927", "/project/scripts", "/project/src"]
from formulas import fnorm
E, out = sys.argv[1].rstrip("/"), sys.argv[2]
files = sorted(f for f in glob.glob(E + "/**", recursive=True) if os.path.isfile(f))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
sums = [(sha(f), os.path.relpath(f, E)) for f in files]
open(os.path.dirname(E) + "/FREEZE.sha256", "w").write("".join(f"{h}  {r}\n" for h, r in sums))
whole = hashlib.sha256("".join(f"{h}  {r}\n" for h, r in sums).encode()).hexdigest()
P = json.load(open(E + "/pages.json")); prov = json.load(open(E + "/PROVENANCE.json"))
c = dict(pages=len(P), words=0, formulas=0, formulas4=0, formulas11=0, struck=0, doubtful_words=0, formula_marks_left=0, compared=0, same=0, doubtful=0, only_second=0, edits=0)
c["page_images_with_first_reading_and_layout_only"] = sum(1 for e in P if e.get("stopped_after_layout")); c["pages"] -= c["page_images_with_first_reading_and_layout_only"]
for e in P:
    if e.get("stopped_after_layout"): continue
    j = json.load(open(f"{E}/lists/{e['name']}.json", encoding="utf-8"))
    c["edits"] += len(j.get("edits", [])); c["only_second"] += len((j.get("second_formula_reading") or {}).get("formulas_only_the_second_reader_has", []))
    for t in j["tokens"]:
        if t["struck"]: c["struck"] += 1; continue
        x = t["text"]
        if x.startswith("$"):
            n = len(fnorm(x) or ()); c["formulas"] += 1; c["formulas4"] += n >= 4; c["formulas11"] += n >= 11
        elif "¤" in x: c["formula_marks_left"] += 1
        else:
            c["words"] += 1; c["doubtful_words"] += (t.get("cert") is not None and t["cert"] < 60) or x.startswith("[")
    fs = e.get("formulas_second") or {}
    for k in ("compared", "same", "doubtful"): c[k] += fs.get(k, 0)
stages = prov.get("runs", {}).get("R1", {}).get("stages", {})
chain = prov["chain"] if isinstance(prov.get("chain"), str) else prov.get("chain", {}).get("name", "?")
extra = open(sys.argv[3], encoding="utf-8").read().rstrip("\n").split("\n") if len(sys.argv) > 3 else []
head = subprocess.run(["git", "-C", "/project", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
L = ["# 1934 manuscript: the reading is frozen (counts and checksums only)", "",
     f"Frozen on {prov.get('date', '?')} at code commit `{head}`, chain **{chain}** (`config/chain.json`; every stage, model and page in the local `PROVENANCE.json`, itself in the list below).",
     "The text itself is not in the repository until the comparison with the other worker's independent reading is made;",
     "the checksums below fix it.", "", "## Counts", "", "| | |", "|---|---:|"]
names = dict(pages="pages read through every stage", page_images_with_first_reading_and_layout_only="page images with first reading and layout only (positions 24, 42)", words="words in the running text (not struck)", doubtful_words="of them marked doubtful",
             formulas="formulas typed", formulas4="... with 4 or more symbols", formulas11="... with 11 or more symbols", formula_marks_left="formula marks left unread",
             struck="struck words and formulas", edits="lines written by the collators", compared="formulas of 4+ compared with the second reading", same="... the same symbol for symbol",
             doubtful="... printed as doubtful", only_second="formulas only the second reader has")
c.pop("doubtful_words")                                  # the lists carry no word marks: those are in the page files
order = ["pages", "page_images_with_first_reading_and_layout_only", "words", "struck", "formulas", "formulas4", "formulas11", "formula_marks_left", "compared", "same", "doubtful", "only_second", "edits"]
L += [f"| {names[k]} | {c[k]:,} |" for k in order]
L += ["", "## Readers and tokens by stage", "", "| stage | readers | tokens |", "|---|---:|---:|"]
L += [f"| {s} | {v.get('readers', '')} | {v.get('tokens', 0):,} |" for s, v in stages.items() if isinstance(v, dict) and "tokens" in v]
L += [""] + extra
L += ["", f"## Checksums (sha256; {len(sums)} files; the list as a whole: `{whole}`)", "", "```"] + [f"{h}  {r}" for h, r in sums] + ["```", ""]
open(out, "w").write("\n".join(L)); print(c); print(len(sums), "files;", whole[:16])
