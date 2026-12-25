"""How often does correct.word_marks give a changed word the certainty of the wrong declaration?  (the other worker's
confidence audit: the first declaration whose new wording holds the word wins.)  Counts only.
usage: attrib.py RUN_DIR [RUN_DIR ...]      each with readings/pNNN.json and passes/text/answers/pNNN.json"""
import glob, json, os, re, sys, collections
sys.path[:0] = ["/project/scripts", "/project/src"]
import correct as K
from htr.charset import normalize
bucket = lambda s: "s?" if not isinstance(s, (int, float)) else "s90+" if s >= 90 else "s75-89" if s >= 75 else "s50-74" if s >= 50 else "s<50"
clean = lambda t: " ".join(normalize(t).split())
for run in sys.argv[1:]:
    ans, bad = K.load_answers([f"{run}/passes/text_routed"]); c = collections.Counter()
    files = sorted(glob.glob(f"{run}/passes/readings/p*.json")) or sorted(glob.glob(f"{run}/passes/text/pages/p*.json"))
    for f in files:
        p = int(re.search(r"p(\d+)\.json", f).group(1))
        for l in json.load(open(f, encoding="utf-8"))["lines"]:
            v = ans.get((p, int(l["line"])))
            first = (l.get("lm_text") or "").split()
            if not v or not first: continue
            ch = v.get("changes") or []
            decl = [(normalize(str(x.get("to") or "")).split(), normalize(str(x.get("from") or "")).split(), x.get("kind") or "?", x.get("sure")) for x in ch]
            final = clean(v.get("strict") or " ".join(first)).split()
            for i, j in K.pairs(first, final):
                if j is None: continue
                ft, bt = (first[i] if i is not None else None), final[j]
                if ft == bt: continue
                c["changed words"] += 1
                hold = [d for d in decl if bt in d[0]]
                if not hold: c["no declaration holds the word"] += 1; continue
                if len(hold) == 1: continue
                c["two or more declarations hold the word"] += 1
                cats = {(d[2], bucket(d[3])) for d in hold}
                if len(cats) == 1: continue
                c["... with different kind or certainty class"] += 1
                better = [d for d in hold if ft is not None and ft in d[1]]            # the declaration that also names the old word
                if len(better) == 1 and (better[0][2], bucket(better[0][3])) != (hold[0][2], bucket(hold[0][3])): c["... where the declaration naming the old word differs from the first"] += 1
                elif len(better) != 1: c["... where the old word does not settle it"] += 1
    print(os.path.basename(run.rstrip("/")), len(files), "pages;", "; ".join(f"{k}: {v}" for k, v in c.items()))
