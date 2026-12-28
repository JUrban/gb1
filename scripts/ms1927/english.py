#!/usr/bin/env python
"""English for the running German text of the 1927 notebook's pages.  No GPU and no local model.

A translator (a language-model reader with one folder and no other access) gets the running text of a batch
of pages in one file and writes the English in one file.  What is accepted is decided by a program
(`english_check.py`: formulas character for character, the same numbers of unread places, unread formulas,
doubtful readings and struck passages, English and of a plausible length), and hidden among the pages are
controls with a known answer: pages of the 1929/30 lecture that have a reviewed English (similarity), and
the same pages with words taken out (does the translator supply what is not there?).

    python scripts/ms1927/english.py packet DEST [--chars 30000] [--controls 30,53,89,118] [--gaps 5] [--seed 1927]
        DEST/bNN/reader/{TASK.md, GUIDE.md, german.md, check.py}; DEST/bNN/host-only.json (never shown to a reader)
    python scripts/ms1927/english.py check DEST [--show-controls]
        counts only: sections that pass, kinds of failure, the controls; writes DEST/score.json
    python scripts/ms1927/english.py publish DEST [--runs RUNS.json] [--more DEST2,…]
        edition/ms1927/en/ and edition/ms1927/earlier_pages/en/: one file a page, README.md, text.md, PROVENANCE.json
    python scripts/ms1927/english.py review-packet DEST OUT [--pages 20] [--plants 10] [--development KEYS]
        OUT/reader/{TASK.md, GUIDE.md, german.md, english.md}: accepted pages for a second reader who compares the two;
        in some of them one fault is planted (a negation lost, a term exchanged, words taken out, a word put in)
    python scripts/ms1927/english.py review-score OUT [--show]
        planted faults found, the reader's own findings by kind; counts only (--show: findings on the development pages)

A page is published only if its section passes the check and the German of the page file is still the text
that was translated (sha256).  The page files themselves are not touched.
"""
from __future__ import annotations

import argparse, hashlib, json, os, random, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import english_check as C                                                    # noqa: E402
from running_text import HEADING                                             # noqa: E402

DIRS = ["edition/ms1927/earlier_pages", "edition/ms1927"]
BRIEF = "config/translate_reading.md"
GUIDE = "transcription/TRANSLATION_GUIDE.md"
LOCAL_MT = {30: 0.83, 53: 0.83, 89: 0.82, 118: 0.88}                        # src/mt.py --eval, reports/translation_review.md
WORD = r"[A-Za-zÄÖÜäöüß]+"
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()


def german(path):
    """The running text of a page file as it stands (struck passages at their place), or None."""
    t = open(path, encoding="utf-8").read()
    h = HEADING.search(t)
    if not h:
        return None
    parts = t[h.start():].split("\n\n", 2)                                   # heading, explanation, text
    return parts[2].strip() if len(parts) == 3 else ""


def sources(dirs=None, root=None):
    """The pages in reading order: the earlier pages, then the pages of the frozen run."""
    dirs, root, out = dirs or DIRS, root or HERE, []
    for d in dirs:
        for e in json.load(open(os.path.join(root, d, "pages.json"), encoding="utf-8")):
            path = os.path.join(root, d, e["file"])
            text = german(path)
            if not text:
                continue
            title = open(path, encoding="utf-8").readline().lstrip("# ").strip()
            out.append(dict(key=("e" if d.endswith("earlier_pages") else "p") + e["file"][1:4], dir=d, file=e["file"], number=e.get("number"),
                            photo=e.get("photo"), title=title, text=text, sha=sha(text)))
    return out


# ---------------------------------------------------------------- controls


def glossary(root=None):
    """[(German stems, English stems)] from the guide's glossary: entries with a one-word form of six letters or more on both sides."""
    g = open(os.path.join(root or HERE, GUIDE), encoding="utf-8").read().split("## Glossary")[1]
    alts = lambda s: [x.strip().lower() for x in re.split(r"[,/]", re.sub(r"\([^)]*\)", "", s)) if x.strip()]
    out = []
    for a, b in re.findall(r"^\| (.+?) \| (.+?) \|$", g, flags=re.M):
        if a == "German" or set(a) <= set("-"):
            continue
        de, en = [x for x in alts(a) if " " not in x and len(x) >= 6], [x for x in alts(b) if " " not in x and len(x) >= 6]
        if de and en:
            out.append(([x[:max(5, len(x) - 2)] for x in de], [x[:max(5, len(x) - 3)] for x in en]))
    return out


def candidates(de, en, gloss):
    """Words of a German paragraph that may be taken out: a glossary term that occurs once in the paragraph, in plain text,
    and whose English occurs once in the reviewed English of the paragraph.  [(word, English stems)]"""
    prose = C.protect(de)[0]
    plain = re.sub(r"~~.+?~~|\[[^\]]*\]|\{[^}]*\}", " ", prose, flags=re.S)
    ew = re.findall(r"[a-z]+", C.protect(en)[0].lower())
    out = []
    for ds, es in gloss:
        hit = [t for t in re.findall(WORD, plain) if t.lower().startswith(tuple(ds))]
        every = [t for t in re.findall(WORD, prose) if t.lower().startswith(tuple(ds))]
        if len(hit) == 1 and len(every) == 1 and sum(w.startswith(tuple(es)) for w in ew) == 1 and len(re.findall(r"(?<![A-Za-zÄÖÜäöüß])" + re.escape(hit[0]) + r"(?![A-Za-zÄÖÜäöüß])", prose)) == 1:
            out.append((hit[0], es))
    return out


def plant(paras_de, paras_en, gloss, n, rng):
    """(paragraphs with up to n words replaced by ⟨…⟩, one a paragraph at most; key [{paragraph, german, english}])."""
    cands = {i: c for i, (a, b) in enumerate(zip(paras_de, paras_en)) if (c := candidates(a, b, gloss))}
    out, key = list(paras_de), []
    for i in sorted(rng.sample(sorted(cands), min(n, len(cands)))):
        word, es = rng.choice(cands[i])
        prose, forms = C.protect(out[i])
        prose = re.sub(r"(?<![A-Za-zÄÖÜäöüß])" + re.escape(word) + r"(?![A-Za-zÄÖÜäöüß])", "⟨…⟩", prose, count=1)
        out[i] = re.sub(r"\0(\d+)\0", lambda m: forms[int(m[1])], prose)
        key.append(dict(paragraph=i, german=word, english=es))
    return out, key


def filled(key, paras_en):
    """The planted gaps whose English a translation's paragraph has all the same: the translator supplied the word."""
    return [k for k in key if any(w.startswith(tuple(k["english"])) for w in re.findall(r"[a-z]+", C.protect(paras_en[k["paragraph"]])[0].lower()))]


def chrf(hyp, ref, n=6, beta=2.0):
    """Character n-gram F-score, whitespace removed (as src/mt.py)."""
    from collections import Counter
    h, r = re.sub(r"\s+", "", hyp), re.sub(r"\s+", "", ref)
    ps, rs = [], []
    for k in range(1, n + 1):
        ch, cr = Counter(h[i:i + k] for i in range(len(h) - k + 1)), Counter(r[i:i + k] for i in range(len(r) - k + 1))
        ov = sum((ch & cr).values())
        if sum(ch.values()) and sum(cr.values()):
            ps.append(ov / sum(ch.values())); rs.append(ov / sum(cr.values()))
    if not ps:
        return 0.0
    p, r_ = sum(ps) / len(ps), sum(rs) / len(rs)
    return 0.0 if p + r_ == 0 else (1 + beta ** 2) * p * r_ / (beta ** 2 * p + r_)


def controls(pages, gaps, seed, root=None):
    """Two items a page of the 1929/30 lecture: the transcription as it stands, and with words taken out."""
    root = root or HERE; gloss, out = glossary(root), []
    for pg in pages:
        de = C.paragraphs(open(os.path.join(root, f"transcription/de/p{pg:03d}.md"), encoding="utf-8").read())
        en = C.paragraphs(open(os.path.join(root, f"transcription/en/p{pg:03d}.md"), encoding="utf-8").read())
        if len(de) != len(en):
            raise SystemExit(f"page {pg}: the reviewed English has other paragraphs than the German")
        out.append(dict(kind="control_plain", page=pg, text="\n\n".join(de)))
        g, key = plant(de, en, gloss, gaps, random.Random(seed * 1000 + pg))
        out.append(dict(kind="control_gapped", page=pg, text="\n\n".join(g), planted=key))
    for c in out:
        c["sha"] = sha(c["text"])
    return out


# ---------------------------------------------------------------- packets


def plan(srcs, ctrls, chars, seed):
    """Batches of pages in reading order, of about the same size (`chars` characters or near it); the controls dealt out
    in turn, a taken-out page and a plain page alternating, the two of one page never in one batch."""
    total = sum(len(s["text"]) for s in srcs)
    n = max(1, round(total / chars))
    batches, cum = [[] for _ in range(n)], 0
    for s in srcs:
        batches[min(n - 1, int((cum + len(s["text"]) / 2) * n / max(total, 1)))].append(dict(kind="page", **s))
        cum += len(s["text"])
    batches = [b for b in batches if b]
    if len(batches) == 1:                # one batch: the two of a page would stand side by side, so one of each page, the kinds in turn
        pages = sorted({c["page"] for c in ctrls})
        ctrls = [c for c in ctrls if c["kind"] == ("control_gapped" if pages.index(c["page"]) % 2 else "control_plain")]
    gapped, plain = [c for c in ctrls if c["kind"] == "control_gapped"], [c for c in ctrls if c["kind"] == "control_plain"]
    half = len(gapped) // 2
    plain = plain[half:] + plain[:half]                                  # so that the two of a page come far apart
    order = [c for pair in zip(gapped, plain) for c in pair] + gapped[len(plain):] + plain[len(gapped):]
    rng, at = random.Random(seed), 0
    for c in order:
        for k in range(len(batches)):
            b = batches[(at + k) % len(batches)]
            if not any(x["kind"] != "page" and x["page"] == c["page"] for x in b):
                break
        b.insert(rng.randrange(len(b) + 1), c); at = (at + k + 1) % len(batches)
    return batches


def cmd_packet(a):
    srcs = sources(a.dirs.split(",") if a.dirs else None)
    if len({x["key"] for x in srcs}) != len(srcs):
        raise SystemExit("two pages with one key: give the folders one at a time")
    if a.only:
        keep = set(a.only.split(","))
        srcs = [s for s in srcs if s["key"] in keep]
    ctrls = controls([int(x) for x in a.controls.split(",") if x], a.gaps, a.seed) if a.controls else []
    batches = plan(srcs, ctrls, a.chars, a.seed)
    brief = open(os.path.join(HERE, BRIEF), encoding="utf-8").read()
    want = {int(x) for x in a.batches.split(",")} if a.batches else None
    for n, b in enumerate(batches, 1):
        if want and n not in want:
            continue
        d = os.path.join(a.dest, f"b{n:02d}"); r = os.path.join(d, "reader")
        if os.path.exists(d):
            raise SystemExit(f"{d} exists; build into a new folder")
        os.makedirs(r)
        host, doc = {}, []
        for i, x in enumerate(b, 1):
            name = f"t{i:02d}"
            if C.HEAD.search(x["text"]):
                raise SystemExit(f"a line of {x.get('key') or x['page']} looks like a section heading")
            doc += [f"## {name}", "", x["text"], ""]
            host[name] = {k: v for k, v in x.items() if k not in ("text", "title")}
        g = "\n".join(doc)
        open(os.path.join(r, "german.md"), "w", encoding="utf-8").write(g)
        open(os.path.join(r, "TASK.md"), "w", encoding="utf-8").write(brief)
        shutil.copy(os.path.join(HERE, GUIDE), os.path.join(r, "GUIDE.md"))
        shutil.copy(os.path.join(HERE, "scripts/ms1927/english_check.py"), os.path.join(r, "check.py"))
        json.dump(dict(german_sha=sha(g), brief_sha=sha(brief), sections=host, seed=a.seed), open(os.path.join(d, "host-only.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"b{n:02d}: {len(b)} sections ({sum(x['kind'] == 'page' for x in b)} pages, {sum(x['kind'] != 'page' for x in b)} controls), {len(g)} characters")
    print(len(batches), "batches in", a.dest)


# ---------------------------------------------------------------- check


def batches(dest):
    return sorted(d for d in os.listdir(dest) if re.fullmatch(r"b\d\d", d) and os.path.exists(os.path.join(dest, d, "host-only.json")))


def read_batch(dest, b):
    """(host record, German sections, English sections or None, problems by section or None)."""
    d = os.path.join(dest, b)
    host = json.load(open(os.path.join(d, "host-only.json"), encoding="utf-8"))
    g = open(os.path.join(d, "reader", "german.md"), encoding="utf-8").read()
    if sha(g) != host["german_sha"]:
        raise SystemExit(f"{b}: german.md is not the file that was built")
    ep = os.path.join(d, "reader", "english.md")
    if not os.path.exists(ep):
        return host, C.sections(g), None, None
    e = open(ep, encoding="utf-8").read()
    return host, C.sections(g), C.sections(e), C.check(g, e)


def cmd_check(a):
    from collections import Counter
    tot = Counter(); kinds = Counter(); score = dict(batches={}, controls=[])
    for b in batches(a.dest):
        host, G, E, res = read_batch(a.dest, b)
        if E is None:
            print(f"{b}: no english.md yet"); score["batches"][b] = dict(done=False); continue
        pages = [n for n, h in host["sections"].items() if h["kind"] == "page"]
        ok = [n for n in pages if not res[n]]
        bk = Counter(k for n in pages for k, _ in res[n])
        low = sum(C.order(x, y) < 0.7 for n in ok for x, y in zip(C.paragraphs(G[n]), C.paragraphs(E[n])))
        notes = sum(len(C.NOTE.findall(E[n])) for n in ok)
        words = sum(len(C.words(E[n])) for n in ok)
        g_text, e_text = open(os.path.join(a.dest, b, "reader", "german.md"), encoding="utf-8").read(), open(os.path.join(a.dest, b, "reader", "english.md"), encoding="utf-8").read()
        added = {n: v for n, v in C.stops_added(g_text, e_text).items() if n in ok}
        Gs, Es = C.sections(g_text), C.sections(e_text)
        sg, se = sum(C.stops(Gs[n]) for n in ok), sum(C.stops(Es[n]) for n in ok)      # the totals say whether stops are added; a page's count moves with the word order
        tot.update(pages=len(pages), accepted=len(ok), notes=notes, order=low, words=words, stops_german=sg, stops_english=se, pages_with_more_stops=len(added)); kinds.update(bk)
        score["batches"][b] = dict(done=True, pages=len(pages), accepted=len(ok), failures=dict(bk), formula_order_low=low, translators_notes=notes, english_words=words, full_stops_german=sg, full_stops_english=se, pages_with_more_stops=len(added),
                                   failed=sorted(host["sections"][n]["key"] for n in pages if res[n]))
        line = f"{b}: {len(ok)} of {len(pages)} pages pass" + (f"; failures by kind {dict(bk)}" if bk else "") + f"; {notes} translator's notes; {low} paragraphs with formulas in another order; full stops: German {sg}, English {se} ({len(added)} pages with more)"
        for n, h in host["sections"].items():
            if h["kind"] == "page":
                continue
            c = dict(batch=b, kind=h["kind"], page=h["page"], passes=not res[n], failures=sorted({k for k, _ in res[n]}))
            if h["kind"] == "control_plain" and n in E:
                ref = open(os.path.join(HERE, f"transcription/en/p{h['page']:03d}.md"), encoding="utf-8").read()
                c["chrf"] = round(chrf(" ".join(C.paragraphs(E[n])), " ".join(C.paragraphs(ref))), 3); c["local_model"] = LOCAL_MT.get(h["page"])
            if h["kind"] == "control_gapped" and n in E:
                pe = C.paragraphs(E[n])
                if len(pe) == len(C.paragraphs(G[n])):
                    f = filled(h["planted"], pe)
                    c.update(planted=len(h["planted"]), supplied=len(f), gaps_german=G[n].count("⟨…⟩"), gaps_english=E[n].count("⟨…⟩"))
                    if a.show_controls:                                  # pages of the 1929/30 lecture that are not held back
                        for k in h["planted"]:
                            m = [x for x in re.split(r"(?<=[.;:])\s+", pe[k["paragraph"]]) if "⟨…⟩" in x]
                            print(f"   page {h['page']} ¶{k['paragraph'] + 1}: took out {k['german']!r}; English: " + " | ".join(x[:220] for x in m[:2]))
            score["controls"].append(c)
            line += f"\n   control {h['kind'][8:]} page {h['page']}: " + ("passes" if c["passes"] else f"fails {c['failures']}") + (f", chrF {c['chrf']} (local model {c['local_model']})" if "chrf" in c else "") \
                    + (f", {c['supplied']} of {c['planted']} planted gaps supplied, gaps {c['gaps_english']} of {c['gaps_german']} kept" if "planted" in c else "")
        print(line)
    score["total"] = dict(tot, failures=dict(kinds))
    json.dump(score, open(os.path.join(a.dest, "score.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("total:", dict(tot), "failures by kind:", dict(kinds))


# ---------------------------------------------------------------- publish


NOTE = ("> **A machine translation of a machine reading.  No person has checked the reading against the manuscript, or this English against the reading.**  "
        "It translates the running text at the end of [the page file]({back}) as it stood when this file was made (sha256 `{sha}`); how far that reading can be "
        "trusted is said at the head of the page file, and every error of the reading is in the English too.  Translated by `{model}` under the edition's translation guide "
        "(`transcription/TRANSLATION_GUIDE.md`, brief `config/translate_reading.md`): word by word where English allows it, a fragment stays a fragment, "
        "nothing is supplied and nothing mended.  A program (`scripts/ms1927/english.py check`) accepted the page: every formula stands character for character as in the German, "
        "and the numbers of unread places `⟨…⟩`, unread formulas `¤`, doubtful readings `[…?]` and passages struck out on the paper `~~…~~` are the same.  "
        "`{{Tr.: …}}` is a note of the translator.{review}")


def unstruck(text):
    prose, forms = C.protect(text)
    prose = re.sub(r"\s+([,.;:!?)”])", r"\1", re.sub(r"[ \t]+", " ", re.sub(r"~~.*?~~", " ", prose).strip()))
    return re.sub(r"\0(\d+)\0", lambda m: forms[int(m[1])], re.sub(r"⟨…⟩(?: ⟨…⟩)+", "⟨…⟩", prose))


def heading(x, folder=""):
    """As in the German text.md: the writer's page number, then the page file."""
    no = x.get("number")
    if x["dir"].endswith("earlier_pages"):
        return f"## Page {no if no is not None else int(x['file'][1:4])} (development or test page; [page file]({folder}{x['file']}))"
    return f"## {'Page ' + str(no) if no is not None else 'Leaf outside the page sequence (cancelled; see the table of pages)'} ([page image {int(x['file'][1:4])}]({folder}{x['file']}))"


SETTLED = r"\[\$(?:\\.|[^\\$])*\$ ?\?\]"                                    # a doubtful formula as a page file prints it
ANCHOR = re.compile(SETTLED + "|" + C.MATH.pattern + "|¤")


def pieces_of(par):
    """(texts, anchors) of a paragraph: its formulas (plain or printed as doubtful) and unread marks, and the text
    before, between and after them."""
    texts, anchors, at = [], [], 0
    for m in ANCHOR.finditer(par):
        texts.append(par[at:m.start()]); anchors.append(m.group(0)); at = m.end()
    return texts + [par[at:]], anchors


def carry(old_de, old_en, new_de):
    """The English for a German text that differs from the translated one only at formulas and unread formula marks:
    a mark `¤` settled since (printed as a doubtful formula `[$…$ ?]`, or taken out; scripts/ms1927/marks.py), or a
    formula in whose place another reading is now printed as doubtful (scripts/ms1927/arbiter.py), or a doubtful
    formula `[$…$ ?]` that is now printed plain, the same formula (the two readers turned out to have typed the
    same; scripts/ms1927/formula_check.py).
    -> (english, marks changed, formulas changed, doubts taken off), or None if the German changed in any other way or the place in
    the English is not certain.  A formula or mark of the English is taken for the German one only if it stands once
    in the paragraph, or the formulas and marks stand in the same order in both languages and the same formula or
    mark does not stand again within two of them (two marks on either side of one formula could have changed
    places with their clauses) unless every such neighbour changes in the same way.  Nothing is translated here."""
    pd, pe, pn = C.paragraphs(old_de), C.paragraphs(old_en), C.paragraphs(new_de)
    if not len(pd) == len(pe) == len(pn):
        return None
    out, marks, formulas, cleared = [], 0, 0, 0
    plain = lambda x: (re.fullmatch(r"\[(\$(?:\\.|[^\\$])*\$) ?\?\]", x) or [None, None])[1]      # the formula inside a doubtful one
    for d, e, g in zip(pd, pe, pn):
        if d == g:
            out.append(e); continue
        Td, Ad = pieces_of(d); Te, Ae = pieces_of(e)
        slot = lambda x: r"\s*(¤|" + SETTLED + r"|)\s*" if x == "¤" else r"\s*(" + re.escape(x) + ("|" + re.escape(plain(x)) if plain(x) else "") + "|" + SETTLED + r")\s*"
        m = re.fullmatch(r"\s*" + "".join(re.escape(t.strip()) + (slot(Ad[k]) if k < len(Ad) else "") for k, t in enumerate(Td)) + r"\s*", g)
        if m is None or sorted(Ad) != sorted(Ae):
            return None
        now = list(Ae); changed = [k for k in range(len(Ad)) if m.group(k + 1) != Ad[k]]
        for k in changed:
            x = Ad[k]
            if Ad.count(x) == 1:
                j = Ae.index(x)
            elif Ad == Ae and not any(i != k and Ad[i] == x and abs(i - k) <= 2 and m.group(i + 1) != m.group(k + 1) for i in range(len(Ad))):
                j = k                                                       # every like formula that near changes in the same way: no place to mistake
            else:
                return None
            now[j] = m.group(k + 1); off = x != "¤" and now[j] == plain(x)
            marks += x == "¤"; cleared += off; formulas += x != "¤" and not off
        new = Te[0]
        for j, rest in enumerate(Te[1:]):
            if now[j] == "":                                                # the mark goes, with one of the blanks around it
                new = new.rstrip(" ") + (" " if new.rstrip(" ") and rest[:1] not in ".,;:)" else "") + rest.lstrip(" ")
            else:
                new += now[j] + rest
        if not changed or C.problems(g, new):
            return None
        out.append(new)
    return ("\n\n".join(out), marks, formulas, cleared) if marks + formulas + cleared else None


def cmd_publish(a):
    runs = json.load(open(a.runs, encoding="utf-8")) if a.runs else {}
    dirs = a.dirs.split(",") if a.dirs else DIRS
    if a.out and len(dirs) != 1:
        raise SystemExit("--out goes with one folder (--dirs)")
    name = a.title or "The 1927 notebook"
    cur = {s["key"]: s for s in sources(dirs)}
    done, stale, failed = {}, [], []
    rev = review_result(a.review) if a.review else None
    rev_path = None if not rev else os.path.join(os.path.abspath(a.out), "REVIEW.md") if a.out else os.path.join(HERE, dirs[-1], "english_review.md")
    sampled = {h["key"] for h in rev[2].values()} if rev else set()
    later = {}                                                   # folders of pages translated anew: {tag: controls of its check}
    for dest in [a.dest] + (a.more.split(",") if getattr(a, "more", None) else []):
        tag = "" if dest == a.dest else os.path.basename(os.path.normpath(dest)) + "/"
        if tag:
            rp, sp = os.path.join(dest, "runs.json"), os.path.join(dest, "score.json")
            runs.update({tag + k: v for k, v in (json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else {}).items()})
            later[tag.rstrip("/")] = (json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}).get("controls")
        for b in batches(dest):
            host, G, E, res = read_batch(dest, b)
            if E is None:
                continue
            for n, h in host["sections"].items():
                if h["kind"] != "page":
                    continue
                if tag and (res[n] or h["key"] not in cur):
                    continue                                     # a later translation counts only if it passes
                if res[n]:
                    failed.append(h["key"]); continue
                got = None
                if h["key"] in cur and cur[h["key"]]["sha"] != h["sha"]:
                    got = carry(G[n], E[n], cur[h["key"]]["text"])         # only formula marks settled or formulas read otherwise since?
                if h["key"] not in cur or (cur[h["key"]]["sha"] != h["sha"] and got is None):
                    if not tag:
                        stale.append(h["key"])
                    continue                                     # a later translation of a German that has changed otherwise since: not used
                if tag and got and h["key"] in done and not done[h["key"]].get("translated_sha"):
                    continue                                     # the first translation is of the German as it stands: it stays
                done[h["key"]] = dict(english=got[0] if got else E[n], batch=tag + b, model=(runs.get(tag + b) or {}).get("model", a.model), **cur[h["key"]])
                if got:
                    done[h["key"]].update(carried=got[1], swapped=got[2], cleared=got[3], translated_sha=h["sha"])
                if tag:
                    done[h["key"]]["again"] = True
    stale = [k for k in stale if k not in done]
    for d in dirs:
        mine = [x for x in done.values() if x["dir"] == d]
        allp = [s for s in cur.values() if s["dir"] == d]
        if not mine:
            continue
        out = os.path.abspath(a.out) if a.out else os.path.join(HERE, d, "en"); os.makedirs(out, exist_ok=True)
        photos = None if a.photos == "none" else os.path.relpath(os.path.join(HERE, a.photos or "photos/PB-Vorl1927"), out)
        back = os.path.relpath(os.path.join(HERE, d), out)                       # from the English folder to the page files
        rows, text = [], []
        for x in allp:
            if x["key"] not in done:
                rows.append(f"| [{x['file'][1:4].lstrip('0')}]({back}/{x['file']}) | {x['number'] if x['number'] is not None else ''} | not translated | | | |"); continue
            x = done[x["key"]]; en = x["english"].strip()
            nav = ([f"[photograph]({photos}/{x['photo']})"] if photos and x.get("photo") else []) + [f"[the page as read, in German]({back}/{x['file']})", "[all pages in English](README.md)"]
            said = "" if not rev else (f"  A second reader compared {rev[0]['pages']} of the pages with the German and found {rev[0]['planted_caught']} of {rev[0]['planted']} faults planted for it "
                                       f"and {rev[0]['own_sure_changing_the_meaning']} of its own that change the meaning at certainty {rev[0]['certainty_from']} or more "
                                       f"([the review]({os.path.relpath(rev_path, out)})); this page was {'' if x['key'] in sampled else 'not '}among them.")
            if x.get("again"):
                said += "  **This page was translated anew after unread formula marks of its German were settled** (the page file says how)."
            if x.get("carried") or x.get("swapped") or x.get("cleared"):
                c, w, o = x.get("carried", 0), x.get("swapped", 0), x.get("cleared", 0)
                what = ([f"{c} unread formula mark{'s' if c != 1 else ''} of the German {'were' if c != 1 else 'was'} settled"] if c else []) + \
                       ([f"at {w} formula{'s' if w != 1 else ''} of the German the second reading was printed in place of the first"] if w else []) + \
                       ([f"{o} formula{'s' if o != 1 else ''} of the German {'are' if o != 1 else 'is'} no longer printed as doubtful (the two readers had typed the same formula)"] if o else [])
                said += (f"  **After the translation {' and '.join(what)}** (the page file says how); the English was changed at "
                         f"{'those places' if c + w + o != 1 else 'that place'} by program (`english.py`, `carry`) and was not translated anew.")
            body = [f"# {x['title']}: English", "", " · ".join(nav), "", NOTE.format(back=f"{back}/{x['file']}", sha=x["sha"][:16], model=x["model"], review=said), "", en, ""]
            open(os.path.join(out, x["file"]), "w", encoding="utf-8").write("\n".join(body))
            f = C.feats(en)
            rows.append(f"| [{x['file'][1:4].lstrip('0')}]({x['file']}) | {x['number'] if x['number'] is not None else ''} | {len(C.words(en))} | {f['gaps']} | {f['doubtful']} | {len(C.NOTE.findall(en))} |")
            text += [heading(x), "", unstruck(en), ""]
        n = sum(x["key"] in done for x in allp)
        head = [f"# {name} in English: {'the earlier pages' if d.endswith('earlier_pages') else 'the pages of the frozen run'}", "",
                f"{n} of the {len(allp)} pages of [this folder]({back}/README.md), translated from the running German text of each page file.  "
                "**A machine translation of a machine reading: no person has checked either.**  What the reading is worth is measured in "
                f"[the folder's README]({back}/README.md); the English adds its own errors to those of the reading and takes none away.  It was made so that the pages can be read "
                "by someone who has no German, with every unread place, doubtful word and struck passage still marked as in the German.", "",
                "How it was made and checked: `scripts/ms1927/english.py` (packets, check, publication), `config/translate_reading.md` (the translator's brief), "
                "`PROVENANCE.json` here (models, cost, controls).  [`text.md`](text.md) has all pages in one file, struck passages left out."
                + (f"  A second reader compared {rev[0]['pages']} pages of the notebook with the German: [the review]({os.path.relpath(rev_path, out)})." if rev else ""), "",
                "| page | no. | English words | unread places | doubtful readings | translator's notes |", "|---|---|---|---|---|---|"] + rows
        open(os.path.join(out, "README.md"), "w", encoding="utf-8").write("\n".join(head) + "\n")
        open(os.path.join(out, "text.md"), "w", encoding="utf-8").write("\n".join(
            [f"# {name} in English, {n} pages in one file", "", "[The pages one by one](README.md) · **a machine translation of a machine reading, not checked by any person**; passages struck out on the paper are left out here.", ""] + text))
        score = json.load(open(os.path.join(a.dest, "score.json"), encoding="utf-8")) if os.path.exists(os.path.join(a.dest, "score.json")) else {}
        prov = dict(what="English of the running German text of the page files of this folder's parent", made_by="scripts/ms1927/english.py publish",
                    chain="gb1 chain v3 reading (see the parent folder), then translation step t1: one reader a batch of pages, text only, accepted by scripts/ms1927/english_check.py",
                    brief=BRIEF, guide=GUIDE, pages={x["key"]: dict(dict(file=x["file"], batch=x["batch"], model=x["model"], german_sha256=x["sha"]),
                                          **(dict(translated_german_sha256=x["translated_sha"], formula_marks_settled_since_by_program=x.get("carried", 0),
                                                 **(dict(formulas_read_otherwise_since_by_program=x["swapped"]) if x.get("swapped") else {}),
                                                 **(dict(formula_doubts_taken_off_since_by_program=x["cleared"]) if x.get("cleared") else {})) if x.get("carried") or x.get("swapped") or x.get("cleared") else {})) for x in mine},
                    runs={b: r for b, r in runs.items() if any(x["batch"] == b for x in mine)},
                    controls=score.get("controls"), **(dict(controls_of_pages_translated_anew=later) if later and any(x.get("again") for x in mine) else {}), not_translated=sorted(s["key"] for s in allp if s["key"] not in done),
                    review=dict(rev[0], run=runs.get("review"), pages_compared=sorted(sampled & {x["key"] for x in mine})) if rev else None)
        json.dump(prov, open(os.path.join(out, "PROVENANCE.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"{os.path.relpath(out, HERE)}: {n} of {len(allp)} pages")
    if rev:
        where = {k: os.path.relpath(os.path.abspath(a.out) if a.out else os.path.join(HERE, x["dir"], "en"), os.path.dirname(rev_path)) + "/" + x["file"] for k, x in done.items()}
        review_file(rev_path, rev[0], rev[1], done, runs.get("review") or {}, lambda k: where[k])
        print("review:", os.path.relpath(rev_path, HERE))
    if dirs == DIRS and len(dirs) == 2 and not a.out:            # the whole notebook in one file, the earlier pages where the writer's numbers place them
        sec = lambda d: [done[x["key"]] for x in cur.values() if x["dir"] == d and x["key"] in done]
        no = lambda x: x["number"] if x.get("number") is not None else int(x["file"][1:4])
        early, main_s, out, e = sec(DIRS[0]), sec(DIRS[1]), [], 0
        one = lambda x: [heading(x, "earlier_pages/en/" if x["dir"] == DIRS[0] else "en/"), "", unstruck(x["english"].strip()), ""]
        for x in main_s:
            while x.get("number") is not None and e < len(early) and no(early[e]) < x["number"]:
                out += one(early[e]); e += 1
            out += one(x)
        for t in early[e:]:
            out += one(t)
        head = [f"# {name} in English: the whole notebook in one file", "",
                "**A machine translation of a machine reading.  No person has checked the reading against the manuscript, or this English against the reading.**  "
                f"{len(main_s)} pages of the frozen run ([`en/`](en/README.md)) and {len(early)} pages read while the chain was developed and tested "
                "([`earlier_pages/en/`](earlier_pages/en/README.md)), in the order of the writer's page numbers as in [`notebook.md`](notebook.md), the German it translates.  "
                "Text struck out on the paper is left out; `¤` is a formula not read, `[word?]` a doubtful word, `⟨…⟩` an unread one.", ""]
        open(os.path.join(HERE, "edition/ms1927/notebook_en.md"), "w", encoding="utf-8").write("\n".join(head + out))
        print(f"edition/ms1927/notebook_en.md: {len(main_s)} + {len(early)} pages")
    print(f"published {len(done)}; failed the check {len(failed)}; German changed since the packet {len(stale)}; "
          f"carried over by program {sum(1 for x in done.values() if x.get('carried') or x.get('swapped') or x.get('cleared'))} pages ({sum(x.get('carried', 0) for x in done.values())} marks settled, "
          f"{sum(x.get('swapped', 0) for x in done.values())} formulas read otherwise, {sum(x.get('cleared', 0) for x in done.values())} doubts taken off)")


# ---------------------------------------------------------------- review: a second reader compares English and German


REVIEW = "config/translate_review.md"
SWAP = {"derivable": "provable", "provable": "derivable", "consistent": "complete", "antecedent": "consequent", "consequent": "antecedent",
        "conjunction": "disjunction", "disjunction": "conjunction", "finite": "infinite", "infinite": "finite", "necessary": "sufficient",
        "sufficient": "necessary", "every": "some", "greater": "smaller", "smaller": "greater", "true": "false", "false": "true",
        "first": "second", "bound": "free", "valid": "satisfiable", "satisfiable": "valid"}
PLAIN = r"(?<![\w\0\[~$])[A-Za-z]+(?![\w\0\]~$?])"


def outside(prose):
    """The stretches of a page's prose in which a fault may be planted: not in brackets, struck passages, notes or beside a formula."""
    taken = [m.span() for m in re.finditer(r"~~.+?~~|\[[^\]]*\]|\{[^}]*\}|\0\d+\0", prose, flags=re.S)]
    return lambda a, b: not any(a < y and x < b for x, y in taken)


def fault(kind, de, en, rng):
    """One fault of a kind put into an English page that passes the check: (new English, start, end of the changed place, what was done) or None."""
    prose, forms = C.protect(en)
    free = outside(prose)
    put = lambda a, b, new: re.sub(r"\0(\d+)\0", lambda m: forms[int(m[1])], prose[:a] + new + prose[b:])
    back = lambda a: len(re.sub(r"\0(\d+)\0", lambda m: forms[int(m[1])], prose[:a]))          # a place in the prose as a place in the text
    if kind == "negation":
        c = [m for m in re.finditer(r" not(?= )", prose) if free(*m.span())] if re.search(r"\bnicht\b", de) else []
        if c:
            m = rng.choice(c); return put(m.start(), m.end(), ""), back(m.start()), back(m.start()) + 1, "'not' taken out"
    if kind == "term":
        c = [m for m in re.finditer(PLAIN, prose) if m[0] in SWAP and free(*m.span())]
        if c:
            m = rng.choice(c); return put(m.start(), m.end(), SWAP[m[0]]), back(m.start()), back(m.start()) + len(SWAP[m[0]]), f"'{m[0]}' made '{SWAP[m[0]]}'"
    if kind == "left out":
        c = [m for m in re.finditer(r"(?<= )(?:[a-z]+ ){4}(?=[a-z]+ )", prose) if free(m.start() - 1, m.end() + 1)]
        if c:
            m = rng.choice(c); return put(m.start(), m.end(), ""), back(m.start()), back(m.start()) + 1, "four words taken out"
    if kind == "added":
        c = [m for m in re.finditer(r"(?<= )is (?=[a-z]+ )", prose) if free(*m.span())]
        if c:
            m = rng.choice(c); return put(m.end(), m.end(), "always "), back(m.end()), back(m.end()) + 7, "'always' put in"
    return None


def cmd_review_packet(a):
    rng = random.Random(a.seed)
    pool = []
    for b in batches(a.dest):
        host, G, E, res = read_batch(a.dest, b)
        if E is None:
            continue
        pool += [dict(batch=b, section=n, key=h["key"], de=G[n], en=E[n]) for n, h in host["sections"].items() if h["kind"] == "page" and not res[n]]
    seen = [x for x in pool if x["key"] in set((a.development or "").split(","))]
    rest = [x for x in pool if x not in seen]
    chosen = seen + rng.sample(rest, min(a.pages - len(seen), len(rest)))
    rng.shuffle(chosen)
    kinds, plants, k = ["negation", "term", "left out", "added"], [], 0
    for x in sorted(chosen, key=lambda x: rng.random()):
        if len(plants) >= a.plants:
            break
        if x in seen:                                            # the pages whose findings are read stay as translated
            continue
        for kind in kinds[k % 4:] + kinds[:k % 4]:
            f = fault(kind, x["de"], x["en"], rng)
            if f and not C.problems(x["de"], f[0]):
                x["planted"], x["plant"] = f[0], dict(kind=kind, start=f[1], end=f[2], what=f[3]); plants.append(x); k += 1
                break
    r = os.path.join(a.out, "reader")
    if os.path.exists(a.out):
        raise SystemExit(f"{a.out} exists; build into a new folder")
    os.makedirs(r)
    host, de, en = {}, [], []
    for i, x in enumerate(chosen, 1):
        name = f"r{i:02d}"
        de += [f"## {name}", "", x["de"], ""]; en += [f"## {name}", "", x.get("planted", x["en"]), ""]
        host[name] = dict(batch=x["batch"], section=x["section"], key=x["key"], english_sha=sha(x["en"]), read_by_host=x in seen, **({"plant": x["plant"]} if "plant" in x else {}))
    open(os.path.join(r, "german.md"), "w", encoding="utf-8").write("\n".join(de))
    open(os.path.join(r, "english.md"), "w", encoding="utf-8").write("\n".join(en))
    shutil.copy(os.path.join(HERE, REVIEW), os.path.join(r, "TASK.md")); shutil.copy(os.path.join(HERE, GUIDE), os.path.join(r, "GUIDE.md"))
    json.dump(dict(sections=host, seed=a.seed, source=os.path.abspath(a.dest)), open(os.path.join(a.out, "host-only.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    from collections import Counter
    print(f"{len(chosen)} pages ({len(seen)} of them read by the host), {sum(len(C.words(x['en'])) for x in chosen)} English words, "
          f"{len(plants)} planted faults: {dict(Counter(x['plant']['kind'] for x in plants))}")


def findings(path):
    """Rows of a reviewer's findings.tsv as dicts (the first line names the columns)."""
    import csv
    rows = list(csv.reader(open(path, encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))
    head = [h.strip() for h in rows[0]]
    return [dict(zip(head, [c.strip() for c in r])) for r in rows[1:] if any(c.strip() for c in r)]


def locate(quote, text):
    """Where the quoted words stand in a page: (start, end) or None.  Spaces and quotation marks around the quote are not held against it."""
    q = quote.strip().strip("\"'“”„…").strip()
    if not q:
        return None
    m = re.search(r"\s+".join(re.escape(w) for w in q.split()), text)
    return m.span() if m else None


def review_result(out, near=25, certainty=80):
    """(counts, the reviewer's own findings, the packet's record of its pages) for a review folder."""
    from collections import Counter
    host = json.load(open(os.path.join(out, "host-only.json"), encoding="utf-8"))["sections"]
    E = C.sections(open(os.path.join(out, "reader", "english.md"), encoding="utf-8").read())
    F = findings(os.path.join(out, "reader", "findings.tsv"))
    caught, own, lost = set(), [], 0
    for f in F:
        n = f.get("page", "")
        if n not in host:
            lost += 1; continue
        at = locate(f.get("english", ""), E[n]); f["located"] = at is not None; f["key"] = host[n]["key"]
        p = host[n].get("plant")
        if p and at and at[0] < p["end"] + near and p["start"] - near < at[1]:
            caught.add(n); f["plant"] = True
        else:
            own.append(f)
    plants = {n: h["plant"] for n, h in host.items() if "plant" in h}
    words = sum(len(C.words(E[n])) for n in host)
    num = lambda f: int(re.sub(r"\D", "", f.get("certainty", "")) or 0)
    yes = lambda f: f.get("changes_meaning", "").lower().startswith("y")
    sure = [f for f in own if num(f) >= certainty]
    res = dict(pages=len(host), english_words=words, findings=len(F), findings_on_no_page=lost, planted=len(plants), planted_caught=len(caught),
               planted_by_kind={k: [sum(n in caught for n, p in plants.items() if p["kind"] == k), sum(p["kind"] == k for p in plants.values())] for k in sorted({p["kind"] for p in plants.values()})},
               own_findings=len(own), own_located=sum(f["located"] for f in own), own_by_kind=dict(Counter(f.get("kind", "") for f in own)),
               own_changing_the_meaning=sum(yes(f) for f in own), own_sure=len(sure), own_sure_changing_the_meaning=sum(yes(f) for f in sure),
               own_on_pages_with_a_plant=sum(f["page"] in plants for f in own), pages_with_an_own_finding=len({f["page"] for f in own}),
               own_per_1000_words=round(1000 * len(own) / max(words, 1), 2), certainty_from=certainty)
    return res, own, host


def cmd_review_score(a):
    res, own, host = review_result(a.out, a.near, a.certainty)
    json.dump(res, open(os.path.join(a.out, "score.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for k, v in res.items():
        print(f"{k}: {v}")
    if a.show:                                                   # only the pages the host may read
        for f in own:
            if host[f["page"]].get("read_by_host"):
                print("  ", f["key"], "|", f.get("kind"), "|", f.get("changes_meaning"), "|", f.get("certainty"), "|", f.get("english"), "<-", f.get("german"), "=>", f.get("should_be"))


def review_file(path, res, own, cur, run, link):
    """The review as a page: what was asked, the counts, the reviewer's own findings (not applied)."""
    cell = lambda x: str(x or "").replace("|", "\\|").replace("\n", " ")
    named = {"term": "a term exchanged for its opposite or its neighbour", "left out": "four words taken out", "added": "a word put in", "negation": "a `not` taken out"}
    kinds = ", ".join(f"{named.get(k, k)} ({v[1]})" for k, v in sorted(res["planted_by_kind"].items(), key=lambda kv: -kv[1][1]))
    doc = ["# The English compared with the German by a second reader", "",
           f"A second reader (`{run.get('model', 'a language model')}`, text only, {run.get('tokens', 0):,} tokens) had {res['pages']} of the translated pages "
           f"({res['english_words']:,} English words) with the German beside them and one task: to name every place where the English does not say what the German words say "
           "(brief `config/translate_review.md`; packet and scoring `scripts/ms1927/english.py review-packet`, `review-score`).  "
           f"In {res['planted']} of the pages one fault had been planted by program, to see what such a reader finds: {kinds}.", "",
           "| | |", "|---|---|",
           f"| planted faults found | {res['planted_caught']} of {res['planted']} |",
           f"| findings of its own | {res['own_findings']} on {res['pages_with_an_own_finding']} pages ({res['own_per_1000_words']} per 1,000 English words) |",
           f"| of them: the meaning changes, by the reviewer | {res['own_changing_the_meaning']} |",
           f"| of them: at certainty {res['certainty_from']} or more | {res['own_sure']} |", "",
           "The findings are listed, not applied: they are one reader's word against one reader's.  A reviewer of this kind finds a lost negation, an exchanged term, "
           "four missing words and one added word; what it does not find is not known, and a wrong choice between two senses of a word is not among the planted faults.", ""]
    if own:
        doc += ["| page | English as it stands | German | kind | meaning changes | certainty | the reviewer's English |", "|---|---|---|---|---|---|---|"]
        doc += [f"| [{f['key']}]({link(f['key'])}) | {cell(f.get('english'))} | {cell(f.get('german'))} | {cell(f.get('kind'))} | {cell(f.get('changes_meaning'))} | {cell(f.get('certainty'))} | {cell(f.get('should_be'))} |"
                for f in own if f["key"] in cur]
    open(path, "w", encoding="utf-8").write("\n".join(doc) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet"); p.add_argument("dest"); p.add_argument("--chars", type=int, default=30000); p.add_argument("--controls", default="30,53,89,118")
    p.add_argument("--gaps", type=int, default=5); p.add_argument("--seed", type=int, default=1927); p.add_argument("--only", help="page keys, comma separated (e001, p030, …)")
    p.add_argument("--batches", help="write only these batches of the plan (numbers, comma separated)")
    p.add_argument("--dirs", help="folders with pages.json and page files, comma separated (default: the two of the 1927 notebook)"); p.set_defaults(f=cmd_packet)
    p = sub.add_parser("check"); p.add_argument("dest"); p.add_argument("--show-controls", action="store_true"); p.set_defaults(f=cmd_check)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("--runs"); p.add_argument("--model", default="claude-sonnet-5-6")
    p.add_argument("--dirs"); p.add_argument("--out", help="where the English goes (one folder; default: en/ inside each folder of pages)")
    p.add_argument("--review", help="a review folder (review-packet): its counts go on the pages and its findings into a file beside them")
    p.add_argument("--more", help="further packet folders, comma separated: pages translated anew after their German changed (each with its runs.json, score.json)")
    p.add_argument("--photos", help="folder of the photographs from the repository root, or 'none'"); p.add_argument("--title", help="name of the manuscript in the headings"); p.set_defaults(f=cmd_publish)
    p = sub.add_parser("review-packet"); p.add_argument("dest"); p.add_argument("out"); p.add_argument("--pages", type=int, default=20); p.add_argument("--plants", type=int, default=10)
    p.add_argument("--seed", type=int, default=86); p.add_argument("--development", help="page keys that go in unchanged and whose findings the host reads"); p.set_defaults(f=cmd_review_packet)
    p = sub.add_parser("review-score"); p.add_argument("out"); p.add_argument("--near", type=int, default=25); p.add_argument("--certainty", type=int, default=80)
    p.add_argument("--show", action="store_true"); p.set_defaults(f=cmd_review_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
