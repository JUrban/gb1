"""The 1934 comparison (H34 in notes/NOTEBOOK.md): what this host prepares for the exchange with the second worker.

    exchange.py locations OUT     the places of the letter questions of H15d: position, detector row, box, ordinals.
                                  No letter, no candidate, no verdict.  Beside it a private roster (ID -> question, row).
    exchange.py candidates OUT    for the unmasking, in the folder of `locations`: ID -> the two letters, the judges' answer and
                                  verdict.  Private until the mapping on the other host is fixed.
    exchange.py rows OUT          the reading by detector row in five layers (recogniser, text pass, image pass, final
                                  with and without struck words), the final tokens and the layout reader's record
    exchange.py check OUT         the files of OUT against its SHA256SUMS

What it writes holds text of the reading or places of it and stays under data/ (not in git).  On the screen: counts
and sums only.  A place is named as both hosts name it: position B001 to B063 in the photographs, the detector's row
number, the row's box in the page image (run/pages/NAME.png, pixels, origin top left, [x0, y0, x1, y1]).
"""
import collections, hashlib, json, os, re, secrets, struct, sys, time
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [f"{HERE}/src", f"{HERE}/scripts", f"{HERE}/scripts/ms1927", HERE]

RUN = f"{HERE}/data/ms1934/run"          # page images and detector rows: the manifest both hosts share
R1 = f"{HERE}/data/ms1934/R1"            # the stages' readings
FROZEN = f"{HERE}/data/ms1934/edition"   # frozen at d3de090, read only
ADDENDUM = f"{HERE}/data/ms1934/letters_v3"
SAME_SHEET = [{22, 24, 26}, {23, 27}, {46, 47, 50, 51}]   # positions that show one sheet or opening (reports/ms1934_freeze.md)
MATH = re.compile(r"\$[^$]*\$")
FORMULA = "¤"


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def dump(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, sort_keys=True); f.write("\n")


def manifest():
    """[(position, entry of pages.json)] in the order of the photographs"""
    return list(enumerate(json.load(open(f"{RUN}/pages.json", encoding="utf-8")), 1))


def boxes(name):
    return [dict(line=l["line"], bbox=l["bbox"]) for l in json.load(open(f"{RUN}/lines/{name}.json", encoding="utf-8"))["lines"]]


def geometry_sha(rows):
    """the second worker's digest of a page's rows (advice/adviser/44-local-qwen/geometry_roster.py)"""
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest()


def image_size(name):
    head = open(f"{RUN}/pages/{name}.png", "rb").read(24)
    assert head[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", name
    return list(struct.unpack(">II", head[16:24]))


def same_sheet(pos):
    return sorted(set().union(*[g for g in SAME_SHEET if pos in g]) - {pos})


def sums(out):
    names = sorted(os.path.relpath(os.path.join(d, f), out) for d, _, fs in os.walk(out) for f in fs if f != "SHA256SUMS")
    with open(f"{out}/SHA256SUMS", "w") as f:
        for n in names: f.write(f"{sha(os.path.join(out, n))}  {n}\n")
    return len(names), sha(f"{out}/SHA256SUMS")


def freeze_list_sha():
    """digest of the list of the 131 frozen files, recomputed from the files as they are now"""
    names = sorted(os.path.relpath(os.path.join(d, f), FROZEN) for d, _, fs in os.walk(FROZEN) for f in fs)
    return len(names), hashlib.sha256("".join(f"{sha(os.path.join(FROZEN, n))}  {n}\n" for n in names).encode()).hexdigest()


# ------------------------------------------------------------------------------------------------ places of H15d

def place(tokens, k, u, places):
    """one formula of a row: where it stands in the row and where the asked letter stands in it; no letter is named.
    tokens: the page's list; k: number of the formula's token; u: the collator's letter as formulas.fnorm gives it;
    places: numbers of the asked places among the u's of the formula (0, 1, ...), as in the key of the questions"""
    from formulas import fnorm
    from letters import LETTER
    t = tokens[k]; a = fnorm(t["text"]); at = [i for i, s in enumerate(a) if s == u]
    sym = [at[p] for p in places]; let = [i for i, s in enumerate(a) if LETTER.fullmatch(s)]
    row = [x for x in tokens if x["row"] == t["row"]]; forms = [x for x in row if "$" in x["text"]]
    return dict(formula=1 + next(i for i, x in enumerate(forms) if x is t), formulas_in_row=len(forms),
                token=1 + next(i for i, x in enumerate(row) if x is t), tokens_in_row=len(row),
                symbols=len(a), symbol_index=sym, letters=len(let), letter_index=[let.index(i) for i in sym],
                struck=bool(t.get("struck")), written_in_by_the_collator=bool(t.get("new")))


def asked_and_not(q, tokens):
    """rows of one question as the packet builder found them: {(page, row): [(token number, places)]}; the rows of the
    key are the ones asked, any other row was left out (one of the two letters also stands elsewhere in it)"""
    import letters as Lt
    from formulas import fnorm
    u, v = q["collator"], q["second"]; rows = collections.OrderedDict()
    for k, t in enumerate(tokens):
        x = t.get("second")
        if x is None or t.get("struck") or x["same"]: continue
        a = fnorm(t["text"])
        if len(a) < 4: continue
        w = Lt.disputed(a, fnorm(x["text"] or ""), u, v)
        if w and Lt.swap(Lt.typed(t["text"]), u, lambda s: Lt.BOX)[1] == a.count(u):
            rows.setdefault((t.get("pg") or q["page"], t["row"]), []).append((k, sorted(w)))
    return rows


def cmd_locations(out):
    if os.path.exists(f"{out}/locations.json"):
        sys.exit(f"{out}/locations.json is there already: the IDs are drawn once and kept")
    os.makedirs(out, exist_ok=True)
    key = json.load(open(f"{ADDENDUM}/KEY.json", encoding="utf-8")); pos = {e["name"]: (p, e) for p, e in manifest()}
    gids = [f"g{x}" for x in sorted(secrets.token_hex(2) for _ in key)]
    assert len(set(gids)) == len(key)
    secrets.SystemRandom().shuffle(gids)
    rows, private, seen = [], dict(rows={}, groups={}), set()
    for q, gid in zip(key, gids):
        tokens = json.load(open(f"{FROZEN}/lists/{q['page']}.json", encoding="utf-8"))["tokens"]
        found = asked_and_not(q, tokens); asked = {(r["page"], r["line"]): r for r in q["rows"]}
        assert set(asked) <= set(found) and len(found) - len(asked) == q.get("left_out", 0), (q["q"], len(found), len(asked))
        private["groups"][gid] = q["q"]
        for (pg, line), items in found.items():
            r = asked.get((pg, line))
            if r is not None:
                assert [(x["k"], x["places"]) for x in r["tokens"]] == items, (q["q"], r["row"])
            rid = f"r{secrets.token_hex(3)}"
            while rid in seen: rid = f"r{secrets.token_hex(3)}"
            seen.add(rid); p, e = pos[pg]; geo = boxes(pg); box = next(b["bbox"] for b in geo if b["line"] == line)
            rows.append(dict(id=rid, group=gid, asked=r is not None, position=p, page=f"B{p:03d}", image=pg, photo=e["photo"], side=e["side"],
                             image_size=image_size(pg), page_rows=len(geo), page_geometry_sha256=geometry_sha(geo), row=line, bbox=box,
                             same_sheet_as=same_sheet(p), occurrences=[place(tokens, k, q["collator"], w) for k, w in items]))
            private["rows"][rid] = dict(question=q["q"], judge=q["judge"], row=r["row"] if r else None)
    rows.sort(key=lambda r: r["id"])
    nf, fl = freeze_list_sha()
    doc = dict(schema="gb1-h15d-locations-v1", made=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), manuscript="PB-Lect34LogKalk (1934)",
               frozen_files=nf, frozen_list_sha256=fl, addendum_list_sha256=sha(f"{ADDENDUM}/SHA256SUMS"),
               how_to_read={"bbox": "the detector row in the page image run/pages/IMAGE.png: pixels, origin top left, [x0, y0, x1, y1]",
                            "formula": "the formula's number among the formulas of the row in the frozen reading, from 1, left to right, struck ones counted",
                            "token": "its number among all words and formulas of the row in the frozen reading, from 1",
                            "symbol_index": "places asked, counted from 0 in the formula's symbols as the frozen reading types them: a letter, digit, operator or bracket "
                                            "is one symbol, a German or script letter is one, a LaTeX command is one, sub- and superscript signs and scope braces count, "
                                            "braces around a single symbol and sentence punctuation do not",
                            "letter_index": "the same places counted from 0 among the letters of the formula only (Latin, German, script, Greek)",
                            "asked": "false for the row that was not put to the judges",
                            "same_sheet_as": "other positions whose photograph shows the same sheet or opening"},
               rows=rows)
    dump(doc, f"{out}/locations.json"); dump(private, f"{out}/roster_private.json")
    c = collections.Counter(r["group"] for r in rows if r["asked"])
    print(f"rows {len(rows)}: asked {sum(r['asked'] for r in rows)}, not asked {sum(not r['asked'] for r in rows)}; groups {len(gids)}; rows asked by group {sorted(c.values(), reverse=True)}")
    print(f"formulas {sum(len(r['occurrences']) for r in rows)}; places {sum(len(o['symbol_index']) for r in rows for o in r['occurrences'])}; "
          f"positions {len({r['position'] for r in rows})}; rows on a sheet photographed more than once {sum(bool(r['same_sheet_as']) for r in rows)}; "
          f"rows with one formula in the row {sum(all(o['formulas_in_row'] == 1 for o in r['occurrences']) for r in rows)}")
    print(f"frozen files {nf}, list {fl}")
    for f in ("locations.json", "roster_private.json"): print(f"{sha(os.path.join(out, f))}  {f}")


def cmd_candidates(out):
    """The table for the unmasking, keyed by the drawn IDs of locations.json: the two letters, the judge's answer for the
    row and the verdict of the question.  Written beside the roster and kept there until the mapping on the other host is fixed."""
    import letters as Lt
    if os.path.exists(f"{out}/candidates_private.json"):
        sys.exit(f"{out}/candidates_private.json is there already")
    key = {q["q"]: q for q in json.load(open(f"{ADDENDUM}/KEY.json", encoding="utf-8"))}; roster = json.load(open(f"{out}/roster_private.json", encoding="utf-8"))
    loc = {r["id"]: r for r in json.load(open(f"{out}/locations.json", encoding="utf-8"))["rows"]}
    A = Lt.answers_of(sorted(f"{ADDENDUM}/judges/{j}" for j in os.listdir(f"{ADDENDUM}/judges")))
    V = {n: Lt.verdict(q, A)[0] for n, q in key.items()}; rows = {}; c = collections.Counter()
    for rid, e in sorted(roster["rows"].items()):
        q = key[e["question"]]; a = A.get((q["q"], e["row"])) if e["row"] else None
        said = q["label"].get(a[0].upper()) if a else None; win = V[q["q"]]
        rows[rid] = dict(group=loc[rid]["group"], asked=loc[rid]["asked"], collator=Lt.tex_of(q["collator"]), second=Lt.tex_of(q["second"]),
                         judge_for_the_row=said, certainty=a[1] if a else None, verdict_of_the_question=win,
                         judged_letter=Lt.tex_of(q[win]) if win else None)
        if loc[rid]["asked"]: c["rows_for_" + str(said)] += 1
    for n, w in V.items(): c["verdict_" + str(w)] += 1
    dump(dict(schema="gb1-h15d-candidates-v1", locations_sha256=sha(f"{out}/locations.json"), addendum_list_sha256=sha(f"{ADDENDUM}/SHA256SUMS"), rows=rows),
         f"{out}/candidates_private.json")
    print({k: c[k] for k in sorted(c)}); print(f"{sha(out + '/candidates_private.json')}  candidates_private.json")


# ------------------------------------------------------------------------------------------------ the reading by row

def literal(tokens, with_struck):
    """a row's tokens as one line in the second worker's local convention: each formula one mark, nothing else changed"""
    return " ".join(" ".join(MATH.sub(f" {FORMULA} ", t["text"]) for t in tokens if with_struck or not t["struck"]).split())


def token_record(t, word):
    from formulas import fnorm
    if "$" in t["text"]:
        x = t.get("second"); n = len(fnorm(t["text"]))
        return dict(formula=True, tex=t["text"], symbols=n, struck=bool(t["struck"]), new=bool(t.get("new")),
                    second=None if x is None else "same" if x["same"] else "other")
    return dict(formula=False, text=t["text"], struck=bool(t["struck"]), new=bool(t.get("new")), cls=word.get("cls") if word else None,
                p=round(float(word["p"]), 4) if word and word.get("p") is not None else None)


def layout_record(records):
    """the layout reader's records of one detector row as one: a row can be a piece of another and struck in part"""
    order = ["sure", "probable", "unsure"]; struck = [r["struck"] for r in records if r.get("struck")]
    return dict(roles=sorted({r["role"] for r in records if r.get("role")}), part_of_the_row_only=any(r.get("role") and r.get("words") for r in records),
                struck="all" if "all" in struck else "part" if struck else None,
                sure=max((r.get("sure") for r in records), key=lambda x: order.index(x) if x in order else len(order)))


def cmd_rows(out):
    import score1927 as S
    from edition import machine
    import pipeline
    if os.path.exists(f"{out}/SHA256SUMS"):
        sys.exit(f"{out} is written already")
    os.makedirs(f"{out}/rows", exist_ok=True)
    cal = machine.calibration(pipeline.defaults()["calibration"]); prov = json.load(open(f"{FROZEN}/PROVENANCE.json", encoding="utf-8"))
    c = collections.Counter(); index = []
    for p, e in manifest():
        name = e["name"]; geo = boxes(name); stage = {}
        for layer, sub in (("first", "readings"), ("text_pass", "readings_text_only"), ("image_pass", "readings_corrected")):
            f = f"{R1}/{sub}/{name}.json"
            if os.path.exists(f):
                J = json.load(open(f, encoding="utf-8"))
                for l in J["lines"]: l["_heldout"] = J.get("heldout")
                stage[layer] = {l["line"]: l for l in J["lines"]}
        lf = f"{FROZEN}/lists/{name}.json"; tokens = json.load(open(lf, encoding="utf-8"))["tokens"] if os.path.exists(lf) else None
        la = json.load(open(f"{R1}/passes/layout/answers/p{p:03d}.json", encoding="utf-8")); assert la["page"] == p
        by_row = collections.defaultdict(list)
        for r in la["rows"]: by_row[r["row"]].append(r)
        lay = {i: layout_record(rs) for i, rs in by_row.items()}; lines = []; c["layout_records"] += len(la["rows"])
        for b in geo:
            i = b["line"]; rec = dict(line=i, bbox=b["bbox"], layout=lay.get(i))
            rec["first"] = stage["first"][i].get("lm_text", "") if i in stage.get("first", {}) else None
            for layer in ("text_pass", "image_pass"):
                rec[layer] = S.row_text(stage[layer][i]) if i in stage.get(layer, {}) else None
            if tokens is not None:
                row = [t for t in tokens if t["row"] == i and (t.get("pg") or name) == name]
                l = stage.get("image_pass", {}).get(i); ws = None
                if l is not None:
                    cw = l.get("corrected") or {}
                    ws = machine.words_of(l, cal) if (cw.get("words") or (not cw and l.get("nbest"))) else None
                    if ws is not None and [w["tok"] for w in ws] != S.row_text(l).split(): ws = None
                def word(t):
                    w = ws[t["k"] - 1] if ws and t.get("k") and 0 < t["k"] <= len(ws) else None
                    return w if w is not None and w["tok"] == t["text"] else None
                rec["final_ink"] = literal(row, True); rec["final"] = literal(row, False)
                rec["tokens"] = [token_record(t, word(t)) for t in row]
                c["tokens"] += len(row); c["struck"] += sum(t["struck"] for t in row); c["formulas"] += sum("$" in t["text"] for t in row)
                c["words_with_class"] += sum(1 for x in rec["tokens"] if not x["formula"] and x["cls"]); c["odd_dollar"] += sum(t["text"].count("$") % 2 for t in row)
                c["rows_with_final_text"] += bool(rec["final_ink"])
            else:
                rec["final_ink"] = rec["final"] = None; rec["tokens"] = None
            c["rows"] += 1; c["rows_first_nonblank"] += bool(rec["first"]); c["rows_layout_record"] += i in lay
            lines.append(rec)
        if tokens is not None:
            assert sum(len(l["tokens"]) for l in lines) == len(tokens), name        # every token of the list stands in a detector row of its page
        c["positions"] += 1; c["positions_final"] += tokens is not None
        st = prov.get("pages", {}).get(name) if isinstance(prov.get("pages"), dict) else None
        doc = dict(schema="gb1-rows-v1", page=f"B{p:03d}", position=p, name=name, photo=e["photo"], side=e["side"], chain="gb1 chain v2, frozen at d3de090",
                   image_size=image_size(name), geometry_sha256=geometry_sha(geo), rows=len(geo), same_sheet_as=same_sheet(p),
                   layers=[k for k in ("first", "text_pass", "image_pass", "final_ink", "final") if lines and lines[0][k] is not None],
                   page_number_read_by_layout=la.get("page_number"), reading_order_given_by_layout=bool(la.get("order")), stages=st, lines=lines)
        dump(doc, f"{out}/rows/B{p:03d}.json"); index.append(dict(page=f"B{p:03d}", name=name, rows=len(geo), layers=doc["layers"]))
    nf, fl = freeze_list_sha()
    dump(dict(schema="gb1-rows-v1", made=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), frozen_files=nf, frozen_list_sha256=fl, pages=index,
              layers={"first": "the recogniser with its language model (lm_text), all 63 positions",
                      "text_pass": "after the text pass (no image), 61 positions", "image_pass": "after the image pass, 61 positions",
                      "final_ink": "the frozen reading, every token of the row in the list's order, struck ones too, each formula one mark",
                      "final": "the same without the struck tokens",
                      "tokens": "the frozen tokens of the row: words with class and probability where the edition has one, formulas as typed, "
                                "second = same | other | null for the second formula reading",
                      "layout": "the layout reader's records of the row as one, if any: roles among apart | piece | insertion | heading, struck all | part"}), f"{out}/INDEX.json")
    n, d = sums(out)
    print({k: c[k] for k in sorted(c)}); print(f"frozen files {nf}, list {fl}"); print(f"files {n}, SHA256SUMS {d}")


def cmd_check(out):
    bad = 0; n = 0
    for ln in open(f"{out}/SHA256SUMS"):
        h, name = ln.rstrip("\n").split("  ", 1); n += 1; bad += sha(os.path.join(out, name)) != h
    print(f"{n} files, {bad} changed; list {sha(out + '/SHA256SUMS')}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    cmds = dict(locations=cmd_locations, candidates=cmd_candidates, rows=cmd_rows, check=cmd_check)
    if len(sys.argv) != 3 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]](sys.argv[2])
