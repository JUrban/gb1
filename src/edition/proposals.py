"""transcription/machine_readings.tsv: machine proposals for every line without expert transcription.

One row per manuscript line of kind U (shorthand, not transcribed), including the lines
of pages for which no transcription exists.  Columns:

  id            Hs973-212_pNNN_lLL
  page, line
  proposal      German with the edition's markup: plain = class H or M, [Wort?] = L, ⟨Wort?⟩ = U, ¤ = formula
  classes       number of words per confidence class
  mean_p        mean calibrated probability of the words
  alternatives  for every word below class H: probability and competing readings
  english       machine translation of the proposal (words of class U left out as ⟨…⟩); empty until --translate is run

  python src/edition/proposals.py [--readings readings] [--translate]

The English column is produced by the local translation model (src/mt.py) and checked
structurally (formula placeholders, gaps and doubt marks must survive); a line whose
translation fails the check stays empty.
"""
from __future__ import annotations

import argparse, csv, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alignfmt import ROOT  # noqa: E402
from edition import machine  # noqa: E402

COLS = ["id", "page", "line", "proposal", "classes", "mean_p", "alternatives", "english"]


def collect(sub="readings"):
    from edition.build import image_formulas, line_kinds, page_data
    manifest = {m["page"]: m for m in json.load(open(f"{ROOT}/annotations/pages_manifest.json"))}
    rows = []
    for page in sorted(manifest):
        got = machine.load_page(page, sub)
        if got is None:
            continue
        lines, _ = got
        d = page_data(page, manifest)
        kinds = line_kinds(d, image_formulas(page))
        for lid in sorted(lines):
            if kinds.get(lid) != "U":
                continue
            pr = machine.proposal(lines[lid], page=page)
            if pr is None:
                continue
            rows.append(dict(id=f"Hs973-212_p{page:03d}_l{lid:02d}", page=page, line=lid, proposal=pr["text"],
                             classes=" ".join(f"{c}:{pr['classes'].get(c, 0)}" for c in "HMLU"), mean_p=f"{pr['mean_p']:.2f}",
                             alternatives=pr["alts"], english="", _mt=pr["for_mt"]))
    return rows


def translate(rows):
    """Fill `english` for rows that contain at least one translatable word."""
    import re
    sys.path.insert(0, os.path.join(ROOT, "src"))
    from mt import Translator
    todo = [r for r in rows if re.search(r"[A-Za-zÄÖÜäöü]{2,}", r["_mt"].replace("⟨…⟩", ""))]
    tr = Translator()
    outs, flags = tr.translate_paragraphs([r["_mt"] for r in todo])
    for r, o, fl in zip(todo, outs, flags):
        r["english"] = "" if fl else o.replace("\n", " ").strip()
    return rows


def feats(t: str):
    """What a translation must preserve: formula placeholders, unread gaps, doubt marks."""
    import re
    return (t.count("¤"), t.count("⟨…⟩"), len(re.findall(r"\[[^\]\[]*\?\]", t)))


def export_for_translation(rows, path):
    """id, German as it may be translated (words of class U are already replaced by ⟨…⟩)."""
    import re
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["id", "german"])
        for r in rows:
            if re.search(r"[A-Za-zÄÖÜäöü]{2,}", r["_mt"].replace("⟨…⟩", "")):
                w.writerow([r["id"], r["_mt"]])


def import_english(rows, path):
    """Take translations from a TSV (id, english).  A translation is accepted only if the proposal
    it was made for is unchanged in structure: same number of ¤, ⟨…⟩ and [..?]."""
    en = {r["id"]: r["english"] for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t") if r.get("english")}
    ok = bad = 0
    for r in rows:
        t = en.get(r["id"])
        if t is None:
            continue
        if feats(t) == feats(r["_mt"]):
            r["english"] = t.strip(); ok += 1
        else:
            bad += 1
            print("  structure differs, not taken:", r["id"], "|", r["_mt"], "|", t)
    print(f"translations taken: {ok}; rejected: {bad}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readings", default="readings")
    ap.add_argument("--translate", action="store_true", help="translate with the local model (src/mt.py)")
    ap.add_argument("--export-mt", default=None, help="write id + German to be translated to this TSV")
    ap.add_argument("--import-english", default=None, help="TSV with id + english (checked structurally)")
    ap.add_argument("--out", default=f"{ROOT}/transcription/machine_readings.tsv")
    a = ap.parse_args()
    rows = collect(a.readings)
    if a.export_mt:
        export_for_translation(rows, a.export_mt)
    if a.translate:
        translate(rows)
    elif a.import_english:
        import_english(rows, a.import_english)
    elif os.path.exists(a.out):                     # keep translations of unchanged proposals
        old = {r["id"]: r for r in csv.DictReader(open(a.out, encoding="utf-8"), delimiter="\t")}
        for r in rows:
            o = old.get(r["id"])
            if o and o["proposal"] == r["proposal"]:
                r["english"] = o.get("english", "")
    if a.import_english and os.path.exists(a.out):  # keep earlier translations of unchanged proposals that the import does not cover
        old = {r["id"]: r for r in csv.DictReader(open(a.out, encoding="utf-8"), delimiter="\t")}
        for r in rows:
            o = old.get(r["id"])
            if not r["english"] and o and o["proposal"] == r["proposal"]:
                r["english"] = o.get("english", "")
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    c = Counter()
    for r in rows:
        for part in r["classes"].split():
            k, v = part.split(":")
            c[k] += int(v)
    print(f"{len(rows)} lines with a proposal; words by class: {dict(c)}; translated: {sum(1 for r in rows if r['english'])}")


if __name__ == "__main__":
    main()
