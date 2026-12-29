"""Sums only (H112): what two typings of a formula differ in, named more finely than `differ_in`; and, among formulas
typed "alike", those that differ in commas, inside brackets or outside.  usage: kinds.py LISTS [LISTS ...]
(folders of page lists, `*.json` with `tokens`; for 1927 a build's v79 and v20, for 1929/30 the chain's third_g1/2)."""
import sys, os, json, glob, collections
sys.path[:0] = ["/project/scripts/ms1927", "/project/scripts", "/project/src"]; os.environ["GB_NO_1927"] = "1"
import formula_check as FC, arbiter as AR
BR = {"(", ")", "[", "]", "⦃", "⦄", "\\{", "\\}", "{", "}"}; TEST = {25, 45, 64, 85, 91, 113}
def kind(a, b):
    """a, b: fnorm sign tuples, a the shorter."""
    if len(a) > len(b): a, b = b, a
    for w in ("\\underline", "\\overline", "‾"):
        if b[:2] == (w, "{") and b[-1:] == ("}",) and b[2:-1] == a: return "a line under the whole formula" if w == "\\underline" else "a bar over the whole formula"
    n = len(b) - len(a)
    if n > 0:
        for s in range(n + 1):
            if b[s:s + len(a)] == a:
                more = b[:s] + b[s + len(a):]
                if all(x in BR for x in more): return "brackets or a brace at an end, nothing else (%s)" % ("1" if n == 1 else "2" if n == 2 else "3+")
                if "\\underline" in more and all(x in BR or x == "\\underline" for x in more): return "a line under the whole formula"
                return "more formula at an end (%s signs)" % ("1" if n == 1 else "2-3" if n <= 3 else "4+")
    plain = lambda x: tuple(t for t in x if t not in ("\\underline",))
    if plain(a) != a or plain(b) != b:
        if sorted(t for t in a if t not in BR and t != "\\underline") == sorted(t for t in b if t not in BR and t != "\\underline") and ("\\underline" in a) != ("\\underline" in b): return "a line under a part of the formula"
    return "otherwise different"
def commas(text):
    """(commas inside round or square brackets, commas outside) of a typed formula."""
    d = 0; i = o = 0
    for s in AR.signs(text):
        if s in ("(", "["): d += 1
        elif s in (")", "]"): d = max(0, d - 1)
        elif s == ",": i, o = (i + 1, o) if d else (i, o + 1)
    return i, o
for folder in sys.argv[1:]:
    T = collections.Counter()
    for f in sorted(glob.glob(folder + "/*.json")):
        A = json.load(open(f, encoding="utf-8"))
        if not isinstance(A, dict) or "tokens" not in A: continue
        name = os.path.basename(f)[:-5]
        if name[:1] == "p" and name[1:4].isdigit() and int(name[1:4]) in TEST: T["(reserved pages left out)"] += 1; continue
        for t in A["tokens"]:
            if t["struck"] or not FC.FORMULA.match(str(t["text"]).strip()): continue
            s = t.get("second")
            if not s or s.get("text") is None: continue
            a, b = FC.symbols(t["text"]), FC.symbols(s["text"]); long_ = "four or more signs" if len(a) >= 4 else "under four signs"
            if s.get("same"):
                T["typed alike"] += 1
                dv = s.get("divided") or {}
                if s.get("reordered") or s.get("row") is not None or (dv and not (dv.get("first") == 1 == dv.get("second"))): continue
                ca, cb = commas(t["text"]), commas(s["text"])
                if ca[0] != cb[0]:
                    T[("typed alike, another number of commas inside brackets", long_)] += 1
                    if os.environ.get("KINDS_SHOW"): print("      ", name, t["row"], "|", t["text"], "|", s["text"])
                elif ca[1] != cb[1]: T[("typed alike, another number of commas outside brackets", long_)] += 1
                continue
            T["typed differently"] += 1; T[("differently: " + kind(tuple(a), tuple(b)), long_)] += 1
    print("==", folder.replace(os.path.dirname(os.path.dirname(folder.rstrip("/"))) + "/", ""))
    for k, v in sorted(T.items(), key=str): print("  ", k if isinstance(k, str) else " | ".join(k), v)
