"""Sums only: the formulas of the 1927 notebook (92 pages of the edition's lists) that two readers typed alike, of four
or more signs, and how many of them the page pictures place: the row's frame, and the stretch of the row between the
neighbouring typed words (third.stretch).  No text, no coordinate is printed.  usage: agreed_long.py BUILD"""
import sys, os, json, collections, statistics
sys.path[:0] = ["/project/scripts/ms1927", "/project/scripts", "/project/src"]; os.environ["GB_NO_1927"] = "1"
import arbiter as AR, marks as MK, collate as C, third as TH
L = MK.load_lists(sys.argv[1]); T = collections.Counter(); share = collections.defaultdict(list); rows = collections.defaultdict(set); per_row = collections.Counter()
for n, P in sorted(L.items(), key=lambda kv: kv[1]["page"]):
    cls = "pages in held-back blocks" if P["page"] in MK.HELD else "other pages"
    T[(cls, "pages")] += 1
    for i, t in enumerate(P["tokens"]):
        if not AR.formula_token(t):
            continue
        s = t.get("second") or {}; ln = len(AR.norm(C.first_reading(t)))
        T[(cls, "formulas")] += 1
        if not s.get("same"):
            continue
        T[(cls, "typed alike by both")] += 1
        if ln < C.SECOND_FROM:
            continue
        T[(cls, "typed alike, four or more signs")] += 1; T[(cls, "  of them 4-6 signs" if ln <= 6 else "  of them 7 or more signs")] += 1
        T[(cls, "  of them: first reader's certainty 80 or more")] += (t.get("cert") or 0) >= 80
        T[(cls, "  of them: the same signs divided or ordered differently, or a row apart")] += bool(s.get("divided") or s.get("reordered") or s.get("row") is not None)
        T[(cls, "  of them: on a row printed on another page than its ink (pg)")] += bool(t.get("pg") and t["pg"] != n)
        T[(cls, "  of them: inserted by the collator (no word position)")] += t.get("k") is None
        alone = sum(1 for u in P["tokens"] if AR.formula_token(u) and (u.get("pg") or n) == (t.get("pg") or n) and u["row"] == t["row"]) == 1
        T[(cls, "  of them: the only formula typed on its row")] += alone
        T[(cls, "  of them: the only formula on its row and 7 or more signs")] += alone and ln >= 7
        st = TH.stretch(L, n, i)
        if st is None:
            T[(cls, "NOT placed: no frame for the row")] += 1; continue
        x0, x1, fr, how, run, pg = st
        T[(cls, "placed: the row's frame")] += 1; T[(cls, "  stretch bounded by: " + how)] += 1
        w = (x1 - x0) / max(1, fr[2] - fr[0]); share[cls].append(w); rows[cls].add((pg, t["row"])); per_row[(cls, pg, t["row"])] += 1
        T[(cls, "  stretch is the whole row" if w > 0.98 else "  stretch under half the row" if w < 0.5 else "  stretch half the row or more")] += 1
for cls in ("pages in held-back blocks", "other pages"):
    print("==", cls)
    for k, v in T.items():
        if k[0] == cls: print("  ", k[1], v)
    if share[cls]:
        print("   rows holding them:", len(rows[cls]), "| rows with one such formula:", sum(1 for k, v in per_row.items() if k[0] == cls and v == 1), "| share of the row's width, median:", round(statistics.median(share[cls]), 2))
