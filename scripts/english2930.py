#!/usr/bin/env python
"""English for the machine-read rows of the 1929/30 lecture, by the translator of the two notebooks.

    english2930.py sources OUT [--pages edition/pages]
        The rows as block E of the built pages prints them, one page a file and one row a paragraph, in the form
        scripts/ms1927/english.py reads (`english.py packet DEST --dirs OUT`): rows with at least one word; not the
        six test pages; not a row whose English the second pass made itself (annotations/gaps2930, `english`).
        The raised question mark of a word is taken off for the translator, as the older English never had it.
        OUT/rows.json keeps, for every row, the text as printed and its hash.
    english2930.py publish OUT DEST [--model M] [--table transcription/machine_rows_english.tsv]
        The pages of the checked run DEST that the program accepts (`english.py check`), row by row, into the table
        the page builder reads (src/edition/machine.py, rows_english).  A row's English is printed only as long as
        the row's German is the text that was translated (hash of the row as printed).

Controls, check and brief are those of the notebooks (config/translate_reading.md; reports/pipeline.md).
"""
import argparse, csv, glob, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts", "ms1927"))
TEST = {25, 45, 64, 85, 91, 113}
ROW = re.compile(r"^- l(\d+): (.*)$")
RAISED = re.compile(r"<sup>\?</sup>")
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()


def machine_rows(text):
    """({line: German of block E}, {line: English of block F}) of a built page: the rows printed as a list."""
    if "## E. " not in text or "## F. " not in text:
        return {}, {}
    e, rest = text.split("## E. ", 1)[1].split("## F. ", 1)
    f = rest.split("## G. ", 1)[0]
    rows = lambda block: {int(m[1]): m[2].strip() for line in block.split("\n") if (m := ROW.match(line))}
    return rows(e), rows(f)


def has_words(s):
    """A row with something to translate: a word of two letters or more outside formulas, marks and struck text."""
    return bool(re.search(r"[A-Za-zÄÖÜäöüß]{2,}", re.sub(r"\[?\$[^$]*\$ ?\??\]?|¤|<sup>\?</sup>|~~.*?~~|\{Ed\.:[^}]*\}", " ", s)))


def for_translator(s):
    return re.sub(r"[ \t]+", " ", RAISED.sub("", s)).strip()


def own_english(page, root=None):
    """Lines of a page whose English the second pass made itself."""
    p = os.path.join(root or HERE, f"annotations/gaps2930/p{page:03d}.json")
    if not os.path.exists(p):
        return set()
    return {int(l) for l, r in json.load(open(p, encoding="utf-8"))["rows"].items() if r.get("english")}


def page_rows(page, text, root=None):
    """[(line, German as printed)] of the rows of a page that go to the translator."""
    de, _ = machine_rows(text); own = own_english(page, root)
    return [(l, g) for l, g in sorted(de.items()) if l not in own and has_words(g)]


def cmd_sources(a):
    if os.path.exists(a.out):
        raise SystemExit(f"{a.out} exists; build into a new folder")
    os.makedirs(a.out); index, rows, n = [], {}, 0
    for path in sorted(glob.glob(os.path.join(HERE, a.pages, "p[0-9][0-9][0-9].md"))):
        page = int(os.path.basename(path)[1:4])
        if page in TEST:
            continue
        got = page_rows(page, open(path, encoding="utf-8").read())
        if not got:
            continue
        name = f"p{page:03d}.md"
        body = "\n\n".join(for_translator(g) for _, g in got)
        open(os.path.join(a.out, name), "w", encoding="utf-8").write(
            f"# Mathematische Logik 1929/30, page {page}: rows read by machine\n\n## Running German text\n\n"
            f"Rows of the page without transcription, one row a paragraph, in the order of the page.\n\n{body}\n")
        index.append(dict(file=name, number=page, photo=None))
        rows[f"p{page:03d}"] = dict(page=page, text_sha=sha(body), rows=[dict(line=l, german=g, sha=sha(g)[:16]) for l, g in got]); n += len(got)
    json.dump(index, open(os.path.join(a.out, "pages.json"), "w", encoding="utf-8"), indent=1)
    json.dump(rows, open(os.path.join(a.out, "rows.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(index)} pages, {n} rows, {sum(len(for_translator(r['german'])) for p in rows.values() for r in p['rows'])} characters in {a.out}")


def accepted(src, dest):
    """({(page, line): (hash of the row as printed, English)}, counts) from the batches of a checked run."""
    import english_check as C
    import english as EN
    rows = json.load(open(os.path.join(src, "rows.json"), encoding="utf-8")); out, cnt = {}, dict(pages=0, accepted=0, rows=0, not_this_source=0)
    for b in EN.batches(dest):
        host, G, E, res = EN.read_batch(dest, b)
        if E is None:
            continue
        for name, h in host["sections"].items():
            if h["kind"] != "page":
                continue
            cnt["pages"] += 1; src_page = rows.get(h["key"])
            if src_page is None or sha(G[name].strip()) != src_page["text_sha"] and h.get("sha") != src_page["text_sha"]:
                cnt["not_this_source"] += 1; continue
            if res[name]:
                continue
            pe = C.paragraphs(E[name])
            if len(pe) != len(src_page["rows"]):
                continue
            cnt["accepted"] += 1
            for r, e in zip(src_page["rows"], pe):
                out[(src_page["page"], r["line"])] = (r["sha"], re.sub(r"\s+", " ", e).strip()); cnt["rows"] += 1
    return out, cnt


def cmd_publish(a):
    out, cnt = accepted(a.src, a.dest)
    path = os.path.join(HERE, a.table); old = {}
    if os.path.exists(path):
        old = {(int(r["page"]), int(r["line"])): r for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t")}
    for (page, line), (h, e) in out.items():
        old[(page, line)] = dict(id=f"Hs973-212_p{page:03d}_l{line:02d}", page=page, line=line, german_sha=h, english=e, by=a.model)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["id", "page", "line", "german_sha", "english", "by"], delimiter="\t", lineterminator="\n"); w.writeheader()
        for k in sorted(old):
            w.writerow(old[k])
    print(f"pages in the run {cnt['pages']}, accepted {cnt['accepted']}, not of this source {cnt['not_this_source']}; rows written {cnt['rows']}; rows in the table {len(old)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("sources"); p.add_argument("out"); p.add_argument("--pages", default="edition/pages"); p.set_defaults(f=cmd_sources)
    p = sub.add_parser("publish"); p.add_argument("src"); p.add_argument("dest"); p.add_argument("--model", default="claude-sonnet-5-6")
    p.add_argument("--table", default="transcription/machine_rows_english.tsv"); p.set_defaults(f=cmd_publish)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
