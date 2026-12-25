"""Line lists of the study.  Bernays lines of folds 0-4 (never the test pages); a sample of Faulhaber lines."""
import json, random, sys
sys.path.insert(0, "/project/src"); sys.path.insert(0, "/project/data/agents/_shared")
OUT = "/project/data/agents/probe"
TEST = {25, 45, 64, 85, 91, 113}
FOLDS = [f["pages"] for f in json.load(open("/project/config/folds.json"))["folds"]]

def bernays():
    import os
    c = f"{OUT}/items_be.json"
    if os.path.exists(c):
        return json.load(open(c))
    from htr.data import bernays_items
    from htr.charset import normalize, fix_typos
    A = []
    for k, pages in enumerate(FOLDS):
        assert not TEST & set(pages)
        if k < 2:      # the fold reading files, as asked; typing errors corrected as the training code does
            for p in pages:
                for l in json.load(open(f"/project/data/cv/a1_lmb/p{p:03d}.json"))["lines"]:
                    if l.get("text") and l.get("spec") == "T":
                        A.append(dict(fold=k, page=p, line=l["line"], text=fix_typos(normalize(l["text"])), approx=bool(l.get("approx")),
                                      img=f"/project/data/lines/p{p:03d}/l{l['line']:02d}.png"))
        else:
            for i in bernays_items(pages=pages, include_approx=True, include_formula_only=False):
                A.append(dict(fold=k, page=i["page"], line=i["line"], text=i["text"], approx=bool(i["approx"]), img=i["img"]))
    A.sort(key=lambda i: (i["page"], i["line"]))
    json.dump(A, open(c, "w"), ensure_ascii=False, indent=0)
    return A

def faulhaber(n=2000, nval=200):
    L = [json.loads(l) for l in open("/project/data/fh/train_r6z.jsonl")]
    L = [l for l in L if 300 <= l["w"] <= 1500 and l["w"] / max(1, len(l["text"])) > 7]
    random.Random(7).shuffle(L)
    return L[:n + nval]
