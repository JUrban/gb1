"""Use the project's packet builders without any reference text, corrections or known lines."""
from pathlib import Path
from types import SimpleNamespace
import re

from roster import check, digest, decode, put, save_new, roster, FIRST, RESERVED, projection, text, ROOT
import look_again
import qwen_text

PAGE = re.compile(rb'"page": *(\d+),')
NAME = re.compile(r"Hs973-212_p(\d{3})_l(\d+)_w(\d+)")


def gallery(data,folder,k):
    groups,_ = roster()
    banned = RESERVED | set(FIRST) | set(groups[k])
    bank = data/"wordbank_b4a"
    def allowed():
        with (bank/"index.jsonl").open("rb") as f:
            for raw in f:
                tags = PAGE.findall(raw)
                check(len(tags)==1)
                p = int(tags[0])
                if p in banned:
                    continue
                obj = decode(raw)
                check(obj["page"]==p)
                yield obj
    selected = look_again.gallery_choice(allowed(),banned)
    folder.mkdir(parents=True)
    index = {}
    for w,group in selected.items():
        names = []
        for r in group:
            m = NAME.fullmatch(r["id"])
            check(m and int(m[1])==r["page"] and r["page"] not in banned)
            name = r["id"]+".png"
            src = bank/"img"/name
            check(not src.is_symlink())
            put(folder/name,src.read_bytes())
            names.append(name)
        index[w] = names
    check(index)
    save_new(folder/"index.json",index)
    return len(index),sum(map(len,index.values()))


def tree(root):
    return {str(p.relative_to(root)):digest(p.read_bytes()) for p in sorted(root.rglob("*"))
            if p.is_file() and p.relative_to(root).parts[0] not in {"answers","local","scratch"}}


def check_text(data,folder,pages,answers=False):
    plan = decode((folder/"sources.json").read_bytes())
    check(plan["instructions"]==digest((folder/"INSTRUCTIONS.md").read_bytes())==
          digest((ROOT/"config/corrector.md").read_bytes()))
    result = {}
    for p in pages:
        original,source = projection(data,p)
        name = f"p{p:03d}"
        raw = (folder/"pages"/(name+".txt")).read_bytes()
        check(raw==text(p,original) and plan["pages"][str(p)]==dict(packet=digest(raw),source=source))
        if answers:
            data_raw = (folder/"answers"/(name+".json")).read_bytes()
            obj = decode(data_raw)
            check(set(obj)=={"page","rows"} and type(obj["page"]) is int and obj["page"]==p)
            groups = {f'{r["line"]:02d}':r.get("lm_text") or "" for r in original}
            check(set(obj["rows"])<=groups.keys())
            for key,entry in obj["rows"].items():
                qwen_text.checked({key:entry},{key:groups[key]})
            result[name] = digest(data_raw)
    return result


def build(data,source,galleries,out,pages):
    check(not out.exists() and pages==sorted(set(pages)) and pages)
    _,folds = roster()
    k, = {folds[p] for p in pages}
    parents = check_text(data,source,pages,True)
    clean = out.parent/(out.name+"-staging")
    for d in ("input","responses"):
        (clean/d).mkdir(parents=True)
    for p in pages:
        label = f"p{p:03d}"
        save_new(clean/f"input/{label}.json",dict(blind=True,lines=projection(data,p)[0]))
        blob = (source/f"answers/{label}.json").read_bytes()
        check(digest(blob)==parents[label])
        put(clean/f"responses/{label}.json",blob)
    args = SimpleNamespace(out=out,stage1=[clean/"responses"],gallery=galleries/f"f{k}",
                           per_sheet=5,crops=data/"linecrops")
    look_again.build(args,pages,clean/"input",known=False)
    check(tree(out/"gallery")==tree(args.gallery))
    check(check_text(data,source,pages,True)==parents)
    for p in pages:
        label = f"p{p:03d}"
        for r in projection(data,p)[0]:
            path = data/"linecrops"/label/f'l{r["line"]:02d}.jpg'
            dst = out/"rows"/label/f'r{r["line"]:02d}.jpg'
            check(path.is_file()==dst.is_file())
            if path.exists():
                check(not path.is_symlink() and path.read_bytes()==dst.read_bytes())
    return dict(parents=parents,inputs=tree(out),fold=k,pages=pages)
