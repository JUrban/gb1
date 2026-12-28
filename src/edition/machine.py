"""Machine readings in the edition: proposals for untranscribed lines, evidence for transcribed ones.

Source: data/readings/pNNN.json (src/htr/read_pages.py) and the calibration of the
confidences on held-out pages (src/htr/calibrate.py -> models/lm/calibration.json).

Confidence classes (calibrated probability that the word is right):

    H >= 0.90   printed plainly
    M >= 0.60   printed plainly from 0.80, with a raised question mark below (Wort<sup>?</sup>); alternatives listed
    L >= 0.30   printed as [Wort?], alternatives listed
    U <  0.30   printed as ⟨Wort?⟩; treated as unread in the running text and never translated

A proposal is a reading of the ink by a recogniser that was trained on the expert
transcription of other lines of this manuscript.  It is never merged into the
expert transcription: block D shows it under the line, block G gives the evidence.
"""
from __future__ import annotations

import json, math, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alignfmt import ROOT, blocks  # noqa: E402
from htr.calibrate import apply_cal, conf_class, line_words, train_counts  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402

FORMULA = "¤"
PUNCT = ".,:;!?()„“"
_CACHE = {}


def calibration(path=None):
    path = path or f"{ROOT}/models/lm/calibration.json"
    if path not in _CACHE:
        _CACHE[path] = json.load(open(path)) if os.path.exists(path) else dict(method="raw", temperature=1, missing=True)
    return _CACHE[path]


def truecase():
    """lower-case form -> usual written form (German capitalises nouns; the recogniser works in lower case).
    Learnt from the expert transcription and the logic/mathematics articles, sentence-initial words ignored.

    The LLM re-ranking sees the readings through this table, so a word that only a held-out page has would
    reach it with the transcription's capital letter and its wrong rivals without one: the table leaves out
    the development and test pages (before 24 Dec 2026 it was built from all pages; pointed out by an outside
    reader).  For fold readings set TRUECASE_HELDOUT to the fold's pages (comma-separated, test pages
    included); for the edition of pages that have no transcription the choice makes no difference."""
    if "tc" in _CACHE:                  # a table set by hand (tests)
        return _CACHE["tc"]
    env = os.environ.get("TRUECASE_HELDOUT")
    held = sorted({int(x) for x in env.split(",") if x}) if env is not None else sorted(DEV_PAGES + TEST_PAGES)
    key = ("tc", tuple(held))
    if key in _CACHE:
        return _CACHE[key]
    import hashlib
    tag = "" if held == sorted(DEV_PAGES + TEST_PAGES) else "_" + hashlib.sha1(",".join(map(str, held)).encode()).hexdigest()[:8]
    f = f"{ROOT}/data/lm/truecase_held{tag}.json"
    if os.path.exists(f):
        _CACHE[key] = json.load(open(f, encoding="utf-8"))
        return _CACHE[key]
    cnt = {}

    def feed(words):
        prev_end = True
        for w in words:
            if re.fullmatch(r"[A-Za-zÄÖÜäöüß-]+", w):
                if not prev_end:
                    cnt.setdefault(w.lower().replace("ß", "ss"), Counter())[w] += 1
                prev_end = False
            else:
                prev_end = w in (".", ":", "!", "?", "„", "(") or not w.strip()
    for b in blocks():
        if not set(b["pages"]) & set(held):
            feed([t["t"] for t in b["tokens"] if t["k"] in ("w", "p")])
    p = f"{ROOT}/data/ext/dewiki/articles.jsonl"
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8"):
            feed(re.findall(r"[A-Za-zÄÖÜäöüß-]+|[^\sA-Za-zÄÖÜäöüß-]", json.loads(ln)["text"]))
    tc = {}
    for low, c in cnt.items():
        form, n = c.most_common(1)[0]
        if form != low and n >= 2:
            tc[low] = form
    json.dump(tc, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    _CACHE[key] = tc
    return tc


def cased(tok: str) -> str:
    m = re.fullmatch(r"([(„]*)(.*?)([.,:;!?)“]*)", tok)
    lead, core, trail = m.groups()
    return lead + truecase().get(core, core) + trail


def review_data(vdir=None, path=None):
    """(verdicts, review calibration) of the visual review, or ({}, None) when there is none.
    Verdicts: annotations/review/verdicts/pNNN.tsv; calibration: models/lm/review_calibration.json."""
    if "review" not in _CACHE:
        from htr.review_cal import load_verdicts
        vdir = vdir or f"{ROOT}/annotations/review/verdicts"
        path = path or f"{ROOT}/models/lm/review_calibration.json"
        _CACHE["review"] = (load_verdicts(vdir) if os.path.isdir(vdir) else {}, json.load(open(path)) if os.path.exists(path) else None)
    return _CACHE["review"]


def u_shift(rc, p):
    """Confidence of a word of an untranscribed line that no reader has compared with known
    outlines.  The calibration comes from lines the expert transcribed; the reviewed sample of
    untranscribed lines shows how far it carries over (src/htr/review_shift.py), and that
    relation is applied to the words outside the sample."""
    sh = (rc or {}).get("u_shift")
    if not sh:
        return p
    q = min(max(p, 1e-3), 1 - 1e-3)
    return float(1 / (1 + math.exp(-(sh["a"] * math.log(q / (1 - q)) + sh["b"]))))


def words_of(line, cal=None, page=None, untranscribed=False):
    """Tokens of the machine reading of a line with calibrated confidence and alternatives.
    With `page`, a visual review verdict for the token (if any) is applied to the confidence;
    with `untranscribed`, words without a verdict get the correction for untranscribed lines."""
    from htr.review_cal import apply_review, verdict_for
    if line.get("corrected"):
        return corrected_words(line, page, untranscribed)
    cal = cal or calibration()
    verdicts, rc = review_data() if page is not None else ({}, None)
    out = []
    held = line.get("_heldout")
    if held is None:
        held = DEV_PAGES + TEST_PAGES
    for k, w in enumerate(line_words(line, cal.get("temperature", 1), train_counts(held)), 1):
        p = 1.0 if w["tok"] == FORMULA or not w["tok"].strip(PUNCT) else apply_cal(cal, w)
        vg = verdict_for(verdicts, page, line["line"], k, w["tok"]) if verdicts and p < 1.0 else None
        p_machine = p
        if vg is not None and rc is not None:
            p = apply_review(rc, p, vg)
        elif untranscribed and p < 1.0:
            p = u_shift(rc, p)
        core, merged = w["tok"].strip(PUNCT), {}
        for a, q in w["alts"]:                    # alternatives that differ only in punctuation or glue a formula are not alternatives
            ac = " ".join(t.strip(PUNCT) for t in a.split() if t.strip(PUNCT) and FORMULA not in t)
            if a != "∅" and ac and ac != core:
                merged[ac] = merged.get(ac, 0.0) + q
        out.append(dict(tok=w["tok"], p=p, cls=conf_class(p), alts=sorted(merged.items(), key=lambda x: -x[1]),
                        drop=sum(q for a, q in w["alts"] if a == "∅"), support=w["support"], in_vocab=w["in_vocab"],
                        review=vg, p_machine=p_machine,
                        review_better=(verdicts.get((page, line["line"], k)) or {}).get("better", "") if vg else "",
                        review_note=(verdicts.get((page, line["line"], k)) or {}).get("note", "") if vg else ""))
    return out


MID = 0.80            # a word of class M under this probability is printed with a raised question mark
MID_MARK = "<sup>?</sup>"
KIND_CAL = f"{ROOT}/config/look_again_calibration_kind.json"


def kind_table(path=None):
    """(table, vocabulary, kind, kind_p) of scripts/newwords.py: the probability of a word after both passes by its
    category and by whether its spelling occurs in the transcription the readers' gallery was cut from (all pages
    but the test pages).  (None, ...) when the table is not there."""
    key = ("kind_table", path or KIND_CAL)
    if key not in _CACHE:
        if os.path.exists(key[1]):
            sys.path.insert(0, f"{ROOT}/scripts")
            import newwords
            _CACHE[key] = (json.load(open(key[1], encoding="utf-8")), newwords.vocabulary(without=newwords.TEST), newwords.kind, newwords.kind_p)
        else:
            _CACHE[key] = (None, None, None, None)
    return _CACHE[key]


def corrected_words(line, page=None, untranscribed=False):
    """Tokens of a line that went through the corrector (scripts/correct.py apply): the corrector's strict
    reading, each word with the probability that it is right from the corrector's own calibration on folds
    (a word kept from the recogniser by the recogniser's posterior, a changed word by the kind of change and
    the stated certainty).  Alternatives: for a kept word the recogniser's; for a changed word the recogniser's
    first reading; a conjecture from sense alone is offered as a guess and is never the reading.
    The calibration comes from transcribed rows; `untranscribed` applies the same shift as for the recogniser
    alone, which was measured for the previous chain (an assumption until a review of the new readings)."""
    _, rc = review_data() if page is not None else ({}, None)
    # Other manuscripts and transcribed rows must work without the 1929/30 vocabulary.
    kt, vocab, kind_of, kind_p = kind_table() if untranscribed else (None, None, None, None)
    out = []
    for w in line["corrected"]["words"]:
        tok = w["tok"]
        fixed = tok == FORMULA or not tok.strip(PUNCT)
        p = 1.0 if fixed else float(w["p"])
        kd = None
        if untranscribed and not fixed and kt is not None and w.get("cat") in kt["categories"]:
            # a word of the image pass's table in a row of this manuscript that has no transcription: its cell
            # category x kind (new / once / known in the gallery vocabulary).  Other readings (the 1927 and 1934
            # chains, transcribed rows) keep the probability they came with: the table was not tested there.
            kd = kind_of(tok, vocab)
            p = kind_p(kt, w["cat"], kd)
        p_machine = p
        if untranscribed and p < 1.0:
            p = u_shift(rc, p)
        core, merged = tok.strip(PUNCT), {}
        cands = list(w.get("alts") or [])
        if w.get("first"):
            cands.append([w["first"], SPOILED])
        for a, q in cands:
            ac = " ".join(t.strip(PUNCT) for t in a.split() if t.strip(PUNCT) and FORMULA not in t)
            if a != "∅" and ac and ac != core:
                merged[ac] = merged.get(ac, 0.0) + q
        out.append(dict(tok=tok, p=p, cls=conf_class(p), alts=sorted(merged.items(), key=lambda x: -x[1]),
                        drop=sum(q for a, q in (w.get("alts") or []) if a == "∅"), support=None, in_vocab=None,
                        review=None, p_machine=p_machine, review_better="", review_note="",
                        source=w["cat"], guess=w.get("guess"), kind=kd,
                        mid=bool(kd is not None and conf_class(p) == "M" and p < MID)))
    return out


def mid_marked(t):
    """The word with the raised question mark before its closing punctuation."""
    core = t.rstrip(PUNCT)
    return (core + MID_MARK + t[len(core):]) if core else t


SPOILED = 0.08        # share of the corrector's changes that replaced a right word (44 of 572 on three folds)


def markup(words) -> str:
    """German text of a proposal with the edition's markup; formulas are shown as ¤ (see block C)."""
    parts = []
    for w in words:
        t = cased(w["tok"])
        if w["tok"] == FORMULA:
            parts.append("¤")
        elif w["cls"] in ("H", "M"):
            parts.append(mid_marked(t) if w.get("mid") else t)
        elif w["cls"] == "L":
            parts.append(f"[{t}?]")
        else:
            parts.append(f"⟨{t}?⟩")
    return " ".join(parts)


def for_translation(words) -> str:
    """The proposal as it may be translated: words of class U become an unread gap."""
    parts = []
    for w in words:
        t = cased(w["tok"])
        if w["tok"] == FORMULA:
            parts.append("¤")
        elif w["cls"] in ("H", "M"):
            parts.append(t)
        elif w["cls"] == "L":
            parts.append(f"[{t}?]")
        elif not parts or parts[-1] != "⟨…⟩":
            parts.append("⟨…⟩")
    return " ".join(parts)


def nonword(tok: str) -> bool:
    """Skip punctuation and formula placeholders including '¤.' or '„¤“' in word statistics.
    Preserve the reader's markup in the running text and translation input.
    """
    return tok.strip(PUNCT) in ("", FORMULA)


def alternatives(words, max_alts=3) -> str:
    out = []
    for w in words:
        if nonword(w["tok"]) or w["cls"] == "H":
            continue
        alts = ", ".join(f"{cased(a)} {q:.2f}" for a, q in w["alts"][:max_alts])
        if w.get("guess"):                         # the corrector's conjecture from sense: not read from the signs
            alts += (", " if alts else "") + f"guess from sense: {cased(w['guess'][0])}"
        out.append(f"{cased(w['tok'])} {w['p']:.2f}" + (f" (or: {alts})" if alts else ""))
    return "; ".join(out)


def load_page(page: int, sub="readings"):
    p = f"{ROOT}/data/{sub}/p{page:03d}.json"
    if not os.path.exists(p):
        return None
    R = json.load(open(p, encoding="utf-8"))
    for l in R["lines"]:
        l["_heldout"] = R.get("heldout")          # pages the reading model has not seen (for the frequency feature)
    return {l["line"]: l for l in R["lines"]}, R.get("model", "")


def proposal(line, cal=None, page=None):
    """dict(text, for_mt, alts, classes, mean_p, n_words) for an untranscribed line, or None when
    the reading is empty or consists of formula placeholders only."""
    ws = words_of(line, cal, page, untranscribed=page is not None)
    real = [w for w in ws if not nonword(w["tok"])]
    if not real:
        return None
    return dict(text=markup(ws), for_mt=for_translation(ws), alts=alternatives(ws), words=ws,
                classes=dict(Counter(w["cls"] for w in real)), mean_p=sum(w["p"] for w in real) / len(real), n_words=len(real))


def transcription_evidence(line):
    """For a transcribed line: the words whose optical support is poor.
    Returns (n_words, n_first, [dict(word, rank, support, better)])."""
    ev = line.get("evidence") or []
    words = [e for e in ev if e.get("kind") == "word"]
    weak = []
    for e in words:
        if not e["in_vocab"]:
            continue
        if e["rank"] is not None and e["rank"] > 3 and e["support"] < 0.05:
            weak.append(dict(word=e["word"], rank=e["rank"], support=e["support"], better=[(a, q) for a, q in e["alts"][:3]]))
    return len(words), sum(1 for e in words if e.get("rank") == 1), weak


# ---------------------------------------------------------------- page report for the edition
class Bank:
    """Word crops of transcribed lines (src/htr/wordbank.py): parallel occurrences of a word."""

    def __init__(self, path=None, drop_worst=0.3):
        import numpy as np
        path = path or next((p for p in (f"{ROOT}/data/wordbank_all", f"{ROOT}/data/wordbank") if os.path.exists(f"{p}/index.jsonl")), None)
        self.by = {}
        if path is None:
            return
        recs = [json.loads(l) for l in open(f"{path}/index.jsonl", encoding="utf-8")]
        thr = float(np.quantile([r["logp_char"] for r in recs], drop_worst)) if recs else 0.0
        for r in recs:
            core = r["tok"].strip(PUNCT)
            if core and r["logp_char"] >= thr and not r.get("approx"):
                self.by.setdefault(core, []).append(r)
        for v in self.by.values():
            v.sort(key=lambda r: -r["logp_char"])

    def parallels(self, word, not_page=None, n=3):
        out, seen = [], set()
        for r in self.by.get(word.strip(PUNCT), []):
            if r["page"] == not_page or r["page"] in seen:
                continue
            out.append(r["id"]); seen.add(r["page"])
            if len(out) == n:
                break
        return out, len(self.by.get(word.strip(PUNCT), []))


def english(path=None):
    """{(page, line): English of the proposal} from transcription/machine_readings.tsv, if translated."""
    import csv
    path = path or f"{ROOT}/transcription/machine_readings.tsv"
    if not os.path.exists(path):
        return {}
    return {(int(r["page"]), int(r["line"])): r.get("english", "") for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t") if r.get("english")}


_ROWS_EN = None


def rows_english(path=None):
    """{(page, line): (hash of the row's German as printed, English, translator)} from
    transcription/machine_rows_english.tsv: a later translation of the machine-read rows as block E prints them
    (scripts/english2930.py)."""
    global _ROWS_EN
    if _ROWS_EN is None or path:
        import csv
        p = path or f"{ROOT}/transcription/machine_rows_english.tsv"
        got = {}
        if os.path.exists(p):
            got = {(int(r["page"]), int(r["line"])): (r["german_sha"], r["english"], r["by"]) for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")}
        if path:
            return got
        _ROWS_EN = got
    return _ROWS_EN


def row_english(page, lid, german, older, own=False, table=None):
    """(English of a machine-read row, its translator or None for the older route).  The later translation is used
    only while the row's German is the text that was translated (the hash of the row as printed), and never in
    place of English the second pass made for the row itself."""
    import hashlib
    got = (rows_english() if table is None else table).get((page, lid))
    if got and not own and got[0] == hashlib.sha256(german.encode("utf-8")).hexdigest()[:16]:
        return got[1], got[2]
    return older, None


def second_pass(page: int, sub: str):
    """annotations/gaps2930/pNNN.json (scripts/gaps2930.py publish): the rows without a transcription after the
    chain's second pass against the photograph (formulas typed by two readers), or None.  The file names the reading
    its words belong to; with another reading the page is built without it."""
    p = f"{ROOT}/annotations/gaps2930/p{page:03d}.json"
    if not os.path.exists(p):
        return None
    j = json.load(open(p, encoding="utf-8"))
    if j.get("words_from") != sub:
        return None
    j["rows"] = {int(k): v for k, v in j["rows"].items()}
    for v in j["rows"].values():                   # a mark glued to a quotation mark (`„¤`) was not counted when the pass was published
        v["marks_left"] = max(v.get("marks_left", 0), v["text"].count("¤"))
    for _, marks in marks_read(page):
        apply_marks(j["rows"], marks)
    return j


_MARKS = None


def marks_read(page: int, path: str | None = None):
    """annotations/gaps2930/unread_marks_blind*.json (scripts/loop_marks.py publish), one file a round: places of the
    second pass (unread formula marks, and typed items a reader of the scholar loop would change) as two readers
    without the argument typed them, with what is printed at each.  -> [(the file without its marks, its marks of the
    page)], in the order of the rounds."""
    global _MARKS
    if _MARKS is None or path:
        import glob
        files = [path] if path else sorted(glob.glob(f"{ROOT}/annotations/gaps2930/unread_marks_blind*.json"))
        got = [json.load(open(f, encoding="utf-8")) for f in files]
        if not path:
            _MARKS = got
    else:
        got = _MARKS
    return [({k: v for k, v in g.items() if k != "marks"}, [m for m in g["marks"] if m["page"] == page]) for g in got]


def apply_marks(rows: dict, marks: list) -> int:
    """Put what a later round read at a place into the row's text.  An unread mark: only a row with exactly one mark
    is touched; the second pass's own counts of the row stay as they are and `marks_read_later` says that the mark is
    settled.  A typed item (`old`): replaced where the row has it exactly once.  Printed "" takes the item out.  A
    formula printed without doubt at a mark also goes to the row's formulas for the translation, if they can be
    counted off one to one.  -> how many places were changed."""
    n = 0
    for m in marks:
        r = rows.get(m["row"])
        if not r or m.get("printed") is None:
            continue
        if m.get("old") in (None, "¤"):
            if r["text"].count("¤") != 1 or r.get("marks_left") != 1:
                continue
            items = re.findall(r"\$[^$]*\$|¤", r["text"]); at = r.get("at_marks"); k = items.index("¤")
            if at and len(at) == len(items) and at[k] is None:
                if m["decision"] == "printed":
                    r["at_marks"] = [m["printed"] if i == k else f for i, f in enumerate(at)]
                elif m["printed"] == "":               # the translation drops the mark too
                    r.setdefault("text_with_marks", r["text"]); r["marks_out"] = (r.get("marks_out") or []) + [k]
            r["text"] = re.sub(r"¤(<sup>\?</sup>)?", lambda _: m["printed"], r["text"]); r["marks_read_later"] = 1
        elif r["text"].count(m["old"]) == 1:
            if m["printed"] and "$" not in m["old"] and "$" not in m["printed"]:      # a sign among the words, read otherwise: the translation has the same sign
                r["signs_changed"] = (r.get("signs_changed") or []) + [(re.sub(r"<sup>\?</sup>", "", m["old"]), m["printed"])]
            r["text"] = r["text"].replace(m["old"], m["printed"])
        else:
            continue
        if m["printed"] == "":
            r["text"] = re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s{2,}", " ", r["text"])).strip()
        n += 1
    return n


H83_INTRO = ("Two readers ({models}), each alone, got the row as the second pass printed it, with its mark, and the photograph of the row; they had no ledger and no argument, and "
             "typed what stands at the mark.  Among their rows were hidden controls, rows of the same pages with a typed formula taken out: {controls}.  "
             "A mark that a reader of the scholar loop had read with the ink (`annotations/scholar_loop/ms2930/unread_marks.json`; `reports/scholar_loop.md`, stage 6) is printed "
             "as that reader read it if both typed the same, and as doubtful (`[…?]`) if one did.  Another mark is printed as doubtful if both typed the same, unless what they "
             "typed is a formula the edition already has in the same row or in the row above or below.  Otherwise the mark stays.")


def mark_lines(page: int, path: str | None = None) -> list:
    """Lines for block G, one table a round: the places of the page that went before readers without the argument,
    what each reader typed there and what the row above now prints."""
    out = []
    cell = lambda t: str(t or "").replace("|", "/").replace("\n", " ").strip()
    for head, marks in marks_read(page, path):
        if not marks:
            continue
        names = sorted(head.get("readers") or {}); ctl = head.get("controls") or {}; items = any(m.get("now") for m in marks)
        ans = lambda m, n: (lambda a: f"{cell(a.get('answer')) or '-'}" + (f" ({cell(a.get('certainty'))})" if a.get("certainty") else ""))(m["answers"].get(n) or {})
        intro = head.get("intro") or H83_INTRO.format(models=", ".join(head["readers"][n] for n in names),
                                                      controls="; ".join(f"{head['readers'][n]} typed {ctl[n][0]} of {ctl[n][1]} as the edition has them" for n in names if n in ctl))
        title = (f"**Places of the second pass before two readers who did not know the argument, with the rows above and below** " if head.get("intro") else
                 f"**The formula mark{'s' if len(marks) != 1 else ''} the second pass left unread, before two readers who did not know the argument** ")
        out += [title + f"(`annotations/gaps2930/{os.path.basename(head.get('file', 'unread_marks_blind.json'))}`; notebook {head.get('notebook', '')}).  {intro}\n",
                "| row | " + ("the second pass had | " if items else "") + "reader of the scholar loop | " + " | ".join(head["readers"][n] for n in names) + " | now printed at the mark | why |",
                "|---|" + ("---|" if items else "") + "---|" + "---|" * len(names) + "---|---|"]
        for m in marks:
            lp = m.get("loop")
            loop = "not read" if not lp else "nothing of the row's own" if lp["reading"] == "-" else \
                cell(lp["reading"]) + (f" ({lp['certainty']}; ledger {cell(lp['ledger'])})" if lp.get("ledger") else "")
            now = "nothing (taken out)" if m.get("printed") == "" else cell(m["printed"]) if m.get("printed") else cell(m["now"]) if m.get("now") else "the mark `¤`"
            out.append(f"| l{m['row']:02d} | " + ((cell(m["now"]) if m.get("now") else "a mark `¤`") + " | " if items else "") + loop + " | "
                       + " | ".join(ans(m, n) for n in names) + f" | {now} | {cell(m['why'])} |")
        out.append("")
    return out


_TF = None


def transcription_formulas(page: int):
    """annotations/gaps2930/transcription_formulas.json (scripts/gaps2930.py third-doubts): formulas of transcribed
    rows that two blind readers of two models typed alike and not as the transcription.  [places of the page], readers."""
    global _TF
    if _TF is None:
        p = f"{ROOT}/annotations/gaps2930/transcription_formulas.json"
        _TF = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else dict(places=[], readers=[])
    return [d for d in _TF["places"] if d["page"] == page], _TF.get("readers") or []


def formula_places(text):
    """Where the formulas of a row stand among its words: a list of "m" (a formula or a formula mark) and "w".
    What is struck out is left aside (the translation never had it)."""
    t = re.sub(r"<sup>\?</sup>|~~.*?~~", "", text or "")
    return ["m" if x.startswith("$") or "¤" in x else "w" for x in re.findall(r"\$[^$]*\$|[^\s$]+", t) if x.startswith("$") or "¤" in x or re.search(r"\w", x)]


def second_pass_english(r, old, old_de=None):
    """English for a row after the second pass.  A row of formulas alone needs none and is repeated.  A row with words
    keeps the translation made of those words, with the typed formulas at its marks where they fit one to one; if the
    second pass changed a word the old translation no longer holds and nothing is given.  Nor is it given when the
    formulas fit by number but stand at other places among the words than in the reading that was translated
    (`old_de`): the old sentence would then carry them in an order the row does not have (p. 102, l13: the end of
    a formula before the last word, translated as after it; the adviser's note 56-places)."""
    if r.get("english"):                               # translated in the second pass itself (a row whose words are new or changed)
        return r["english"]
    if r["kind"] == "F" or r.get("formulas_only"):
        return r["text"] if r.get("formulas_only") else None
    if not old or r.get("words_changed"):
        return None
    for was, now in r.get("signs_changed") or []:      # a later round read a sign among the words otherwise: the same sign in the translation, if it stands there once
        pat = r"(?<![\w$\\])" + re.escape(was) + r"(?![\w$])"
        if len(re.findall(pat, old)) == 1:
            old = re.sub(pat, lambda _: now, old)
    at = r.get("at_marks")
    if at and old.count("¤") == len(at):
        if old_de is not None and formula_places(old_de) != formula_places(r.get("text_with_marks") or r["text"]):
            return None
        parts = old.split("¤"); gone = set(r.get("marks_out") or [])        # marks a later round took out of the row
        lead = r.get("lead_marks") or [""] * len(at)       # an opening quotation mark or bracket the second pass put before a formula
        t = "".join(x + ("" if x.rstrip().endswith(ld) else ld) + ("" if k in gone else (f or "¤")) for k, (x, f, ld) in enumerate(zip(parts, at, lead))) + parts[-1]
        return re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s{2,}", " ", t)).strip() if gone else t
    return old


_LOOP_MARKS = None


def loop_marks(page: int, path: str | None = None) -> list:
    """Lines for block G: the formula marks of the page that the second pass left unread, as a reader of the scholar
    loop read them (annotations/scholar_loop/ms2930/unread_marks.json, made by scripts/loop_marks.py).  A proposal
    with its certainty; the mark in the text stays, since no blind reader has typed the sign."""
    global _LOOP_MARKS
    if _LOOP_MARKS is None or path:
        f = path or f"{ROOT}/annotations/scholar_loop/ms2930/unread_marks.json"
        got = json.load(open(f, encoding="utf-8"))["readings"] if os.path.exists(f) else []
        if path:
            return _loop_marks_lines([x for x in got if x["page"] == page])
        _LOOP_MARKS = got
    return _loop_marks_lines([x for x in _LOOP_MARKS if x["page"] == page])


def _loop_marks_lines(rows: list) -> list:
    if not rows:
        return []
    cell = lambda t: str(t).replace("|", "/").replace("\n", " ").strip()
    n = len(rows)
    return ([f"**Formula mark{'s' if n != 1 else ''} left unread, as a reader of the scholar loop read {'them' if n != 1 else 'it'}** (`annotations/scholar_loop/ms2930/unread_marks.json`; "
             "`reports/scholar_loop.md`, stage 6).  This reader followed the argument of the pages, computed what can be computed, and went to the ink "
             "for every change.  No reader who did not know the argument has typed the sign, so the mark `¤` stays in the row above and the reading is a "
             "proposal with the reader's own certainty.\n",
             "| row | read at the mark | certainty | what the reader saw | ledger line |", "|---|---|---|---|---|"]
            + [f"| l{x['row']:02d} | {cell(x['reading'])} | {x['certainty'] if x['certainty'] is not None else ''} | {cell(x['seen'])} | {cell(x['ledger'])}: {cell(x['verdict'])} |" for x in rows] + [""])


_PROPOSALS = None


def proposal_lines(page: int, path: str | None = None) -> list:
    """Lines for block G: what the ledgers of the scholar loop propose in rows of the page's second pass beside the
    unread marks (annotations/scholar_loop/ms2930/second_pass_proposals.json, scripts/loop_marks.py).  Not applied."""
    global _PROPOSALS
    if _PROPOSALS is None or path:
        f = path or f"{ROOT}/annotations/scholar_loop/ms2930/second_pass_proposals.json"
        got = json.load(open(f, encoding="utf-8"))["proposals"] if os.path.exists(f) else []
        if not path:
            _PROPOSALS = got
    else:
        got = _PROPOSALS
    rows = [x for x in got if x["page"] == page]
    if not rows:
        return []
    cell = lambda t: str(t if t is not None else "").replace("|", "/").replace("\n", " ").strip()
    what = lambda x: ("take out" if x["text"] == "-" else f"put in after item {x['at'].split('.')[1].rstrip('+')}: {cell(x['text'])}" if x["at"].endswith("+") else cell(x["text"]))
    return (["**What a reader of the scholar loop would change in the rows of the second pass above** (`annotations/scholar_loop/ms2930/second_pass_proposals.json`; "
             "`reports/scholar_loop.md`, stage 6).  This reader followed the argument of the pages, computed what can be computed, and went to the ink for every change.  "
             "The rows above are not changed: no reader who did not know the argument has looked at these places.  `open`: the reader could not decide; the readings that "
             "remain are separated by `/`.\n",
             "| row, item | kind | proposed | certainty | what the reader saw | ledger line: ink |", "|---|---|---|---|---|---|"]
            + [f"| l{x['row']:02d}, {x['at'].split('.')[1]} | {x['kind']} | {what(x)} | {cell(x['certainty'])} | {cell(x['seen'])} | {cell(x['ledger'])}: {cell(x['ink'])} |" for x in rows] + [""])


def page_report(page: int, kinds: dict, bank: Bank | None = None, ridx=None, sub="readings", held_out=False, en=None):
    """kinds: {line: 'T' | 'U' | 'F' | 'X'}.  Returns None when the page has not been read, else
    dict(d={line: [markdown lines]}, e=[...], f=[...], g=[...], n_prop=int)."""
    from edition.lexicon import ruess_ref
    got = load_page(page, sub)
    if got is None:
        return None
    lines, model = got
    cal = calibration()
    D, E, Fb, G = {}, [], [], []
    props, emptied, f_by = {}, {}, {}
    sp = second_pass(page, sub)
    sp_rows = sp["rows"] if sp else {}
    for lid in sorted(set(lines) | set(sp_rows)):
        if lid in sp_rows and kinds.get(lid) in ("U", "F"):
            r = sp_rows[lid]
            what = ("formulas read from the photograph by two readers" if r["how"] == "formulas read from the photograph" else
                    "read from the photograph in a second pass, formulas by two readers and words by one" if r["how"].startswith("formulas") else
                    "machine proposal after a second pass against the photograph")
            D[lid] = [f"  \n  <sub>{what} (not part of the transcription): {r['text']}</sub>"]
            E.append(f"- l{lid:02d}: {r['text']}")
            pr = proposal(lines[lid], cal, page) if kinds[lid] == "U" and lid in lines else None
            t = second_pass_english(r, (en or {}).get((page, lid)), pr["text"] if pr else None)
            t, by = row_english(page, lid, r["text"], t, own=bool(r.get("english")))
            if t:
                Fb.append(f"- l{lid:02d}: {t}"); f_by[by] = f_by.get(by, 0) + (1 if by or not (r["kind"] == "F" or r.get("formulas_only")) else 0)
            if pr is not None:
                props[lid] = pr                    # the word table of block G shows the reading before the second pass
            continue
        if kinds.get(lid) != "U" or lid not in lines:
            continue
        em = (lines[lid].get("corrected") or {}).get("emptied")
        if em:                                     # the image reader found no text of this line's own
            emptied[lid] = em
            D[lid] = ["  \n  <sub>no machine proposal: the reader who checked the image found no text of this line's own here "
                      "(struck out, or ink of a neighbouring line); see block G</sub>"]
            continue
        pr = proposal(lines[lid], cal, page)
        if pr is None:
            continue
        props[lid] = pr
        D[lid] = [f"  \n  <sub>machine proposal (not part of the transcription): {pr['text']}</sub>"]
        E.append(f"- l{lid:02d}: {pr['text']}")
        t, by = row_english(page, lid, pr["text"], (en or {}).get((page, lid)))
        if t:
            Fb.append(f"- l{lid:02d}: {t}"); f_by[by] = f_by.get(by, 0) + 1
    if props:
        G.append("**Machine proposals for untranscribed lines.** Reading of the ink by the recogniser (`reports/recogniser.md`), "
                 "ranked with a lexicon and a language model. p = calibrated probability that the word is right "
                 "(`reports/calibration.md`); class H ≥ 0.90, M ≥ 0.60, L ≥ 0.30, U < 0.30.  A word of class M under 0.80 carries a raised question mark in the proposal: "
                 "its probability comes from where the word comes from and from whether its spelling occurs anywhere in the transcription, that is, whether the "
                 "readers had a labelled outline of it (`reports/newwords.md`). "
                 "*review* = verdict of a reader who compared the ink with known outlines of the word without knowing the context "
                 "(`annotations/review/`, `reports/review.md`): same, similar, rejected (with the candidate whose outlines the reader found closer, if any); it is part of p; "
                 "an empty cell means that the line was not in the review sample or that no outline of the word is known; "
                 "*optical* = share of the word among all candidate words on its stretch of ink, without language model; "
                 "*parallels* = the same word as transcribed by the expert elsewhere in the manuscript (crop ids), for comparison of the outlines; "
                 "*dictionary* = entry in Ruess's dictionary of Gabelsberger outlines.\n")
        srcs = [w.get("source") or "" for pr in props.values() for w in pr["words"]]
        if any("|" in x or x.startswith("image") or x == "repeated" for x in srcs):
            G.append("Lines read with the two correcting passes (`reports/corrector.md`): the recogniser's reading was corrected by a reader "
                     "with knowledge of German and of the subject who saw only the recogniser's letter reading and its alternatives, and "
                     "then checked against the image of the line by a second reader with a gallery of this hand's known outlines. "
                     "*optical* then gives the history of the word: `K+` / `K-` the recogniser's word (posterior 95 % or more / less), "
                     "`C` a word changed by the first reader; after the arrow what the second reader did with it: *confirmed* (with its "
                     "stated certainty), *unsure*, *unchecked* (line examined, word not mentioned), *unlisted* (line not examined). "
                     "`image NN` is a word written by the second reader with that certainty, `image ?` one it could not settle, "
                     "*repeated* a word spelled out from a ditto mark. p is the share of such words that were right on transcribed "
                     "pages read blind; the word it replaced is given under *alternatives*.\n")
        elif any(srcs):
            G.append("Lines read with the corrector (`reports/corrector.md`): the reading is the recogniser's, corrected by a reader "
                     "with knowledge of German and of the subject who saw the recogniser's letter reading and its alternatives. "
                     "*optical* then names where the word comes from: *kept* (the recogniser's word, with its posterior), *raw* (changed "
                     "towards the letter reading), *alt* (one of the recogniser's alternatives), *ending* (an ending supplied by grammar), "
                     "each with the corrector's stated certainty; p is the share of such words that were right on transcribed pages. "
                     "A *guess from sense* is not read from the signs and is never the reading.\n")
        G.append("| line | word | class | p | review | alternatives | optical | parallels | dictionary |")
        G.append("|---|---|---|---|---|---|---|---|---|")
        for lid, pr in props.items():
            for w in pr["words"]:
                core = w["tok"].strip(PUNCT)
                if nonword(w["tok"]):
                    continue
                par, n_par = bank.parallels(core, page) if bank else ([], 0)
                ref = ruess_ref(core, ridx)[0] if ridx else ""
                alts = ", ".join(f"{cased(a)} {q:.2f}" for a, q in w["alts"][:3])
                if w.get("guess"):
                    alts += (", " if alts else "") + f"guess from sense: {cased(w['guess'][0])}"
                opt = (w.get("source") or f"{w['support']:.2f}").replace(" | ", " → ")      # no bar inside a table cell
                rv = w.get("review") or ""
                if rv and w.get("review_better"):          # the reader found the outlines of another candidate closer to the ink
                    rv += f" (closer: {cased(w['review_better'])})"
                G.append(f"| l{lid:02d} | {cased(core)} | {w['cls']} | {w['p']:.2f} | {rv} | {alts} | {opt} | "
                         f"{', '.join('`' + x[10:] + '`' for x in par)}{f' ({n_par} in all)' if n_par > len(par) else ''} | {ref} |")
        G.append("")
    if emptied:
        G.append("**Lines without text of their own, according to the reader who checked the image** (struck out in the manuscript, or "
                 "ink that belongs to a neighbouring line).  They get no proposal.  *before* = what the recogniser and the first "
                 "reader had there; *seen* = the second reader's note, which for a struck-out line usually gives the struck words. "
                 "Neither is part of the text.\n")
        G.append("| line | before | seen |")
        G.append("|---|---|---|")
        for lid, em in emptied.items():
            cell = lambda t: (t or "").replace("|", "/").replace("\n", " ").strip()
            G.append(f"| l{lid:02d} | {cell(em.get('was'))} | {cell(em.get('seen'))} |")
        G.append("")
    if sp:
        c = sp.get("counts") or {}
        nf = sum(r["formulas"] for r in sp_rows.values()); nd = sum(r["doubtful_formulas"] for r in sp_rows.values())
        nm = sum(r["marks_left"] for r in sp_rows.values())
        nl = sum(r.get("marks_read_later", 0) for r in sp_rows.values())
        G.append(f"**Second pass against the photograph** (`reports/gaps2930.md`, `annotations/gaps2930/`).  {len(sp_rows)} row{'s' if len(sp_rows) != 1 else ''} of this page "
                 "without transcription "
                 f"{'are' if len(sp_rows) != 1 else 'is'} shown above as read in a second pass.  A reader went through all rows without transcription with the enlarged photograph of each row, "
                 "the notation sheets and the expert's transcription of the other rows of the page as context, and typed every formula; a "
                 f"second reader typed the formulas again without seeing the first.  {nf} formulas typed, {nd} of them printed `[$…$?]` "
                 "because the first reader was unsure or the second typed a formula of four or more symbols otherwise"
                 + (f"; {nm} formula mark{'s' if nm != 1 else ''} left unread" if nm else "")
                 + (f" ({nl} of them settled in a later round, below)" if nm and nl else "")
                 + ".  Nobody has checked these rows against the manuscript.\n")
        if sp.get("starting_text") != sp.get("words_from"):
            G.append("The words of the rows with shorthand are the reading of the table above, unchanged.  The first reader of this pass worked "
                     "from an older machine reading of these rows and did not see the words printed here; the formulas were put at the formula "
                     "marks of the printed reading by aligning the two.  Where that reader wrote another word than the one printed, the "
                     "printed word is marked as doubtful and both are listed:\n" if sp.get("differences") else
                     "The words of the rows with shorthand are the reading of the table above, unchanged.  The first reader of this pass worked "
                     "from an older machine reading of these rows and did not see the words printed here; the formulas were put at the formula "
                     "marks of the printed reading by aligning the two.\n")
            if sp.get("differences"):
                G += ["| row | printed | the reader of the second pass | certainty |", "|---|---|---|---|"] + sp["differences"] + [""]
        else:
            G.append(f"The first reader of this pass also checked the words of the reading in the table above: {c.get('applied', 0)} changes "
                     f"applied (formulas included), {c.get('doubt only, not applied', 0)} below certainty 60 listed and not applied.  A word from "
                     "that reader is printed plain from certainty 80 and as `[Wort?]` below.  The word numbers in the list are those of the "
                     "reading in the table above.\n")
            if sp.get("collation"):
                G += ["| row | what | where | text | certainty | what the reader saw | |", "|---|---|---|---|---|---|---|"] + sp["collation"] + [""]
        G += sp.get("second") or []
        G += sp.get("third") or []
        G += sp.get("scholar") or []
        G += mark_lines(page) or loop_marks(page)
        G += proposal_lines(page)
    # evidence for the expert transcription
    n_w = n_1 = 0
    weak = []
    for lid in sorted(lines):
        if kinds.get(lid) != "T":
            continue
        a, b, wk = transcription_evidence(lines[lid])
        n_w += a; n_1 += b
        weak += [(lid, x) for x in wk]
    if n_w:
        how = ("The recogniser was not trained on this page." if held_out else
               "The recogniser was trained on these very lines, so agreement is weak evidence; a transcribed word that it still "
               "does not find is worth a second look (wrong line, different wording, or simply a hard outline).")
        G.append(f"**Optical check of the transcription.** {n_1} of {n_w} transcribed words are the optically best candidate "
                 f"at their position among {'the candidate vocabulary'} (no language model). {how}\n")
        if weak:
            G.append("| line | transcribed | rank | optically better candidates |")
            G.append("|---|---|---|---|")
            for lid, x in weak[:40]:
                G.append(f"| l{lid:02d} | {cased(x['word'])} | {x['rank']} | {', '.join(f'{cased(a)} {q:.2f}' for a, q in x['better'])} |")
            G.append("")
    tf, tf_by = transcription_formulas(page)
    if tf:
        cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
        G.append(f"**Formulas of the transcription that two readers typed otherwise.**  Two readers of two models ({', '.join(tf_by)}), each with the "
                 "enlarged photograph of the row and only a mark where a formula stands, typed formulas of transcribed rows of this page.  Listed "
                 "are the formulas of four or more symbols that both typed alike and not as the transcription, sorted by what a look at the "
                 "place showed.  The transcription is not changed (`notes/transcription_doubts.md`, section of 26 Dec 2026 on formulas read by two readers).\n")
        G += ["| row | transcription | both readers | sorted as | what was seen |", "|---|---|---|---|---|"]
        G += [f"| l{d['row']:02d} | `{cell(' '.join(d['transcription'].split()))}` | {cell(d['second'])} | {d['kind']} | {cell(d['seen'])}"
              f"{'' if d.get('looked_at') else ' (from the typed formula alone; the photograph was not looked at)'} |" for d in sorted(tf, key=lambda d: d["row"])] + [""]
    return dict(d=D, e=E, f=Fb, g=G, f_by=f_by, n_prop=len(props), props=props, model=model,
                second_pass=dict(rows=sum(r["formulas"] > 0 for r in sp_rows.values()), formulas=sum(r["formulas"] for r in sp_rows.values()),
                                 doubtful=sum(r["doubtful_formulas"] for r in sp_rows.values())) if sp else None)
