"""Faulhaber diaries (critical online edition, CC BY-SA 4.0) -> text lines per scanned page.

The edition's transcriptions mark every manuscript line break (<span class="lb">), page breaks
inside an entry (<div class="new-folio">), longhand words, deletions, additions above the line and
unreadable places.  This turns the HTML of each entry in /project/faulhaber/transcriptions into

    data/fh/entries.json   [{id, scans: [file, ...], pages: [[{text, raw, flags, longhand}, ...], ...]}]

A line is `clean` when nothing in it is struck out, added above the line, unreadable or tabular:
only such lines are used as training targets (what is on the paper is then what the text says).

    python -I src/fh_parse.py
"""
import glob, json, os, re, sys
from html.parser import HTMLParser

ROOT = "/project"
SRC = f"{ROOT}/faulhaber"
SKIP = ("edit-comment",)                       # editorial text: never part of the line
VOID = {"br", "img", "meta", "link", "hr", "input"}


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []                        # (tag, classes)
        self.depth_doc = None
        self.pages = [[]]
        self.cur = self._new()

    @staticmethod
    def _new():
        return dict(raw=[], flags=set(), longhand=0, chars=0)

    def _in(self, *names):
        return any(n in c for _, c in self.stack for n in names)

    def _end_line(self):
        raw = re.sub(r"\s+", " ", "".join(self.cur["raw"])).strip()
        raw = re.sub(r"\s+([,.;:!?])", r"\1", raw)
        if raw or self.cur["flags"]:
            # share of the line's characters written in longhand, counted without white space: the edition's
            # markup is indented inside the spans, and counting that indentation made lines look far more
            # longhand than they are (found 24 Dec 2026).  "longhand" stays a count on the scale of len(raw).
            lh = self.cur["longhand"] / max(1, self.cur["chars"])
            self.pages[-1].append(dict(raw=raw, flags=sorted(self.cur["flags"]), longhand=int(round(lh * len(raw))), lh=round(lh, 3)))
        self.cur = self._new()

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class", "") or ""
        if self.depth_doc is None:
            if tag == "div" and "doc-text" in cls.split():
                self.depth_doc = len(self.stack)
                self.stack.append((tag, cls))
            elif tag not in VOID:
                self.stack.append((tag, cls))
            return
        if tag == "br":
            if not self._in("new-folio"):
                self._end_line()
            return
        if tag in VOID:
            if tag == "img":
                self.cur["flags"].add("image")
            return
        self.stack.append((tag, cls))
        c = cls.split()
        if "lb" in c:
            self._end_line()
        elif "new-folio" in c:
            self._end_line()
            self.pages.append([])
        elif "unreadable" in c:
            self.cur["flags"].add("unreadable")
        elif "line-through" in c:
            self.cur["flags"].add("deleted")
        elif "above" in c:
            self.cur["flags"].add("above")
        elif "insertion" in c or "placeholder" in c:
            self.cur["flags"].add("insertion")
        elif "doc-table" in c or "table-row" in c:
            self.cur["flags"].add("table")

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for k in range(len(self.stack) - 1, -1, -1):
            if self.stack[k][0] == tag:
                del self.stack[k:]
                break
        if self.depth_doc is not None and len(self.stack) <= self.depth_doc:
            self._end_line()
            self.depth_doc = None

    def handle_data(self, data):
        if self.depth_doc is None or self._in(*SKIP):
            return
        if self._in("line-through", "above"):
            return                              # struck-out words and words written above the line: not in the line's text
        self.cur["raw"].append(data)
        n = len(re.sub(r"\s+", "", data))
        self.cur["chars"] += n
        if self._in("longhand"):
            self.cur["longhand"] += n


def norm_text(raw):
    """Text of a diary line in the recogniser's alphabet.  Known faults, repaired afterwards on the exported
    files by data/agents/conventions/harmonise.py (which rebuilds this function's output to find the lines,
    so its behaviour must not change under it): a fraction is glued to a neighbouring figure ("½11" ->
    "1/211"), and alternative readings <a|b> arrive joined from the markup."""
    if f"{ROOT}/src" not in sys.path:           # was inserted on every call: millions of calls took hours
        sys.path.insert(0, f"{ROOT}/src")
    from htr.charset import normalize
    t = raw.replace("½", "1/2").replace("¼", "1/4").replace("¾", "3/4").replace("»", "„").replace("«", "“").replace("‚", ",").replace("‘", "'")
    return normalize(t)


def main():
    out = []
    n_lines = n_clean = bad = 0
    for f in sorted(glob.glob(f"{SRC}/records/*/*.json")):
        r = json.load(open(f, encoding="utf-8"))
        hp = f"{SRC}/{r.get('transcription_html', '')}"
        if not os.path.exists(hp) or not r.get("scans"):
            continue
        d = Doc()
        d.feed(open(hp, encoding="utf-8").read())
        pages = [p for p in d.pages]
        scans = [s["file"] for s in sorted(r["scans"], key=lambda s: s["page"])]
        if len(pages) != len(scans):
            bad += 1
            continue
        for p in pages:
            for l in p:
                l["text"] = norm_text(l["raw"])
                l["clean"] = not l["flags"] and len(l["text"]) >= 2
                n_lines += 1; n_clean += l["clean"]
        out.append(dict(id=r["id"], kind=r["kind"], scans=scans, pages=pages))
    os.makedirs(f"{ROOT}/data/fh", exist_ok=True)
    json.dump(out, open(f"{ROOT}/data/fh/entries.json", "w"), ensure_ascii=False)
    words = sum(len(l["text"].split()) for e in out for p in e["pages"] for l in p)
    print(f"{len(out)} entries ({bad} skipped: page count differs from scans), {n_lines} lines, {n_clean} clean, {words} words")


if __name__ == "__main__":
    main()
