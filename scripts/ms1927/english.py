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
    python scripts/ms1927/english.py publish DEST [--runs RUNS.json]
        edition/ms1927/en/ and edition/ms1927/earlier_pages/en/: one file a page, README.md, text.md, PROVENANCE.json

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
    srcs = sources()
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
        stops_more = sum(y - x for x, y in added.values())
        tot.update(pages=len(pages), accepted=len(ok), notes=notes, order=low, words=words, stops_added=stops_more, pages_with_a_stop_added=len(added)); kinds.update(bk)
        score["batches"][b] = dict(done=True, pages=len(pages), accepted=len(ok), failures=dict(bk), formula_order_low=low, translators_notes=notes, english_words=words, full_stops_added=stops_more, pages_with_a_stop_added=len(added),
                                   failed=sorted(host["sections"][n]["key"] for n in pages if res[n]))
        line = f"{b}: {len(ok)} of {len(pages)} pages pass" + (f"; failures by kind {dict(bk)}" if bk else "") + f"; {notes} translator's notes; {low} paragraphs with formulas in another order; {stops_more} full stops more than the German on {len(added)} pages"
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


NOTE = ("> **A machine translation of a machine reading.  Nobody has checked the reading against the manuscript, and nobody has checked this English.**  "
        "It translates the running text at the end of [the page file]({back}) as it stood when this file was made (sha256 `{sha}`); how far that reading can be "
        "trusted is said at the head of the page file, and every error of the reading is in the English too.  Translated by `{model}` under the edition's translation guide "
        "(`transcription/TRANSLATION_GUIDE.md`, brief `config/translate_reading.md`): word by word where English allows it, a fragment stays a fragment, "
        "nothing is supplied and nothing mended.  A program (`scripts/ms1927/english.py check`) accepted the page: every formula stands character for character as in the German, "
        "and the numbers of unread places `⟨…⟩`, unread formulas `¤`, doubtful readings `[…?]` and passages struck out on the paper `~~…~~` are the same.  "
        "`{{Tr.: …}}` is a note of the translator.")


def unstruck(text):
    prose, forms = C.protect(text)
    prose = re.sub(r"\s+([,.;:!?)”])", r"\1", re.sub(r"[ \t]+", " ", re.sub(r"~~.*?~~", " ", prose).strip()))
    return re.sub(r"\0(\d+)\0", lambda m: forms[int(m[1])], re.sub(r"⟨…⟩(?: ⟨…⟩)+", "⟨…⟩", prose))


def cmd_publish(a):
    runs = json.load(open(a.runs, encoding="utf-8")) if a.runs else {}
    cur = {s["key"]: s for s in sources()}
    done, stale, failed = {}, [], []
    for b in batches(a.dest):
        host, G, E, res = read_batch(a.dest, b)
        if E is None:
            continue
        for n, h in host["sections"].items():
            if h["kind"] != "page":
                continue
            if res[n]:
                failed.append(h["key"]); continue
            if h["key"] not in cur or cur[h["key"]]["sha"] != h["sha"]:
                stale.append(h["key"]); continue
            done[h["key"]] = dict(english=E[n], batch=b, model=(runs.get(b) or {}).get("model", a.model), **cur[h["key"]])
    for d in DIRS:
        mine = [x for x in done.values() if x["dir"] == d]
        allp = [s for s in cur.values() if s["dir"] == d]
        if not mine:
            continue
        out = os.path.join(HERE, d, "en"); os.makedirs(out, exist_ok=True)
        photos = os.path.relpath(os.path.join(HERE, "photos/PB-Vorl1927"), out)
        rows, text = [], []
        for x in allp:
            if x["key"] not in done:
                rows.append(f"| [{x['file'][1:4].lstrip('0')}](../{x['file']}) | {x['number'] if x['number'] is not None else ''} | not translated | | | |"); continue
            x = done[x["key"]]; en = x["english"].strip()
            nav = ([f"[photograph]({photos}/{x['photo']})"] if x.get("photo") else []) + [f"[the page as read, in German](../{x['file']})", "[all pages in English](README.md)"]
            body = [f"# {x['title']}: English", "", " · ".join(nav), "", NOTE.format(back=f"../{x['file']}", sha=x["sha"][:16], model=x["model"]), "", en, ""]
            open(os.path.join(out, x["file"]), "w", encoding="utf-8").write("\n".join(body))
            f = C.feats(en)
            rows.append(f"| [{x['file'][1:4].lstrip('0')}]({x['file']}) | {x['number'] if x['number'] is not None else ''} | {len(C.words(en))} | {f['gaps']} | {f['doubtful']} | {len(C.NOTE.findall(en))} |")
            text += [f"## Page {x['file'][1:4].lstrip('0')}", "", f"[page file]({x['file']})", "", unstruck(en), ""]
        n = sum(x["key"] in done for x in allp)
        head = [f"# The 1927 notebook in English: {'the earlier pages' if d.endswith('earlier_pages') else 'the pages of the frozen run'}", "",
                f"{n} of the {len(allp)} pages of [this folder](../README.md), translated from the running German text of each page file.  "
                "**A machine translation of a machine reading: nobody has checked either against the manuscript.**  What the reading is worth is measured in "
                "[the folder's README](../README.md); the English adds its own errors to those of the reading and takes none away.  It was made so that the pages can be read "
                "by someone who has no German, with every unread place, doubtful word and struck passage still marked as in the German.", "",
                "How it was made and checked: `scripts/ms1927/english.py` (packets, check, publication), `config/translate_reading.md` (the translator's brief), "
                "`PROVENANCE.json` here (models, cost, controls).  [`text.md`](text.md) has all pages in one file, struck passages left out.", "",
                "| page | no. | English words | unread places | doubtful readings | translator's notes |", "|---|---|---|---|---|---|"] + rows
        open(os.path.join(out, "README.md"), "w", encoding="utf-8").write("\n".join(head) + "\n")
        open(os.path.join(out, "text.md"), "w", encoding="utf-8").write("\n".join(
            [f"# The 1927 notebook in English, {n} pages in one file", "", "[The pages one by one](README.md) · **a machine translation of a machine reading, not checked by anyone**; passages struck out on the paper are left out here.", ""] + text))
        score = json.load(open(os.path.join(a.dest, "score.json"), encoding="utf-8")) if os.path.exists(os.path.join(a.dest, "score.json")) else {}
        prov = dict(what="English of the running German text of the page files of this folder's parent", made_by="scripts/ms1927/english.py publish",
                    chain="gb1 chain v3 reading (see the parent folder), then translation step t1: one reader a batch of pages, text only, accepted by scripts/ms1927/english_check.py",
                    brief=BRIEF, guide=GUIDE, pages={x["key"]: dict(file=x["file"], batch=x["batch"], model=x["model"], german_sha256=x["sha"]) for x in mine},
                    runs={b: r for b, r in runs.items() if any(x["batch"] == b for x in mine)},
                    controls=score.get("controls"), not_translated=sorted(s["key"] for s in allp if s["key"] not in done))
        json.dump(prov, open(os.path.join(out, "PROVENANCE.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"{d}/en: {n} of {len(allp)} pages")
    print(f"published {len(done)}; failed the check {len(failed)}; German changed since the packet {len(stale)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet"); p.add_argument("dest"); p.add_argument("--chars", type=int, default=30000); p.add_argument("--controls", default="30,53,89,118")
    p.add_argument("--gaps", type=int, default=5); p.add_argument("--seed", type=int, default=1927); p.add_argument("--only", help="page keys, comma separated (e001, p030, …)")
    p.add_argument("--batches", help="write only these batches of the plan (numbers, comma separated)"); p.set_defaults(f=cmd_packet)
    p = sub.add_parser("check"); p.add_argument("dest"); p.add_argument("--show-controls", action="store_true"); p.set_defaults(f=cmd_check)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("--runs"); p.add_argument("--model", default="claude-sonnet-5-6"); p.set_defaults(f=cmd_publish)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
