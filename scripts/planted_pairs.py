"""H19c: planted word pairs.  For the pairs (chain's word h, transcription's word t) at which chain and transcription differ
on the fold pages (folds 1, 2), places drawn at random FROM THE TRANSCRIPTION ALONE where it has t (decoy h) or h (decoy t).
Writes KEY.json in the format of h19_build.py.   usage: h19c_build.py OUTKEY [--n 33] [--seed 19]
Research script as run on 25 Dec 2026 (notebook H19c); the key it writes is held back (annotations/outline_judge/README.md)."""
import collections, json, os, random, re, sys
sys.path[:0] = ["/project/scripts", "/project/src"]
import cv
from look_again import load_answers
from correct import pairs
from htr.charset import normalize
S = "/tmp/claude-1001/s/330651796628/scratchpad"
N = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 33
rnd = random.Random(int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 19)
clean = lambda t: " ".join(normalize(t).split()); wd = lambda t: re.sub(r"[^a-zäöü0-9]", "", t)
END = ["", "e", "en", "er", "es", "em", "n", "s", "r", "m", "t", "te", "ten", "et", "st", "ern", "nen"]
def klass(x, y):
    for a in END:
        for b in END:
            if x.endswith(a) and y.endswith(b) and x[:len(x) - len(a)] == y[:len(y) - len(b)] and len(x) - len(a) >= 2: return "ending"
    if x.endswith(y) or y.endswith(x) or x.startswith(y) or y.startswith(x): return "part"
    return "different"
RB = json.load(open("/project/annotations/row_boxes.json"))["pages"]
def has_box(p, r):
    rows = RB[f"{p:03d}"]["rows"]; return 0 <= r < len(rows) and bool(rows[r])
L = cv.arm_lines("a1_lmb"); diff = collections.Counter(); diff_rows = set(); OUT = {}; occ = collections.defaultdict(list)
for k in (1, 2):
    a1, _ = load_answers([f"/project/data/correct/a1_lmb/text_v1_opus/f{k}"]); a2, _ = load_answers([f"/project/data/correct/a1_lmb/look_v1_opus/f{k}"])
    for key, r in sorted(L[k][1].items()):
        k2 = (key[0], int(key[1])); first = (r.get("lm_text") or "").split(); v1, v2 = a1.get(k2) or {}, a2.get(k2)
        now = clean(v1.get("strict") or " ".join(first)).split()
        fin = clean(v2["final"]).split() if v2 and (v2.get("final") or "").strip() else None
        ref = r["text"].split(); out = fin if fin is not None else now; OUT[(k,) + k2] = [wd(x) for x in out]
        if not has_box(*k2): continue
        for i, j in pairs(ref, out):
            if i is None or j is None: continue
            x, y = wd(ref[i]), wd(out[j])
            if not re.search("[a-zäöü]", x) or not re.search("[a-zäöü]", y) or "¤" in ref[i] or "¤" in out[j]: continue
            if x != y and klass(x, y) == "different" and len(x) >= 2 and len(y) >= 2:
                diff[(y, x)] += 1; diff_rows.add((k,) + k2)
        for i, tok in enumerate(ref):
            if "¤" not in tok and re.fullmatch(r"[a-zäöü]{2,}", wd(tok) or ""): occ[wd(tok)].append((k, k2[0], k2[1], i))
print("pairs (chain's h, transcription's t) at which they differ:", len(diff), "| places", sum(diff.values()), "| rows holding one", len(diff_rows))
key = []; used_rows = set(); per = collections.Counter()
def draw(true_word, decoy, kind, pair):
    c = [o for o in occ.get(true_word, []) if o[:3] not in diff_rows and o[:3] not in used_rows]
    if not c: return False
    k, p, r, i = rnd.choice(c); ref = L[k][1][(p, r)]["text"].split()
    sent = " ".join("____" if t == i else w for t, w in enumerate(ref))
    cands, role = [true_word, decoy], ["true", "decoy"]
    if rnd.random() < 0.5: cands, role = cands[::-1], role[::-1]
    key.append(dict(fold=k, page=p, row=r, sent=sent, nth=i + 1, of=len(ref), kind=kind, pair=list(pair), true=true_word, decoy=decoy, cand=dict(A=cands[0], B=cands[1]), role=dict(A=role[0], B=role[1]),
                    chain_has=true_word in OUT.get((k, p, r), []), chain_has_decoy=decoy in OUT.get((k, p, r), [])))
    used_rows.add((k, p, r)); return True
PL = sorted(diff); avail = collections.Counter()
for kind in ("t-true", "h-true"):
    order = PL[:]; rnd.shuffle(order); n = 0
    for rounds in range(2):
        for h, t in order:
            if n >= N: break
            tw, dec = (t, h) if kind == "t-true" else (h, t)
            if per[(tw, dec)] > rounds: continue
            if draw(tw, dec, kind, (h, t)): per[(tw, dec)] += 1; n += 1
    avail[kind] = sum(1 for h, t in PL if occ.get(t if kind == "t-true" else h))
    print(kind, "places drawn:", n, "| pairs with at least one occurrence of the true word elsewhere:", avail[kind], "of", len(PL))
rnd.shuffle(key)
for q, it in enumerate(key):
    it["id"] = f"p{q % 3}-{q // 3 + 1:02d}"
os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True); json.dump(key, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("key:", len(key), collections.Counter(it["kind"] for it in key), "| distinct true words", len({it["true"] for it in key}), "| the chain has the true word in that row:", sum(it["chain_has"] for it in key), "| the chain has the decoy in that row:", sum(it["chain_has_decoy"] for it in key))
