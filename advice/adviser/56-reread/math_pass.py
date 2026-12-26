"""Early access to copied mathematical notation in the H27 forecast."""
from pathlib import Path
from types import SimpleNamespace
import re
import shutil

from compare import split_fold, two_pass
from word_pass import sw, prompt, optical_only, pin_files, spots
from roster import check, digest, decode, put, save_new, roster, FIRST, projection, ROOT, LOOK
from material import tree

COPY = {"r1":[16,17],"r3":[81,83]}
WITH = {"r1":81,"r2":83,"r3":16,"r4":17}
PAGES = sorted(WITH.values())

BRIEF = """Copy the ordinary mathematical notation from the original Bernays pages.
Inspect the whole page and every native strip, including the surrounding layout.
For each pNNN save answers/pNNN.json with keys page (integer) and rows (object).
Cover every supplied two-digit row ID exactly once. Each value is one string.
Use compact LaTeX or Unicode for visible symbols. Separate successive formulas
on a row with spaces. Use ? for an uncertain symbol or unreadable formula.
Use the empty string for a row without mathematical notation. Preserve overbars,
indices, inference strokes, negation, grouping and potential author mistakes.
No German text or explanatory prose, interpretations or word suggestions.
Do not infer missing parts from an expected theorem. Use only these photographs
and strips. Do not look at any manuscript transcriptions or reference answers."""


def select(data):
    groups = split_fold()
    selected = []
    for team in ("r1","r3"):
        ranks = []
        for p in groups[team]+groups[LOOK[team]]:
            lines = (ROOT/f"annotations/align/p{p:03d}.txt").read_text().splitlines()
            valid = {int(m[1]) for line in lines if (m:=re.match(r"^(\d+)\s+\d",line))}
            mixed = sum(1 for r in projection(data,p)[0] if r["line"] in valid and
                        len((r.get("lm_text") or "").split())>=3 and "¤" in r["lm_text"])
            ranks.append((-mixed,p))
        selected.extend(p for _,p in sorted(ranks)[:2])
    check(sorted(selected)==PAGES)
    return sorted(selected)


def issue(data,out,team):
    check(set(COPY[team])<=set(select(data)))
    (out/"answers").mkdir(parents=True)
    (out/"original").mkdir()
    put(out/"TASK.md",BRIEF.encode())
    for p in COPY[team]:
        lab = f"p{p:03d}"
        put(out/f"original/{lab}.png",(data/f"pages/{lab}.png").read_bytes())
        d = out/"rows"/lab
        d.mkdir(parents=True)
        for row in projection(data,p)[0]:
            key = f'{row["line"]:02d}'
            put(d/f"r{key}.jpg",(data/f"linecrops/{lab}/l{key}.jpg").read_bytes())
    return tree(out)


def lock(out,team,inputs):
    check(tree(out)==inputs)
    pins = {}
    for p in COPY[team]:
        lab = f"p{p:03d}"
        f = out/f"answers/{lab}.json"
        raw = f.read_bytes()
        body = decode(raw)
        keys = {x.stem[1:] for x in (out/"rows"/lab).glob("r*.jpg")}
        check(set(body)=={"page","rows"} and body["page"]==p and body["rows"].keys()==keys)
        check(all(type(t) is str and len(t)<=800 and t.isprintable() for t in body["rows"].values()))
        f.chmod(0o400)
        pins[str(p)] = digest(raw)
    return pins


def counterpart(team):
    return sorted([WITH[team],WITH[LOOK[team]]])


def draft_fold(data,base,p):
    check(p in PAGES)
    team, = [name for name,group in split_fold().items() if p in group]
    rows,src = projection(data,p)
    first = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in rows}
    answers = []
    pins = [src]
    for stage,t in (("text",team),("look",LOOK[team])):
        mark = base.parent/f"seals/fold2-{t}-{stage}-done.json"
        label = f"p{p:03d}"
        raw = (base/f"fold2/{stage}/{t}/answers/{label}.json").read_bytes()
        check(digest(raw)==decode(mark.read_bytes())[label])
        pins.append(digest(raw))
        answers.append(decode(raw)["rows"])
    _,corrected = two_pass(first,*answers)
    return [dict(row=int(k),toks=v.split(),first=first[k].split(),ps=[1.0]*len(v.split()),crop=True)
            for k,v in corrected.items()],pins


def guide():
    msg = prompt()
    msg = msg.replace("you do not see them typed.",
                      "on one page a separate copy of the notation is supplied.")
    prefix = ("Both pages have the same task. Read in ascending page order. A copy of the visible "
              "symbols on one page, if supplied in notation.json, is by a separate fallible reader. "
              "Do not treat it as a key. On the other page, infer what you can from the words alone. "
              "For both pages identify definitions, dependencies and implications in the German argument. "
              "In the reason for each forecast include what would count against the prediction. "
              "After the return to the image, inspect the original formulas on both pages. "
              "Do not edit formula markers. Keep observed words and hypotheses separate.\n\n")
    return prefix+msg


def make(data,base,team):
    group = counterpart(team)
    root = base/"math"
    out = root/"words"/team
    rd = out/"readers"/team
    notes = {}
    for owner in COPY:
        inputs = decode((root/f"{owner}-copy.json").read_bytes())
        pins = lock(root/"copy"/owner,owner,inputs)
        check(decode((root/f"{owner}-locked.json").read_bytes())==pins)
        notes.update(pins)
    check(sorted(map(int,notes))==PAGES)
    rd.mkdir(parents=True)
    put(rd/"TASK.md",guide().encode())
    save_new(out/"readers/index.json",[dict(reader=team,fold=2,pages=group)])
    inputs = {}
    for p in group:
        d = rd/f"page{p:03d}"
        d.mkdir()
        rows,inputs[str(p)] = draft_fold(data,base,p)
        with optical_only(data,{p:rows}):
            text = sw.page_text(p)
        text = text[:text.index("`Wort?`")]+text[text.index("Under some rows"):]
        put(d/"text.md",text.encode())
        if WITH[team]==p:
            owner, = [name for name,group in COPY.items() if p in group]
            path = root/f"copy/{owner}/answers/p{p:03d}.json"
            check(put(d/"notation.json",path.read_bytes())==notes[str(p)])
    return dict(team=team,parents=inputs,inputs=tree(out))


def seal_pair(data,base,team,meta,ink=None):
    out = base/"math/words"/team
    rd = out/"readers"/team
    check(meta["team"]==team)
    pin_files(out,meta["inputs"])
    if ink:
        pin_files(out,ink)
    done = rd/("done.txt" if ink else "step1_done.txt")
    check(done.read_text().strip()=="DONE")
    counts = {}
    files = [done]
    for p in counterpart(team):
        rows,pins = draft_fold(data,base,p)
        check(meta["parents"][str(p)]==pins)
        d = rd/f"page{p:03d}"
        prior = spots(d,rows,"forecasts")
        if ink:
            counts[str(p)] = len(spots(d,rows,"decisions",prior))
            files.append(d/"decisions.tsv")
        else:
            check(not (d/"decisions.tsv").exists() and (d/"argument.md").read_text().strip())
            counts[str(p)] = len(prior)
            files.extend([d/"argument.md",d/"forecasts.tsv"])
    for f in files:
        f.chmod(0o400)
    return dict(counts=counts,outputs={str(f.relative_to(out)):digest(f.read_bytes()) for f in files})


def release(data,base,team,meta,prior):
    out = base/"math/words"/team
    check(prior==seal_pair(data,base,team,meta))
    gallery = base.parent/"gallery/f2"
    check((gallery/"index.json").is_file())
    shutil.copytree(gallery,out/"gallery_f2")
    rows = {p:draft_fold(data,base,p)[0] for p in counterpart(team)}
    with optical_only(data,rows):
        sw.cmd_ink(SimpleNamespace(out=out))
    rd = out/"readers"/team
    check(tree(gallery)==tree(rd/"gallery")==tree(out/"gallery_f2"))
    pin_files(out,prior["outputs"])
    return tree(out)
