#!/usr/bin/env python
"""The script of one capital letter, asked without any typing in front of the reader (notebook entry H105).

Where two typists differ in the alphabet of a name of several letters (one typed `\\mathfrak{Abc}`, the other `Abc`),
a reader who is shown the two typings tends to find its own make's typing in the ink (H103, H104).  Here the reader
sees only cuttings of formulas that hold the name's capital, shuffled, and sorts them by the shape of that capital
before it sees four labelled examples; then it says for each cutting which script the capital is in.

    script_groups.py pool LISTS                      what the notebook offers (counts; no reader, no text)
    script_groups.py packet LISTS DEST [--seed 105]  DEST/reader/{TASK.md, examples.md, item*.png, example*.png}, DEST/host-only.json
    script_groups.py score DEST                      counts; DEST/score.json
    script_groups.py publish DEST OUT                the round's tables without pictures

Items of a packet, all cut in the same way (the row's band with the formula's stretch marked, and the stretch enlarged):
    asked          the formulas in which the two typists differ in the alphabet of the name
    latin name     formulas in which both typists have the name in Latin letters                  (known: Latin)
    latin single   formulas both typed alike that hold the capital as a single Latin letter         (known: Latin)
    german single  formulas both typed alike that hold the capital as a single German letter        (known: German)
    repeat         an asked formula once more under another number                                  (the same answer)
"Known" means that two typists of two makes typed it so; it is not a look at the ink by a third party.
The notebook has no formula in which both typists have a name of several letters in German letters, so the German
examples are single capitals; the single Latin capitals are there so that "a name" and "Latin" are not one thing.
"""
from __future__ import annotations
import argparse, collections, csv, hashlib, json, os, random, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
os.environ.setdefault("GB_NO_1927", "1")
import collate as C                                      # noqa: E402
import marks as MK                                       # noqa: E402
import arbiter as AR                                     # noqa: E402
import style_rule as SR                                  # noqa: E402
from formulas import fnorm, from_group                   # noqa: E402

KINDS = ("asked", "latin name", "latin single", "german single")
BRIEF = """# The script of one capital letter

You are looking at photographs of a handwritten notebook of mathematical logic (German, 1927).  In formulas the
writer uses letters of two scripts: Latin letters and German letters (the German handwriting forms).  Every
numbered item is one formula on its row, and in that formula stands the capital letter **{X}**, sometimes alone,
sometimes as the first letter of a short name.  The only question is: **in which script is that capital written?**
Nothing is typed out for you, and nothing else about the formula matters.

## What is in your folder

* `itemNN_1.png` (and for a long formula `itemNN_2.png`): at the top the whole row, reduced, with two red ticks that
  mark the stretch of the formula; below it that stretch enlarged, with rulers.  The capital **{X}** you are asked
  about stands inside the marked stretch.
* `items.md`: for every item one line that says where in the marked formula the capital **{X}** stands (the first
  letter of a three-letter name, or the first letter of the formula).  It says nothing about the script.
* `examples.md` with four pictures: two capitals **{X}** known to be Latin and two known to be German.
  **Do not open `examples.md` or the example pictures before step 2.**

## Work in this order

1. **Sort by shape, without the examples.**  Look at every item.  Describe the capital in a few words: where the
   stroke begins, what the top and the upper right of the letter do, loops, whether it goes below the line.  Put
   the items into groups by the shape of the capital alone and call the groups `g1`, `g2`, ...  (two groups, or
   more if you see more shapes).  Write `groups.tsv`, one line an item:
   `item <tab> group <tab> the shape in a few words`.
2. **Then open `examples.md` and its pictures.**  Decide which of your groups has the shape of the Latin examples and
   which the shape of the German ones.  Go back to any item you are unsure of.  Write `answers.tsv`, one line an
   item: `item <tab> latin | german | cannot tell <tab> certainty 0-100 <tab> group <tab> a few words on what you saw`.
3. Write `done.txt` with one line.

## Rules

* Judge the ink of the capital, not what a formula of this kind usually has.  The same name or letter can be written
  in either script; that is the question.
* Answer for the letter that `items.md` points at.  If you cannot find it in the marked stretch, answer
  `cannot tell` and say so.
* `cannot tell` is a full answer.  A wrong `latin` or `german` costs far more than a `cannot tell`.
* Every item gets a line in both files.
"""


def cnt(seq, sym):
    return sum(tuple(sym[i:i + len(seq)]) == tuple(seq) for i in range(len(sym) - len(seq) + 1))


def names_in_dispute(lists):
    """{(the name's signs as the first reading has them, as the second has them): [(page name, index)]} for the
    formulas whose two typings differ in the alphabet of a name typed as one command and that nothing settled."""
    out = collections.defaultdict(list)
    for n, L in lists.items():
        for i, t in enumerate(L["tokens"]):
            sec = t.get("second") or {}
            if not AR.formula_token(t) or not AR.differs(t) or not sec.get("text"):
                continue
            first = C.first_reading(t)
            if not SR.group_name(first, sec["text"]):
                continue
            a, b = fnorm(first), fnorm(sec["text"]); p, q = from_group(first), from_group(sec["text"])
            idx = [k for k, (u, v) in enumerate(zip(a, b)) if u != v and (p[k] or q[k])]
            runs = []
            for k in idx:
                if runs and k == runs[-1][-1] + 1:
                    runs[-1].append(k)
                else:
                    runs.append([k])
            for r in runs:
                out[(tuple(a[k] for k in r), tuple(b[k] for k in r))].append((n, i))
    return out


def german(sign):
    return str(sign).startswith("FR")


def pool(lists, name, framed=None):
    """The items the notebook offers for one name -> {kind: [(page name, index)]}.  name: (first's signs, second's
    signs); the capital is the first sign of each."""
    import third as TH
    a, b = name; G, L = (a, b) if german(a[0]) else (b, a); capG, capL = G[0], L[0]
    framed = framed or (lambda n, i: TH.stretch(lists, n, i) is not None)
    out = {k: [] for k in KINDS}
    for n, Lst in sorted(lists.items(), key=lambda kv: kv[1]["page"]):
        for i, t in enumerate(Lst["tokens"]):
            if t.get("struck") or not AR.formula_token(t) or not framed(n, i):
                continue
            first = C.first_reading(t); f1 = tuple(fnorm(first) or ()); sec = t.get("second") or {}
            f2 = tuple(fnorm(sec["text"]) or ()) if sec.get("text") else None
            both = lambda seq: cnt(seq, f1) and ((f2 is not None and cnt(seq, f2)) or sec.get("same") is True)
            if f2 is not None and ((cnt(G, f1) and cnt(L, f2)) or (cnt(L, f1) and cnt(G, f2))):
                out["asked"].append((n, i))
            elif both(L) and not cnt(G, f1) and not (f2 and cnt(G, f2)):
                if cnt(L, f1) == 1:                               # the name once in the formula
                    out["latin name"].append((n, i))
            elif sec.get("same") is True and not cnt(G, f1) and not cnt(L, f1):
                fg = from_group(first); once = lambda c: f1.count(c) == 1 and f1[0] == c and not fg[0]      # once, and the formula's first sign: the reader is told where to look
                if once(capG) and capL not in f1:
                    out["german single"].append((n, i))
                elif once(capL) and capG not in f1:
                    out["latin single"].append((n, i))
    return out


def one_name(lists):
    D = names_in_dispute(lists)
    assert len(D) == 1, f"this round is built for one name; the lists hold {len(D)}"
    return next(iter(D))


def cmd_pool(a):
    lists = MK.load_lists(a.lists); D = names_in_dispute(lists)
    print(f"names of several letters whose alphabet the two typists type differently: {len(D)}; formulas a name: {sorted(len(v) for v in D.values())}")
    for name in D:
        P = pool(lists, name); held = lambda v: sum(lists[n]["page"] in MK.HELD for n, _ in v)
        print("  a name of", len(name[0]), "letters: " + "; ".join(f"{k} {len(v)} (on pages inside held-back blocks {held(v)}, pages {len({n for n, _ in v})})" for k, v in P.items()))


def cmd_packet(a):
    rng = random.Random(a.seed); lists = MK.load_lists(a.lists); name = one_name(lists); P = pool(lists, name)
    X = str(name[0][0])[2:] if german(name[0][0]) else str(name[0][0])
    free = lambda v: [x for x in v if lists[x[0]]["page"] not in MK.HELD]          # examples come from pages the host may look at
    ex = {}
    for kind, label in (("latin name", "latin"), ("german single", "german")):
        c = free(P[kind]); rng.shuffle(c); seen = set(); first = []
        for x in c:                                              # examples from different pages where the notebook has them
            if x[0] not in seen:
                seen.add(x[0]); first.append(x)
        ex[label] = (first + [x for x in c if x not in first])[:a.examples]
        assert len(ex[label]) == a.examples, f"too few {kind} formulas outside the held-back blocks for the examples"
    used = set(ex["latin"]) | set(ex["german"])

    def draw(kind, n):
        c = [x for x in P[kind] if x not in used]; rng.shuffle(c)
        by_page = collections.defaultdict(list)
        for x in c:
            by_page[x[0]].append(x)
        out = []                                                  # spread over the pages: one from each in turn
        while len(out) < n and any(by_page.values()):
            for pg in sorted(by_page, key=lambda n_: lists[n_]["page"]):
                if by_page[pg] and len(out) < n:
                    out.append(by_page[pg].pop())
        return out
    items = [dict(kind="asked", pname=n, i=i) for n, i in P["asked"]]
    items += [dict(kind="latin name", pname=n, i=i, truth="latin") for n, i in draw("latin name", a.latin_names)]
    items += [dict(kind="latin single", pname=n, i=i, truth="latin") for n, i in draw("latin single", a.latin_singles)]
    items += [dict(kind="german single", pname=n, i=i, truth="german") for n, i in draw("german single", a.german_singles)]
    rep = [x for x in items if x["kind"] == "asked"]; rng.shuffle(rep)
    items += [dict(kind="repeat", pname=x["pname"], i=x["i"], of=(x["pname"], x["i"])) for x in rep[:a.repeats]]
    rng.shuffle(items)
    assert not os.path.exists(a.dest), "DEST exists: build into a new folder"
    fo = f"{a.dest}/reader"; os.makedirs(fo); mp = collections.Counter()
    for k, x in enumerate(items, 1):
        x["id"] = k; x["page"] = lists[x["pname"]]["page"]; x["row"] = lists[x["pname"]]["tokens"][x["i"]]["row"]
        pics, m, x["ink"] = AR.place_pictures(lists, x, a.zoom); x["files"] = [f"item{k:02d}_{j}.png" for j in range(1, len(pics) + 1)]
        for fn, im in zip(x["files"], pics):
            im.save(f"{fo}/{fn}")
        mp[x["kind"]] += m; mp["all"] += m
    for x in items:
        if x["kind"] == "repeat":
            x["of"] = next(y["id"] for y in items if y["kind"] == "asked" and (y["pname"], y["i"]) == tuple(x["of"]))
    where = lambda kind: f"the capital **{X}** is the first letter of the formula marked by the red ticks" if kind.endswith("single") else f"the capital **{X}** is the first letter of a three-letter name in the formula marked by the red ticks"
    open(f"{fo}/items.md", "w", encoding="utf-8").write("# Where to look\n\n" + "\n".join(f"* item {x['id']:02d} (`{'`, `'.join(x['files'])}`): {where(x['kind'])}." for x in items) + "\n")
    exs = []; md = ["# Examples", "", f"Four formulas in which the capital **{X}** is known.  The red ticks mark the formula on its row, as in the items.", ""]
    for label in ("latin", "german"):
        for j, (n, i) in enumerate(ex[label], 1):
            pics, m, ink = AR.place_pictures(lists, dict(pname=n, i=i), a.zoom); fn = f"example_{label}_{j}.png"; pics[0].save(f"{fo}/{fn}"); mp["examples"] += pics[0].width * pics[0].height / 1e6
            for extra, im in enumerate(pics[1:], 2):
                im.save(f"{fo}/example_{label}_{j}_{extra}.png"); mp["examples"] += im.width * im.height / 1e6
            exs.append(dict(label=label, pname=n, i=i, page=lists[n]["page"], row=lists[n]["tokens"][i]["row"], file=fn))
            md += [f"* `{fn}`: " + ("the first letter of the three-letter name in the marked formula" if label == "latin" else "the first letter of the marked formula") + f" is a **{'Latin' if label == 'latin' else 'German'}** capital **{X}**."]
    open(f"{fo}/examples.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    open(f"{fo}/TASK.md", "w", encoding="utf-8").write(BRIEF.replace("{X}", X))
    json.dump(dict(seed=a.seed, lists=os.path.abspath(a.lists), zoom=a.zoom, reader=a.reader, letters=len(name[0]), items=items, examples=exs),
              open(f"{a.dest}/host-only.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    kc = collections.Counter(x["kind"] for x in items); held = collections.Counter(x["kind"] for x in items if x["page"] in MK.HELD)
    print(f"items: {len(items)}: " + ", ".join(f"{k} {kc[k]} (held-back pages {held[k]})" for k in KINDS + ("repeat",)) + f"; examples {len(exs)} on pages {sorted({e['page'] for e in exs})}")
    print(f"pictures: {sum(len(x['files']) for x in items)} and the examples; megapixels: " + ", ".join(f"{k} {mp[k]:.1f}" for k in KINDS + ("repeat", "examples")) + f"; all {mp['all'] + mp['examples']:.1f}")
    print(f"pages of the items: {len({x['pname'] for x in items})}")


def read_answers(path):
    out = {}
    if not os.path.exists(path):
        return out
    for r in csv.reader(open(path, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        num = "".join(c for c in r[0] if c.isdigit()) if r else ""            # `7`, `07` or `item07`
        if num and r[0].strip().lower().replace("item", "").strip(" _").isdigit():
            r = [c.strip() for c in r] + [""] * 5
            out[int(num)] = dict(answer=r[1].lower(), certainty=int(r[2]) if r[2].isdigit() else 0, group=r[3], note=r[4])
    return out


def judge(items, ans, gate=None):
    """Counts of a sitting -> dict.  gate: {kind: how many of its known items must be answered as known}."""
    T = collections.Counter(); known = {k: [x for x in items if x["kind"] == k] for k in KINDS[1:]}
    for k, v in known.items():
        T[(k, "items")] = len(v); T[(k, "as known")] = sum(ans.get(x["id"], {}).get("answer") == x["truth"] for x in v)
        T[(k, "the other script")] = sum(ans.get(x["id"], {}).get("answer") in ("latin", "german") and ans[x["id"]]["answer"] != x["truth"] for x in v)
    rep = [x for x in items if x["kind"] == "repeat"]
    same = sum(ans.get(x["id"], {}).get("answer") == ans.get(x["of"], {}).get("answer") for x in rep)
    asked = [x for x in items if x["kind"] == "asked"]; got = collections.Counter(ans.get(x["id"], {}).get("answer", "no answer") for x in asked)
    sure = collections.Counter(ans[x["id"]]["answer"] for x in asked if x["id"] in ans and ans[x["id"]]["certainty"] >= 80)
    met = None
    if gate is not None:
        met = all(T[(k, "as known")] >= gate.get(k, 0) for k in known) and same == len(rep)
    groups = collections.defaultdict(set)
    for x in items:
        if x["id"] in ans:
            groups[ans[x["id"]]["group"]].add(x.get("truth") or x["kind"])
    return dict(known={k: [T[(k, "items")], T[(k, "as known")], T[(k, "the other script")]] for k in known}, repeats=[len(rep), same],
                asked=dict(items=len(asked), **{k: got[k] for k in ("latin", "german", "cannot tell", "no answer")}), asked_80_or_more=dict(sure),
                groups=len(groups), groups_holding_both_known_scripts=sum({"latin", "german"} <= v for v in groups.values()), gate_met=met)


def decide(score, need=5):
    """The registered rule of H105: with the gate met, the name is in a script if `need` or more of its asked formulas
    are answered so, none the other way with certainty 80 or more, and every repeat agrees."""
    if not score["gate_met"]:
        return "nothing follows", "the reader did not pass its known items"
    a = score["asked"]; sure = score["asked_80_or_more"]
    for s, other in (("latin", "german"), ("german", "latin")):
        if a[s] >= need and not sure.get(other, 0):
            return s, f"the capital is {s.capitalize() if s == 'latin' else 'German'} at {a[s]} of {a['items']} formulas"
    return "open", "the answers do not go one way"


def cmd_score(a):
    H = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); ans = read_answers(f"{a.dest}/reader/answers.tsv")
    gate = {"latin name": a.latin_names, "latin single": a.latin_singles, "german single": a.german_singles}
    S = judge(H["items"], ans, gate); S["decision"], S["why"] = decide(S); S["answers"] = len(ans); S["of"] = len(H["items"])
    for k, (n, ok, other) in S["known"].items():
        print(f"{k}: {ok} of {n} as known (the other script at {other}); needed {gate[k]}")
    print(f"repeats answered like the first showing: {S['repeats'][1]} of {S['repeats'][0]}; groups made: {S['groups']}, of them holding known items of both scripts: {S['groups_holding_both_known_scripts']}")
    print(f"the gate is {'met' if S['gate_met'] else 'NOT met'}")
    print("asked:", S["asked"], "| with certainty 80 or more:", S["asked_80_or_more"])
    cs = sorted(ans[x["id"]]["certainty"] for x in H["items"] if x["kind"] == "asked" and x["id"] in ans)
    print("certainty at the asked items:", cs, "| decision:", S["decision"], "-", S["why"])
    if a.controls:
        for x in H["items"]:
            if x["kind"] not in ("asked", "repeat") and x["page"] not in MK.HELD:
                v = ans.get(x["id"], {}); print(f"  item {x['id']:>2} p{x['page']:03d} l{x['row']:02d} {x['kind']:<14} known {x['truth']:<7} answered {v.get('answer', '-')} ({v.get('certainty', '-')}) group {v.get('group', '-')} | {v.get('note', '')[:90]}")
    json.dump(S, open(f"{a.dest}/score.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def cmd_publish(a):
    H = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); os.makedirs(a.out, exist_ok=True)
    with open(f"{a.out}/items.tsv", "w", encoding="utf-8") as f:
        f.write("item\tkind\tknown\tpage\trow\trepeat of\n")
        for x in H["items"]:
            f.write(f"{x['id']}\t{x['kind']}\t{x.get('truth', '')}\t{x['page']}\t{x['row']}\t{x.get('of', '')}\n")
    for fn in ("TASK.md", "examples.md", "answers.tsv", "groups.tsv"):
        if os.path.exists(f"{a.dest}/reader/{fn}"):
            shutil.copy(f"{a.dest}/reader/{fn}", f"{a.out}/{fn}")
    if os.path.exists(f"{a.dest}/score.json"):
        shutil.copy(f"{a.dest}/score.json", f"{a.out}/score.json")
    print(f"{a.out}: {len(H['items'])} items; files: {sorted(os.listdir(a.out))}; sha256 of the answers: "
          + (hashlib.sha256(open(f'{a.out}/answers.tsv', 'rb').read()).hexdigest()[:16] if os.path.exists(f"{a.out}/answers.tsv") else "-"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pool"); p.add_argument("lists"); p.set_defaults(f=cmd_pool)
    p = sub.add_parser("packet"); p.add_argument("lists"); p.add_argument("dest"); p.add_argument("--seed", type=int, default=105); p.add_argument("--reader", default="opus")
    p.add_argument("--latin-names", type=int, default=6); p.add_argument("--latin-singles", type=int, default=5); p.add_argument("--german-singles", type=int, default=7)
    p.add_argument("--repeats", type=int, default=2); p.add_argument("--examples", type=int, default=2); p.add_argument("--zoom", type=float, default=1.5); p.set_defaults(f=cmd_packet)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--controls", action="store_true")
    p.add_argument("--latin-names", type=int, default=5); p.add_argument("--latin-singles", type=int, default=4); p.add_argument("--german-singles", type=int, default=6); p.set_defaults(f=cmd_score)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("out"); p.set_defaults(f=cmd_publish)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
