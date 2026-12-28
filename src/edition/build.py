"""Build the page-by-page edition (HANDOFF §4): edition/pages/pNNN.md

Blocks: A source, B facsimile, C formulas, D diplomatic reading (by manuscript
line), E normalized German, F English, G evidence and confidence log.

Inputs: page manifest, line segmentation, line alignments (hand, else
automatic), expert transcription tokens, English translation files and - when
present - machine readings (data/readings/pNNN.json, see src/htr/read_pages.py).
"""
from __future__ import annotations

import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alignfmt import ROOT, block_of, load as load_align  # noqa: E402
from edition import machine  # noqa: E402
from edition.german import render  # noqa: E402
from edition.export_de import block_name  # noqa: E402

SIGNUM = "ETH-Bibliothek Zürich, Hs 973:212"
TITLE = "Paul Bernays, *Mathematische Logik*, lecture manuscript, Göttingen, winter semester 1929/30"


def align_comments(page, sub):
    path = f"{ROOT}/annotations/{sub}/p{page:03d}.txt"
    out = {}
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            body, _, c = ln.partition("#")
            body = body.strip()
            if body and c.strip():
                out[int(body.split()[0].rstrip("!"))] = c.strip()
    return out


def image_formulas(page: int):
    """annotations/formulas/pNNN.tsv: what stands on a line in ordinary notation, read from the image."""
    path = f"{ROOT}/annotations/formulas/p{page:03d}.tsv"
    out = {}
    if os.path.exists(path):
        for i, ln in enumerate(open(path, encoding="utf-8")):
            c = ln.rstrip("\n").split("\t")
            if i == 0 or len(c) < 4 or not c[0].strip().isdigit():
                continue
            out[int(c[0])] = dict(kind=c[1].strip(), content=c[2].strip(), conf=c[3].strip(), note=c[4].strip() if len(c) > 4 else "")
    return out


def page_data(page: int, manifest: dict):
    m = manifest[page]
    b = block_of(page)
    lines = json.load(open(f"{ROOT}/data/lines/p{page:03d}.json"))["lines"]
    al, src = load_align(page, "align"), "hand"
    if al is None:
        al, src = load_align(page, "align_auto"), "auto"
    comments = align_comments(page, "align" if src == "hand" else "align_auto") if al else {}
    return dict(m=m, block=b, lines=lines, al=al or {}, src=src if al else None, comments=comments)


def token_pages(block):
    """token index -> page, from the alignments of all pages of the block."""
    out = {}
    for pg in block["pages"]:
        al = load_align(pg, "align") or load_align(pg, "align_auto") or {}
        for lid, a in al.items():
            if isinstance(a["spec"], list):
                for k in a["spec"]:
                    out[k] = pg
    return out


def paragraphs_of_page(block, page):
    """Indices of the block's paragraphs that begin on `page`."""
    par = block.get("par") or [0]
    n = len(block["tokens"])
    if len(block["pages"]) == 1:
        return list(range(len(par))), par
    tp = token_pages(block)
    res, last = [], block["pages"][0]
    for i, a in enumerate(par):
        b_ = par[i + 1] if i + 1 < len(par) else n
        pg = next((tp[k] for k in range(a, b_) if k in tp), last)
        last = pg
        if pg == page:
            res.append(i)
    return res, par


_OBS = None


def image_observations(page: int):
    """Rows of notes/alignment_findings.md that concern the page:
    [("silent", [page, what]) | ("contra", [where, transcription, image])]."""
    global _OBS
    if _OBS is None:
        _OBS, sec = {}, None
        for ln in open(f"{ROOT}/notes/alignment_findings.md", encoding="utf-8"):
            if ln.startswith("## "):
                sec = "silent" if "silent" in ln else "contra" if "contradicts" in ln else None
                continue
            if not sec or not ln.startswith("| ") or ln.startswith("| page") or ln.startswith("|---"):
                continue
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            m = re.match(r"(\d+)(?:[–-](\d+))?", cells[0])
            if not m or len(cells) != (2 if sec == "silent" else 3):
                continue
            for p in range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1):
                _OBS.setdefault(p, []).append((sec, cells))
    return _OBS.get(page, [])


_INK = None
LETTER_TEST = ("single signs: two readers who saw the typed row with its letters blanked said where each sign stands; the signs were "
               "cut out and named by two judges who saw labelled examples of the hand and no formula, with hidden controls "
               "(`reports/scholar_loop.md`, stage 8e)")


def ink_checks(page: int):
    """Rows of the sections "Checked against the ink by independent readers", "Places proposed by the other
    worker, read blind" and "Letters cut out and judged blind" of notes/transcription_doubts.md
    that concern the page: [[row, transcription, reading supported by the ink, evidence]].  They are shown on
    the page next to the transcription, which itself is never changed.  In the third section the last column
    of the file says where else the place is listed; the page says instead how a single sign was tested."""
    global _INK
    if _INK is None:
        _INK, sec, letters = {}, False, False
        for ln in open(f"{ROOT}/notes/transcription_doubts.md", encoding="utf-8"):
            if ln.startswith("## "):
                letters = ln.startswith("## Letters cut out and judged blind")
                sec = letters or ln.startswith(("## Checked against the ink", "## Places proposed by the other worker, read blind"))
                continue
            if not sec or not ln.startswith("| ") or ln.startswith("| page") or ln.startswith("|---"):
                continue
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", ln.strip().strip("|"))]
            if len(cells) == 5 and cells[0].isdigit():
                _INK.setdefault(int(cells[0]), []).append(cells[1:4] + [LETTER_TEST] if letters else cells[1:])
    return _INK.get(page, [])


def line_kinds(d, imf):
    """What each segmented line is: T transcribed, U shorthand without transcription, F formula only, X not text."""
    kinds = {}
    for l in d["lines"]:
        lid = l["line"]
        a = d["al"].get(lid)
        f_ = imf.get(lid)
        if a is not None:
            kinds[lid] = "T" if isinstance(a["spec"], list) else a["spec"]
        elif f_ is not None:
            kinds[lid] = {"M": "U", "F": "F", "X": "X"}.get(f_["kind"], "U")
        else:
            kinds[lid] = "U" if not d["al"] else None
    return kinds


def build_page(page: int, manifest: dict, readings: dict | None = None, ctx: dict | None = None) -> str:
    d = page_data(page, manifest)
    m, b = d["m"], d["block"]
    toks = b["tokens"] if b else []
    L = []
    L.append(f"# Hs 973:212, p. {page}\n")
    # ---------------- A
    side = {"L": "left leaf", "R": "right leaf", "S": "single leaf", "M": "leaf of a re-shot spread"}.get(m["side"], m["side"])
    L.append("## A. Source\n")
    L.append(f"- Manuscript: {TITLE}; {SIGNUM}.")
    L.append(f"- Manuscript page: {page}.")
    L.append(f"- Photograph: `{m['photo']}` ({side})" + (f"; replaces the blurred `{m['superseded_photo']}`" if m.get("superseded_photo") else "") + ".")
    L.append(f"- Derived image: `{m['image']}` (perspective-corrected, {m['size'][0]}×{m['size'][1]} px; original photograph untouched). Crop ids: `Hs973-212_p{page:03d}_lLL_wKK` (line, word).")
    cond = []
    if m.get("sharpness", 999) < 150:
        cond.append(f"soft focus (sharpness score {m['sharpness']:.0f}; median of all pages ≈197)")
    n_x = sum(1 for a in d["al"].values() if a["spec"] == "X")
    n_u = sum(1 for a in d["al"].values() if a["spec"] in ("U", "F"))
    cond.append(f"{len(d['lines'])} segmented lines")
    if d["src"]:
        cond.append(f"line alignment: {'checked by hand' if d['src'] == 'hand' else 'automatic (about 9 in 10 words on the correct line; line breaks below are approximate)'}")
    if n_u:
        cond.append(f"{n_u} line(s) without transcription")
    L.append("- Condition and layout: " + "; ".join(cond) + ".")
    if b is None or not any(t["k"] in ("w", "m") for t in toks):
        L.append("- **No expert transcription exists for this page.**")
    elif len(b["pages"]) > 1:
        L.append(f"- The expert transcription runs pp. {b['pages'][0]}–{b['pages'][-1]} without page breaks; the division between pages follows the line alignment.")
    L.append("")
    # ---------------- B
    L.append("## B. Facsimile\n")
    L.append(f"![Hs 973:212 p. {page}](../facsimile/p{page:03d}.jpg)\n")
    L.append(f"Segmented lines with their numbers: [overlay](../facsimile/p{page:03d}_lines.jpg).\n")
    # token -> line of this page
    tok_line = {}
    for lid, a in d["al"].items():
        if isinstance(a["spec"], list):
            for k in a["spec"]:
                tok_line[k] = lid
    # ---------------- C
    L.append("## C. Formulas\n")
    forms = [(tok_line[k], k) for k in sorted(tok_line) if toks[k]["k"] == "m"]
    if forms:
        L.append("Copied from the expert transcription (LaTeX), in manuscript order; not yet re-checked symbol by symbol against the image unless noted.\n")
        L.append("| line | formula |")
        L.append("|---|---|")
        for lid, k in sorted(forms):
            L.append(f"| l{lid:02d} | `{toks[k]['t']}` |")
    else:
        L.append("No transcribed formulas on this page.")
    imf = image_formulas(page)
    extra = {lid: r for lid, r in imf.items() if r["kind"] in ("F", "M") and not isinstance((d["al"].get(lid) or {}).get("spec"), list)}
    if extra:
        L.append("")
        L.append("**Read from the image for this edition** (lines that the expert transcription does not cover; shorthand is not read here and is shown as `~`). "
                 "Confidence: H every symbol clear, M one or two symbols doubtful, L largely uncertain.\n")
        L.append("| line | content | conf. | remarks |")
        L.append("|---|---|---|---|")
        for lid in sorted(extra):
            r = extra[lid]
            L.append(f"| l{lid:02d} | `{r['content']}` | {r['conf']} | {r['note'].replace('|', '/')} |")
    # formula lines outside the transcription, as described by the reader who aligned the page
    seen = [(lid, d["comments"].get(lid, "")) for lid, a in sorted(d["al"].items())
            if a["spec"] == "F" and lid not in extra and d["comments"].get(lid, "").strip()]
    if seen:
        L.append("")
        L.append("**Formula lines that the expert transcription does not cover, as noted during line alignment** "
                 "(plain notation of the reader: `->` implication, `v` or, `&` and, `A-bar`/`Ā` negation, `~` equivalence, `(Ex)` existential quantifier; "
                 "not a symbol-by-symbol transcription).\n")
        L.append("| line | note |")
        L.append("|---|---|")
        for lid, c in seen:
            L.append(f"| l{lid:02d} | {re.sub(r'^gap:?\s*', '', c).replace('|', '/')} |")
    L.append("")
    # ---------------- D
    L.append("## D. Diplomatic reading, line by line\n")
    L.append("Wording of the expert transcription placed on the manuscript lines. "
             "`⟨…⟩` not transcribed; `[Wort?]` doubtful; `~~…~~` struck out; `[…]` editorial supplement; `_…_` underlined; `$…$` formula.\n")
    ink = ink_checks(page)
    if ink:
        L.append(f"**Read differently from the ink at {len(ink)} place{'s' if len(ink) > 1 else ''} (not applied).** Model readers who were not told "
                 "the transcription's wording read the outline itself; how each place was tested is in the last column. No human reader of "
                 "Gabelsberger has checked these yet, so the transcription below, block E and the translation are left as they are "
                 "(`notes/transcription_doubts.md`).\n")
        L += ["| line | transcription | supported by the ink | how tested |", "|---|---|---|---|"]
        L += ["| " + " | ".join(c) + " |" for c in ink]
        L.append("")
    rd = (readings or {}).get(page, {})
    ctx = ctx or {}
    mr = machine.page_report(page, line_kinds(d, imf), ctx.get("bank"), ctx.get("ridx"), ctx.get("sub", "readings"),
                             held_out=page in ctx.get("held_out", ()), en=ctx.get("en")) if ctx.get("machine") else None
    for l in d["lines"]:
        lid = l["line"]
        a = d["al"].get(lid)
        f_ = imf.get(lid)
        if f_ is not None and not (a is not None and isinstance(a["spec"], list)):
            # no transcription for this line: show what was read from the image; shorthand stays unread
            if f_["kind"] == "X":
                txt = "— (not text" + (f": {f_['content']}" if f_["content"] else "") + ")"
            else:
                txt = f_["content"].replace("~", "⟨…⟩") + f"  \n  <sub>formulas and longhand read from the image, confidence {f_['conf']}; shorthand not read</sub>"
        elif a is None:
            txt = "⟨not aligned⟩"
        elif a["spec"] == "X":
            txt = "— (not text: page number, rule or stray mark)"
        elif a["spec"] in ("U", "F"):
            txt = "⟨…⟩ " + ("formula, not transcribed" if a["spec"] == "F" else "shorthand, not transcribed")
        else:
            txt = render(toks, a["spec"])
        note = d["comments"].get(lid, "")
        if note.startswith("score/char") or note.startswith("auto:"):
            note = ""
        flag = "!" if (a and a["approx"]) else ""
        L.append(f"- **l{lid:02d}{flag}** {txt}" + (f"  \n  <sub>note: {note}</sub>" if note else ""))
        if mr and lid in mr["d"]:
            L += mr["d"][lid]
    lost = [k for k, t in enumerate(toks) if t["k"] in ("w", "m") and not t.get("ed") and k not in tok_line] if len(b["pages"] if b else []) == 1 else []
    if lost:
        L.append(f"\nTranscribed but not located on a segmented line: " + render(toks, lost))
    L.append("")
    # ---------------- E / F
    name = block_name(b["pages"]) if b else None
    en_path = f"{ROOT}/transcription/en/{name}.md" if name else None
    L.append("## E. Normalized German\n")
    if b and any(t["k"] in ("w", "m") for t in toks):
        idx, par = paragraphs_of_page(b, page)
        n = len(toks)
        de_pars = [render(toks, range(par[i], par[i + 1] if i + 1 < len(par) else n)) for i in idx]
        L.append("Expert working transcription (`PB-MathLog27-30.tex`, status 25.4.26 according to its note for the reader), unchanged except for markup.\n")
        L += [p + "\n" for p in de_pars] if de_pars else ["(no paragraph of the transcription begins on this page)\n"]
        fns = [f for f in b.get("footnotes", []) if not f["ms"]] if page == b["pages"][0] else []
        if fns:
            L.append("Footnotes of the transcriber: " + "; ".join("{Ed.: " + re.sub(r"\\ed[lr]\\?", "", f["t"]).strip() + "} (after “" + render(toks, range(max(0, f["at"] - 3), f["at"])) + "”)" for f in fns) + "\n")
        if mr and mr["e"]:
            L.append("Machine proposals for the untranscribed lines (see block G; `Wort`<sup>?</sup> a word that is right about seven times in ten, most often one the readers had no labelled outline of; `[Wort?]` doubtful, `⟨Wort?⟩` very doubtful, `¤` a formula "
                     "not read, `$…$` a formula typed by the chain's second pass, `[$…$?]` one of which a reader was unsure or which two readers typed differently):\n")
            L += mr["e"] + [""]
        L.append("## F. English translation\n")
        if en_path and os.path.exists(en_path):
            en = [p for p in re.split(r"\n\s*\n", open(en_path, encoding="utf-8").read().strip()) if p.strip()]
            L.append("Translation of block E; `{Tr.: …}` are translator's notes. Nothing is supplied for untranscribed spans.\n")
            if ink:
                L.append(f"The translation follows the transcription; at {len(ink)} place{'s' if len(ink) > 1 else ''} on this page the ink "
                         "supports another wording (table at the head of block D).\n")
            L += [en[i] + "\n" for i in idx if i < len(en)] if idx else ["(see the page on which the paragraph begins)\n"]
        else:
            L.append("(not yet translated)\n")
    else:
        L.append("No expert transcription.\n")
        if mr and mr["e"]:
            L.append("Machine proposals (see block G; `Wort`<sup>?</sup> a word that is right about seven times in ten, most often one the readers had no labelled outline of; `[Wort?]` doubtful, `⟨Wort?⟩` very doubtful, `¤` a formula not read, `$…$` a formula "
                     "typed by the chain's second pass, `[$…$?]` one of which a reader was unsure or which two readers typed differently):\n")
            L += mr["e"] + [""]
        L.append("## F. English translation\n")
        if not (mr and mr["f"]):
            L.append("None: nothing is translated without a reading.\n")
    if mr and mr["f"]:
        L.append("Machine translation of the machine proposals above. Words of class U are left out as `⟨…⟩`; "
                 "`[word?]` renders a doubtful reading. This is only as good as the proposal it translates.\n")
        later = {k: v for k, v in (mr.get("f_by") or {}).items() if k}
        if later:
            n, rest = sum(later.values()), (mr.get("f_by") or {}).get(None, 0)
            L.append(f"{n} of the {n + rest} rows with words were translated by " + ", ".join(f"`{k}`" for k in sorted(later)) + " from the rows as printed in block E, "
                     "word by word under the brief of the notebooks (`config/translate_reading.md`; a program accepted the page: every formula and mark as in the German; "
                     "`reports/gaps2930.md`)" + (f"; the other {rest} carr{'ies' if rest == 1 else 'y'} the older English" if rest else "") + ".\n")
        L += mr["f"] + [""]
    # ---------------- G
    L.append("## G. Evidence and confidence log\n")
    obs = image_observations(page)
    if obs:
        L.append("**Seen in the image during line alignment.** The lines were aligned by a reader that reads the formulas and the longhand "
                 "and compares shorthand outlines with each other, but does not read Gabelsberger; statements about shorthand words are "
                 "therefore shape comparisons, not readings (`notes/alignment_findings.md`).\n")
        for sec, c in obs:
            if sec == "silent":
                L.append(f"- not in the transcription: {c[1]}")
            else:
                where = re.sub(r"^\d+(?:[–-]\d+)?\s*", "", c[0])
                L.append(f"- {where + ': ' if where else ''}transcription {c[1]} — image: {c[2]}")
        L.append("")
    if mr and mr["g"]:
        L += mr["g"]
    elif not mr:
        L.append("Pending: machine readings for this page.\n")
    return "\n".join(L) + "\n"


def main():
    import cv2
    manifest = {m["page"]: m for m in json.load(open(f"{ROOT}/annotations/pages_manifest.json"))}
    os.makedirs(f"{ROOT}/edition/pages", exist_ok=True)
    os.makedirs(f"{ROOT}/edition/facsimile", exist_ok=True)
    argv = [x for x in sys.argv[1:] if not x.startswith("--")]
    sub = next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--readings=")), "readings")
    pages = [int(x) for x in argv] or sorted(manifest)
    ctx = {}
    if os.path.isdir(f"{ROOT}/data/{sub}"):
        from edition.lexicon import ruess_index
        from htr.data import DEV_PAGES, TEST_PAGES
        ctx = dict(machine=True, sub=sub, bank=machine.Bank(), ridx=ruess_index(), en=machine.english(),
                   held_out=set(DEV_PAGES) | set(TEST_PAGES))
    index = []
    for pg in pages:
        open(f"{ROOT}/edition/pages/p{pg:03d}.md", "w", encoding="utf-8").write(build_page(pg, manifest, ctx=ctx))
        d = page_data(pg, manifest)
        kinds = line_kinds(d, image_formulas(pg))
        cnt = {k: sum(1 for v in kinds.values() if v == k) for k in "TUFX"}
        mr = machine.page_report(pg, kinds, None, None, sub) if ctx else None
        cls = {}
        for pr in (mr["props"].values() if mr else []):
            for c, n in pr["classes"].items():
                cls[c] = cls.get(c, 0) + n
        b = d["block"]
        state = ("no expert transcription" if b is None or not any(t["k"] in ("w", "m") for t in b["tokens"])
                 else "transcribed" if not cnt["U"] and not cnt["F"] else "transcribed with gaps")
        sp = (mr or {}).get("second_pass")
        index.append(f"| [{pg}](pages/p{pg:03d}.md) | {state} | {cnt['T']} | {cnt['U']} | {cnt['F']} | {mr['n_prop'] if mr else ''} | "
                     + " ".join(f"{c} {cls[c]}" for c in "HMLU" if cls.get(c)) + " | "
                     + (f"{sp['formulas']}" + (f" ({sp['doubtful']} doubtful)" if sp["doubtful"] else "") + f" in {sp['rows']} row{'s' if sp['rows'] != 1 else ''}" if sp and sp["rows"] else "") + " |")
    if len(pages) == len(manifest):
        head = ["# Hs 973:212 — index of pages\n",
                "Lines: with transcription (T), shorthand without transcription (U), formula lines outside the transcription (F). "
                "Machine proposals exist for U lines only; their words are counted by confidence class "
                "(H ≥ 0.90, M ≥ 0.60, L ≥ 0.30, U < 0.30; see `reports/calibration.md`; a word of class M under 0.80 is printed with a raised question mark, `reports/newwords.md`).  The last column counts the formulas that the "
                "chain's second pass typed in rows without transcription, U and F alike, from the photograph (two readers; "
                "`reports/gaps2930.md`); *doubtful* are those the two readers did not type alike or the first was unsure of.\n",
                "| page | state | T | U | F | lines with a machine proposal | proposal words by class | formulas typed in rows without transcription |", "|---|---|---|---|---|---|---|---|"]
        open(f"{ROOT}/edition/index.md", "w", encoding="utf-8").write("\n".join(head + index) + "\n")
        fj = f"{ROOT}/edition/facsimile/p{pg:03d}.jpg"
        if not os.path.exists(fj):
            im = cv2.imread(f"{ROOT}/data/pages/p{pg:03d}.png")
            f = 1500 / im.shape[0]
            cv2.imwrite(fj, cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 82])
            ov = cv2.imread(f"{ROOT}/data/seg_preview/p{pg:03d}.jpg")
            if ov is not None:
                cv2.imwrite(f"{ROOT}/edition/facsimile/p{pg:03d}_lines.jpg", ov, [cv2.IMWRITE_JPEG_QUALITY, 75])
    print("pages written", len(pages))


if __name__ == "__main__":
    main()
