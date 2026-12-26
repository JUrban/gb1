"""Counts of the 1934 comparison (H34 in notes/NOTEBOOK.md): the frozen reading by detector row against the second
worker's first diplomatic reading.  It runs on whichever host holds both and prints counts only, never a word.

    compare_rows.py ROWS DIPLOMATIC [--adviser DIR] [--out counts.json]

ROWS        the folder written by exchange.py rows (INDEX.json, rows/B001.json ...)
DIPLOMATIC  the second worker's first diplomatic page records, one JSON per position named B001.json ..., in the
            shape their paired_adapter.py reads: page, stage "diplomatic", image_size, geometry_sha256 and
            lines [{id, rows, bbox, role, text, confidence}]

The word rules are the second worker's and are imported unchanged from --adviser (default advice/adviser/44-local-qwen):
paired_content.project / merge / edits, paired_regions.link, paired_adapter.ROLE_MAP, visible_words.retain / common.
What is added here: more than two layers of the same rows, on one common set of comparable components; the reading's
own marks (formulas agreed or doubtful, word classes) against agreement; the layout reader's record by detector row.
Every count of the two-layer kind is checked against their paired_content.compare on the same page.
"""
import argparse, collections, json, os, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [f"{HERE}/src"]

LAYERS = ("first", "text_pass", "image_pass", "final_ink", "final")
PANELS = {"all_63": frozenset(), "alice_61": frozenset({24, 42}), "outside_repeats_53": frozenset({22, 23, 24, 26, 27, 42, 46, 47, 50, 51})}
MATH_FLAGS = {"math", "nontext", "gap", "markup"}
FORMULA = "¤"


def adviser(path):
    sys.path.insert(0, path)
    import paired_content, paired_regions, paired_adapter, visible_words
    return argparse.Namespace(C=paired_content, R=paired_regions, A=paired_adapter, V=visible_words)


def bind(rows, dip, M):
    """the two records of one position as the second worker's matcher wants them; refuses pages that do not fit"""
    req = M.R.require; w, h = rows["image_size"]
    req(dip["page"] == rows["page"] and dip.get("stage") == "diplomatic", "wrong page or layer")
    req(dip["image_size"] == [w, h] and dip["geometry_sha256"] == rows["geometry_sha256"], "another image or other rows")
    ids = [l["line"] for l in rows["lines"]]; regions, content = [], {}
    for number, item in enumerate(dip["lines"], 1):
        req(type(item["id"]) is int and item["id"] == number and type(item["rows"]) is list, "disordered regions")
        req(item["role"] in M.A.ROLE_MAP, "unknown diplomatic role")
        regions.append(M.R.Region(number, tuple(item["rows"]), M.A.box(item["bbox"], w, h)))
        content[number] = M.C.Diplomatic(item["text"], M.A.ROLE_MAP[item["role"]], item["confidence"])
    return ids, regions, content


def spans(text):
    """the formulas of a diplomatic text in order, cut as paired_content.project cuts them (None: a broken span)"""
    out, math, start = [], False, 0
    for i, ch in enumerate(text):
        if ch != "$": continue
        j = i
        while j and text[j - 1] == "\\": j -= 1
        if (i - j) % 2: continue
        if math: out.append(text[start:i])
        else: start = i + 1
        math = not math
    return None if math else out


def my_formulas(tokens):
    """the formula marks of a row's tokens in order, as exchange.literal counts them: (token or None for a mark left unread, TeX)"""
    out = []
    for t in tokens:
        if t["formula"]:
            rest = t["tex"]
            for m in re.finditer(r"\$[^$]*\$", t["tex"]): out.append((t, m.group(0)))
            out += [(None, None)] * re.sub(r"\$[^$]*\$", "", rest).count(FORMULA)
        else:
            out += [(None, None)] * t["text"].count(FORMULA)
    return out


def fold(sym):
    """a symbol without its alphabet: German and script letters as the Latin letter"""
    return sym[2] if len(sym) == 3 and sym[:2] in ("FR", "SC") else sym


def word_runs(tokens, M):
    """the word runs of the tokens that are not struck, each with its token's class (None: no class in the edition)"""
    out = []
    for t in tokens:
        if t["struck"]: continue
        text = re.sub(r"\$[^$]*\$", f" {FORMULA} ", t["tex"]) if t["formula"] else t["text"]      # as exchange.literal writes the row
        for w in M.C.WORD.findall(text): out.append((w.casefold(), (None if t["formula"] else t["cls"]) or "none"))
    return out


def closer(c, key, d, n, d0, n0):
    change = d * max(1, n0) - d0 * max(1, n)
    c[key + ("_closer" if change < 0 else "_farther" if change > 0 else "_tied")] += 1


def page(rows, dip, M, layers):
    """counts of one position: dict of Counters"""
    from formulas import fnorm, dist
    C, R, V = M.C, M.R, M.V
    ids, regions, content = bind(rows, dip, M); line = {l["line"]: l for l in rows["lines"]}
    groups = R.link(ids, regions); out = collections.defaultdict(collections.Counter)
    by_row = collections.defaultdict(list)
    for g in groups:
        for k in g.rows: by_row[k] += [content[i] for i in g.regions]
    # E. the layout reader's record against the roles of the regions that take the row in.  Twice: by the whole
    # component (as registered for H34), and by the regions that name the row themselves (`_direct`; the second
    # worker's note 63-links: in a component of several rows and regions a mark on one row was credited to all)
    direct = collections.defaultdict(list); several = set()
    for r in regions:
        for k in r.rows: direct[k].append(content[r.number])
    for g in groups:
        if len(g.rows) > 1 and len(g.regions) > 1: several.update(g.rows)

    def marks(regs):
        texts = [C.project(r.text, True) for r in regs]
        return (any(r.role == "cancellation" or "cancellation" in p.flags for r, p in zip(regs, texts)),
                all(r.role in C.METADATA or not p.literal for r, p in zip(regs, texts)),
                any(r.role == "addition" or "addition" in p.flags for r, p in zip(regs, texts)), any(r.role == "heading" for r in regs))
    for k in ids:
        la = line[k]["layout"] or dict(roles=[], struck=None); e = out["layout"]
        mine = "struck_all" if la["struck"] == "all" else "struck_part" if la["struck"] else "not_struck"
        e["rows"] += 1; e[mine] += 1; e["rows_in_a_component_of_several_rows_and_regions"] += k in several
        for regs, suffix in ((by_row[k], ""), (direct[k], "_direct")):
            cancelled, no_text, added, heading = marks(regs)
            e[mine + "_cancelled_there" + suffix] += cancelled
            for role, there, name in (("apart", no_text, "no_text_there"), ("insertion", added, "addition_there"), ("heading", heading, "heading_there")):
                has = role in la["roles"]; e[(role if has else "not_" + role) + "_" + name + suffix] += there
                if not suffix:
                    e[role if has else "not_" + role] += 1
    if not layers:
        return out
    # the visible-words control pairs a component with the next one of its page
    linked = [g for g in groups if g.rows]; retained = [V.retain([content[i] for i in g.regions])[0] for g in linked]
    for gi, g in enumerate(linked):
        a = [content[i] for i in g.regions]; lines = [line[k] for k in g.rows]
        ref = C.merge([C.project(r.text, True) for r in a if r.role not in C.METADATA])
        ver = {k: C.merge([C.project(l[k], False) for l in lines]) for k in layers}
        base = set(ref.flags) | {r.role for r in a if r.role in C.EDITORIAL} | ({"nontext"} if any(r.role in C.METADATA for r in a) else set())
        common = base.union(*(ver[k].flags for k in layers))
        # B. words on the comparable components: one common set, and for each layer the set their two-layer rule gives
        for key, flags_of in (("words_common", lambda k: common), ("words_pair", lambda k: base | ver["first"].flags | ver[k].flags)):
            for k in layers:
                c = out[f"{key}:{k}"]; c["components"] += 1
                if flags_of(k):
                    c["excluded"] += 1; continue
                x = ver[k]; d, n = C.edits(ref.words, x.words), max(len(ref.words), len(x.words))
                d0, n0 = C.edits(ref.words, ver["first"].words), max(len(ref.words), len(ver["first"].words))
                c.update(eligible=1, diplomatic_words=len(ref.words), words=len(x.words), edits=d, denominator=n,
                         exact=int(bool(x.literal) and x.literal == ref.literal), word_exact=int(bool(x.words) and x.words == ref.words),
                         blank_only_here=int(not x.literal and bool(ref.literal)), blank_only_there=int(bool(x.literal) and not ref.literal))
                closer(c, "than_first", d, n, d0, n0)
        # B2. their visible words: longest common subsequence with the words they left unmarked, and the shifted control
        words = retained[gi]; other = retained[(gi + 1) % len(linked)] if len(linked) > 1 else None
        n0 = V.common(words, ver["first"].words)[0]
        for k in layers:
            c = out[f"visible:{k}"]; n, pairs = V.common(words, ver[k].words)
            c.update(components=1, retained=len(words), words=len(ver[k].words), matched=n, mandatory=len(pairs),
                     more_than_first=int(n > n0), fewer_than_first=int(n < n0))
            if other is not None:
                c.update(control_components=1, control_retained=len(other), control_matched=V.common(other, ver[k].words)[0])
        # C. the number of formulas
        if not common & MATH_FLAGS:
            for k in layers:
                c = out[f"formulas:{k}"]; m = ver[k].marks
                c.update(comparable=1, diplomatic_marks=ref.marks, marks=m, same_count=int(m == ref.marks), both_zero=int(not m and not ref.marks),
                         fewer_components=int(m < ref.marks), more_components=int(m > ref.marks), fewer=max(0, ref.marks - m), more=max(0, m - ref.marks))
            # D1. where both have the same number: formula by formula, by the mark the frozen reading gives its own
            if "final_ink" in layers and ref.marks and ver["final_ink"].marks == ref.marks:
                theirs = [s for r in a if r.role not in C.METADATA for s in (spans(r.text) or [])]
                mine = [f for l in lines for f in my_formulas(l["tokens"])]
                c = out["formula_marks"]; c["components"] += 1
                if len(theirs) != ref.marks or len(mine) != ref.marks:
                    c["components_not_paired"] += 1
                else:
                    for (t, tex), s in zip(mine, theirs):
                        if t is None:
                            c["left_unread_here"] += 1; continue
                        x, y = fnorm(tex), fnorm(s); n = len(x)
                        kind = "short" if n < 4 else {"same": "agreed", "other": "doubtful", None: "single"}[t["second"]]
                        c[kind] += 1; c[kind + "_same"] += x == y; c[kind + "_same_but_alphabet"] += [fold(v) for v in x] == [fold(v) for v in y]
                        c[kind + "_symbol_edits"] += dist(x, y); c[kind + "_symbols_longer"] += max(len(x), len(y))
        # D2. the reading's words by class: is the word also in their reading, at a place every best alignment shares
        if "final" in layers:
            runs = [w for l in lines for w in word_runs(l["tokens"], M)]; mine = tuple(w for w, _ in runs)
            for key, theirs, ok in (("classes_comparable", ref.words, not common), ("classes_visible", words, True)):
                if not ok or not theirs: continue
                hit = {j for _, j in V.common(theirs, mine)[1]}; c = out[key]
                for j, (_, cls) in enumerate(runs):
                    c[cls] += 1; c[cls + "_shared"] += j in hit
    # the two-layer counts must be the ones their own function gives on this page
    for k in layers:
        local = {i: C.Local(line[i]["first"], line[i][k], "read") for i in ids}
        theirs = C.compare(ids, regions, content, local)["all"]; c = out[f"words_pair:{k}"]
        for a_, b_ in (("eligible", "eligible"), ("strict_edits", "edits"), ("strict_denominator", "denominator"), ("first_edits", None),
                       ("closer", "than_first_closer"), ("farther", "than_first_farther"), ("strict_exact", "exact")):
            if b_ is not None and theirs[a_] != c[b_]:
                raise ValueError(f"{rows['page']} {k}: {a_} {theirs[a_]} here {c[b_]}")
    return out


def run(rows_dir, dip_dir, M):
    index = json.load(open(f"{rows_dir}/INDEX.json", encoding="utf-8")); total = {p: collections.defaultdict(collections.Counter) for p in PANELS}
    for e in index["pages"]:
        pos = int(e["page"][1:]); rows = json.load(open(f"{rows_dir}/rows/{e['page']}.json", encoding="utf-8"))
        dip = json.load(open(f"{dip_dir}/{e['page']}.json", encoding="utf-8"), object_pairs_hook=M.A.unique)
        layers = [k for k in LAYERS if k in rows["layers"]]; full = len(layers) == len(LAYERS)
        counts = page(rows, dip, M, layers if full else [])
        for name, skip in PANELS.items():
            if pos in skip: continue
            total[name]["pages"]["positions"] += 1; total[name]["pages"]["with_every_layer"] += full
            for table, c in counts.items(): total[name][table].update(c)
    return {p: {t: dict(sorted(c.items())) for t, c in sorted(tabs.items())} for p, tabs in total.items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rows"); ap.add_argument("diplomatic"); ap.add_argument("--adviser", default=f"{HERE}/advice/adviser/44-local-qwen"); ap.add_argument("--out")
    a = ap.parse_args(); result = run(a.rows, a.diplomatic, adviser(a.adviser))
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    if a.out: open(a.out, "w", encoding="utf-8").write(text)
    else: sys.stdout.write(text)
