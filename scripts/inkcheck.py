#!/usr/bin/env python3
"""A blind check of what an argument says the ink must show (stage 8c of the scholar loop).

A reader of stage 8b ends its answer with one prediction about the ink ("this outline is the one at ...", "no
letter stands before ...").  This program turns such predictions, written down as a SPEC, into a packet for a
judge who is told nothing of the argument and need not read the shorthand, and scores the judge's answers.

    inkcheck.py spec OUT --pages DIR --readings DIR --pred FILE [FILE ...] [--span p110r19.18=435-495 ...]
                                                  a SPEC from the readers' prediction.tsv: spans from the chain's word
                                                  positions, filler rows and controls from the transcription
    inkcheck.py build SPEC DEST NAME [NAME ...]   one folder DEST/judges/NAME for each judge; DEST/key.json stays outside
    inkcheck.py score DEST [--show]               the judges' answers against DEST/key.json

SPEC (json): {"find": [task, ...], "signs": [row, ...]}
  task: {"id": "p1", "kind": "test" | "positive" | "negative", "target": {"image": PATH, "span": [x0, x1]},
         "rows": [{"image": PATH, "partners": [[x0, x1], ...], "rivals": [[x0, x1], ...]}, ...]}
     partners: the outlines the prediction (or, for a control, the transcription) says are the target's word;
     rivals: outlines the prediction says the target is NOT to be paired with.
  row:  {"id": "q1", "image": PATH, "expect": [{"sign": "A", "span": [x0, x1] or null}, ...], "absent": ["A", ...],
         "absent_at": [{"sign": "A", "span": [x0, x1]}, ...]}
     absent: signs the whole row must not have (beyond the expected ones); absent_at: not at that place.
The tasks are shuffled by the seed of the spec, and so are the rows of a task; the judge sees t01.., s01.. only.
"""
import argparse, collections, json, os, random, re, shutil, sys

PIECE = 780          # pixels of the row in one piece; shown at twice the size
LAP = 120


def _ruler(d, x0, x1, y, scale):
    for x in range((x0 // 50 + 1) * 50, x1, 50):
        X = (x - x0) * scale
        d.line([(X, y + (12 if x % 100 else 6)), (X, y + 22)], fill="red")
        if x % 100 == 0:
            d.text((X + 3, y + 1), str(x), fill="red")


def pieces(width):
    """Left edges of the pieces a row of this width is cut into."""
    if width <= PIECE:
        return [0]
    out = [0]
    while out[-1] + PIECE < width:
        out.append(min(out[-1] + PIECE - LAP, width - PIECE))
    return out


def row_sheet(path, out, span=None):
    """The row at twice its size, in pieces under one another, a ruler in the row's own pixels above each piece.
    With `span`: one piece around the span only, and a red bracket above it."""
    from PIL import Image, ImageDraw
    im = Image.open(path).convert("RGB"); w, h = im.size
    if span:
        a = max(0, min(w - PIECE, (span[0] + span[1]) // 2 - PIECE // 2)) if w > PIECE else 0
        cuts = [a]
    else:
        cuts = pieces(w)
    top = 44 if span else 24
    sh = Image.new("RGB", (min(w, PIECE) * 2, len(cuts) * (h * 2 + top)), "white"); d = ImageDraw.Draw(sh); y = 0
    for a in cuts:
        b = min(w, a + PIECE); p = im.crop((a, 0, b, h)).resize(((b - a) * 2, h * 2), Image.LANCZOS)
        _ruler(d, a, b, y, 2); sh.paste(p, (0, y + top))
        if span:
            X0, X1 = (span[0] - a) * 2, (span[1] - a) * 2
            d.line([(X0, y + 38), (X0, y + 28), (X1, y + 28), (X1, y + 38)], fill="red", width=4)
        y += h * 2 + top
    sh.save(out)


def cmd_build(a):
    spec = json.load(open(a.spec)); rnd = random.Random(spec.get("seed", 0)); key = {"find": {}, "signs": {}}
    cfg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
    assert not os.path.exists(a.dest), f"{a.dest} exists"
    pk = f"{a.dest}/packet"; os.makedirs(pk)
    tasks = list(spec["find"]); rnd.shuffle(tasks)
    for i, t in enumerate(tasks, 1):
        tid = f"t{i:02d}"; rows = list(t["rows"]); rnd.shuffle(rows)
        row_sheet(t["target"]["image"], f"{pk}/{tid}_target.png", t["target"]["span"])
        for L, r in zip("ABCDEF", rows):
            row_sheet(r["image"], f"{pk}/{tid}_{L}.png")
        key["find"][tid] = dict(id=t["id"], kind=t["kind"], relation=t.get("relation", ""), rows={L: dict(partners=r.get("partners", []), rivals=r.get("rivals", [])) for L, r in zip("ABCDEF", rows)})
    srows = list(spec.get("signs", [])); rnd.shuffle(srows)
    for i, r in enumerate(srows, 1):
        row_sheet(r["image"], f"{pk}/s{i:02d}.png"); key["signs"][f"s{i:02d}"] = dict(id=r["id"], expect=r.get("expect", []), absent=r.get("absent", []), absent_at=r.get("absent_at", []))
    shutil.copy(os.path.join(cfg, "inkcheck_judge.md"), f"{pk}/TASK.md")
    json.dump(key, open(f"{a.dest}/key.json", "w"), indent=1)
    for n in a.names:
        shutil.copytree(pk, f"{a.dest}/judges/{n}")
    print(f"tasks: {len(tasks)} ({', '.join(f'{k} {v}' for k, v in sorted(collections.Counter(t['kind'] for t in tasks).items()))}); rows for signs: {len(srows)}; judges: {len(a.names)}")


def span_of(s):
    m = re.search(r"(\d+)\s*[-–—]\s*(\d+)", s)
    return (int(m.group(1)), int(m.group(2))) if m else None


def hits(x, y):
    """Two spans name the same outline: they overlap by at least half of the shorter."""
    if not x or not y:
        return False
    return min(x[1], y[1]) - max(x[0], y[0]) >= 0.5 * min(x[1] - x[0], y[1] - y[0])


def read_tsv(f, n):
    if not os.path.exists(f):
        return []
    return [(r + [""] * n)[:max(n, len(r))] for r in ([y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f, encoding="utf-8", errors="replace")) if r and re.match(r"[ts]\d\d$", r[0])]


def judge_find(task, best, lines):
    """One task of one judge -> (verdict, what was listed).  best: the line of best.tsv or None.  The adviser's note 78:
    a task without a line is no answer (it does not pass a negative control), and where the task predicts the same
    sign the judge must call the partner the same sign."""
    listed = collections.Counter()
    for l in lines:                                 # every outline the judge lists for the task
        s = span_of(l[2]); r = task["rows"].get(l[1][:1])
        if r and s:
            k = "partner" if any(hits(s, tuple(p)) for p in r["partners"]) else "rival" if any(hits(s, tuple(p)) for p in r["rivals"]) else "another outline"
            listed[k] += 1
            if k == "another outline" and "sign" in (l + [""] * 4)[3].lower():
                listed["another outline, called the same sign"] += 1
    if best is None or not best[1].strip():
        return "no answer", listed
    none = re.match(r"none\b", best[1].lower()) is not None
    row = None if none else (re.match(r"([A-F])\b", best[1]) or [None, None])[1]; sp = None if none else span_of(best[1])
    on = lambda kind: row in task["rows"] and any(hits(sp, tuple(p)) for p in task["rows"][row][kind])
    rel = (best + ["", ""])[2].lower()
    if task["kind"] == "negative":
        return ("right" if none else "wrong: an outline named where there is none" + (" (as same beginning)" if "beginning" in rel else " (as same sign)" if "sign" in rel else "")), listed
    if not none and on("partners"):
        return ("partner, but not called the same sign" if task.get("relation") == "same sign" and "sign" not in rel else "right"), listed
    return ("rival" if not none and on("rivals") else "none named" if none else "another outline"), listed


def sign_of(s):
    """The sign a judge typed, as one character: `$a_0$` -> a."""
    s = re.sub(r"[`$\\_{}^ ]", "", s)
    return s[:1]


def judge_signs(row, lines):
    """The signs a judge lists for a row against what is expected there and what must not be there:
    (expected signs found, expected, signs listed that must not stand in the row or at a place).
    One report answers one expected sign, and a sign expected at a place needs a report with a place there."""
    got = [(sign_of(l[1]), span_of(l[2])) for l in lines if not re.match(r"none\b", l[1].lower())]; free = list(range(len(got))); found = 0
    at = lambda g, s, e: g == e["sign"] and (not e.get("span") or (s is not None and hits(s, tuple(e["span"]))))
    for e in sorted(row["expect"], key=lambda e: not e.get("span")):            # the located ones choose first
        i = next((i for i in free if at(*got[i], e)), None)
        if i is not None:
            found += 1; free.remove(i)
    extra = sum(got[i][0] in row.get("absent", []) for i in free)
    extra += sum(any(g == e["sign"] and s is not None and hits(s, tuple(e["span"])) for g, s in got) for e in row.get("absent_at", []))
    return found, len(row["expect"]), extra


def cmd_score(a):
    key = json.load(open(f"{a.dest}/key.json")); out = {}
    for n in sorted(os.listdir(f"{a.dest}/judges")):
        d = f"{a.dest}/judges/{n}"; T = collections.Counter(); per = {}
        if not os.path.exists(f"{d}/done.txt"):
            print(f"{n}: not handed in"); continue
        best = {r[0]: r for r in read_tsv(f"{d}/best.tsv", 4)}; ans = read_tsv(f"{d}/answers.tsv", 6); sg = read_tsv(f"{d}/signs.tsv", 5)
        for tid, t in key["find"].items():
            v, listed = judge_find(t, best.get(tid), [l for l in ans if l[0] == tid]); T[f"{t['kind']}: {v}"] += 1; T[f"{t['kind']}: tasks"] += 1
            T["outlines called the same sign that are no partner, over all tasks"] += listed.pop("another outline, called the same sign", 0)
            b = best.get(tid) or ["", "", "", "", ""]
            per[t["id"]] = dict(kind=t["kind"], verdict=v, named=b[1][:20], relation=b[2][:20], certainty=b[3][:5], sign_before_target=b[4][:40], listed=dict(listed))
        for sid, r in key["signs"].items():
            f, of, extra = judge_signs(r, [l for l in sg if l[0] == sid]); T["signs expected, found"] += f; T["signs expected"] += of; T["signs listed where the row is said to have none of that kind"] += extra
            per[r["id"]] = dict(kind="signs", found=f, of=of, unexpected=extra, listed=[f"{l[1]} {l[2]} > {l[3][:40]}" for l in sg if l[0] == sid])
        out[n] = dict(counts=dict(T), tasks=per)
        print(f"{n}: " + "; ".join(f"{k} {v}" for k, v in sorted(T.items())))
        if a.show:
            for k, v in per.items():
                print(f"   {k}: {v}")
    json.dump(out, open(f"{a.dest}/score.json", "w"), indent=1, ensure_ascii=False)


# ---- a spec from the readers' prediction.tsv ----

def norm(tok):
    """A token of text.md as a bare word: `[Evidenz?]` -> evidenz; a formula -> the placeholder."""
    if "$" in tok or tok.strip() == "¤":
        return "¤"
    t = re.sub(r"<sup>.*?</sup>|~~", "", tok)
    return re.sub(r"[^a-zäöüß]", "", t.lower())


def row_tokens(text_md):
    """{row number: (layer or "", [token, ...])} from a page's text.md (`r18 | M | 1:geordnetes 2:Paar ...`)."""
    out = {}
    for l in open(text_md, encoding="utf-8", errors="replace"):
        m = re.match(r"r(\d+)\s*\|\s*(?:([MT–-])\s*\|\s*)?(.*)$", l.rstrip("\n"))
        if m and re.match(r"\s*1:", m.group(3)):
            out[int(m.group(1))] = (m.group(2) or "", [t.strip() for t in re.split(r"(?:^|\s)\d+:", m.group(3)) if t.strip()])
    return out


def align_spans(tokens, spans):
    """For every token the span of the recogniser's word it is aligned with, or None.  spans: [(word, x0, x1), ...]
    in reading order.  A global alignment on the similarity of the bare words."""
    import difflib
    a = [norm(t) for t in tokens]; b = [norm(w) for w, _, _ in spans]; n, m = len(a), len(b); GAP = -0.25
    sim = lambda x, y: (1.0 if x == y else difflib.SequenceMatcher(None, x, y).ratio() if x != "¤" and y != "¤" else 0.0) - 0.45
    S = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        S[i][0] = i * GAP
    for j in range(1, m + 1):
        S[0][j] = j * GAP
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            S[i][j] = max(S[i - 1][j - 1] + sim(a[i - 1], b[j - 1]), S[i - 1][j] + GAP, S[i][j - 1] + GAP)
    out = [None] * n; i, j = n, m
    while i > 0 and j > 0:
        if abs(S[i][j] - (S[i - 1][j - 1] + sim(a[i - 1], b[j - 1]))) < 1e-9:
            if sim(a[i - 1], b[j - 1]) > 0:
                out[i - 1] = (spans[j - 1][1], spans[j - 1][2])
            i -= 1; j -= 1
        elif abs(S[i][j] - (S[i - 1][j] + GAP)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return out


class Pages:
    """The page folders (rows/rNN_a.jpg, text.md) under a root, and the chain's reading with its word positions."""
    def __init__(self, root, readings):
        self.root, self.readings, self._t, self._s = root, readings, {}, {}

    def folder(self, n):
        import glob
        d = sorted(glob.glob(f"{self.root}/*/page{n:03d}"))
        assert d, f"no folder of page {n} under {self.root}"
        return d[0]

    def image(self, n, r):
        return f"{self.folder(n)}/rows/r{r:02d}_a.jpg"

    def tokens(self, n):
        if n not in self._t:
            self._t[n] = row_tokens(f"{self.folder(n)}/text.md")
        return self._t[n]

    def spans(self, n, r):
        """The span of every token of the row in the pixels of its row image (None where the recogniser has no word for it)."""
        if (n, r) not in self._s:
            from PIL import Image
            toks = self.tokens(n).get(r, ("", []))[1]; out = [None] * len(toks); f = f"{self.readings}/p{n:03d}.json"
            if toks and os.path.exists(f) and os.path.exists(self.image(n, r)):
                line = next((l for l in json.load(open(f, encoding="utf-8"))["lines"] if l.get("line") == r), None)
                if line and line.get("spans") and line.get("w"):
                    k = Image.open(self.image(n, r)).size[0] / line["w"]
                    out = [None if s is None else snap(self.image(n, r), [round(s[0] * k), round(s[1] * k)]) for s in align_spans(toks, [(w, x0, x1) for w, x0, x1, *_ in line["spans"]])]
            self._s[(n, r)] = out
        return self._s[(n, r)]


def snap(image, span, reach=40, gap=5):
    """The span with each edge moved to the nearest column without ink, if one lies within `reach` pixels (the
    recogniser's word positions cut into outlines now and then).  Ink: pixels clearly darker than the paper."""
    from PIL import Image
    im = Image.open(image).convert("L"); w, h = im.size; px = im.load()
    cols = [sorted(px[x, y] for y in range(h // 5, 4 * h // 5)) for x in range(w)]
    paper = sorted(c[len(c) // 2] for c in cols)[w // 2]; inked = [c[len(c) // 20] < paper - 45 for c in cols]      # the darkest twentieth of a column
    blank = [all(not inked[j] for j in range(max(0, x - gap // 2), min(w, x + gap // 2 + 1))) for x in range(w)]
    def edge(x):
        x = max(0, min(w - 1, x))
        for d in range(reach + 1):
            for y in (x - d, x + d):
                if 0 <= y < w and blank[y]:
                    return y
        return x
    a, b = edge(span[0]), edge(span[1])
    return [a, b] if b - a >= 12 else list(span)


def place_of(s):
    """`p098 r18.6` -> (98, 18, 6); `p038 r11.9-11` -> (38, 11, 9, 11); the token is optional."""
    m = re.search(r"p\.?\s*0*(\d+)\s*,?\s*r0*(\d+)(?:\.(\d+)(?:\s*[-–]\s*(\d+))?)?", s)
    return None if not m else tuple(int(x) for x in m.groups() if x is not None)


def begins(w):
    """The letters a word may begin with in the shorthand, as far as its spelling tells: its first letter and, when
    that is a vowel (which the shorthand mostly shows on the consonant that follows), its first consonant too."""
    w = norm(w); v = "aeiouäöüy"
    return {w[0]} | {next((c for c in w if c not in v), w[0])} if w else set()


def cmd_spec(a):
    P = Pages(a.pages, a.readings); rnd = random.Random(a.seed); find, signs, need = [], [], []
    given = {k.replace(" ", "").lower(): [int(x) for x in v.split("-")] for k, v in (x.split("=") for x in a.span or [])}

    def span(pl):                       # the span of a place: given by hand, else the union of its tokens' spans
        key = f"p{pl[0]}r{pl[1]}" + (f".{pl[2]}" if len(pl) > 2 else "")
        if key in given:
            return given[key]
        ss = [s for s in P.spans(pl[0], pl[1])[pl[2] - 1:(pl[3] if len(pl) > 3 else pl[2])] if s] if len(pl) > 2 else []
        if not ss:
            need.append(key); return None
        return [min(s[0] for s in ss), max(s[1] for s in ss)]

    word = lambda pl: norm(P.tokens(pl[0])[pl[1]][1][pl[2] - 1]) if len(pl) > 2 else ""
    has = lambda n, r, stems: any(w[:len(st)] == st for w in map(norm, P.tokens(n)[r][1]) for st in stems if st)
    row = lambda n, r, **kw: dict(page=n, row=r, image=P.image(n, r), partners=kw.get("partners", []), rivals=kw.get("rivals", []))

    def fillers(n, near, stems, k, taken):      # rows of the page without a word that begins like the target's
        rows = [r for r in sorted(P.tokens(n), key=lambda r: abs(r - near)) if (n, r) not in taken and len(P.tokens(n)[r][1]) >= 3 and not has(n, r, stems) and os.path.exists(P.image(n, r))]
        return rows[:k]

    pages = set()
    for f in a.pred:
        for l in open(f, encoding="utf-8", errors="replace"):
            c = [x.strip() for x in l.rstrip("\n").split("\t")]
            if len(c) < 3 or not c[0]:
                continue
            kind = c[0].lower(); pl = place_of(c[1]); name = f"{os.path.basename(os.path.dirname(os.path.abspath(f)))}: {c[0]}: {c[1]} / {c[2]}" + (f" / not {c[3]}" if len(c) > 3 and c[3] not in ("-", "") else "")
            assert pl, f"no place in {c[1]!r}"
            pages.add(pl[0])
            if kind.startswith("same"):
                pa = place_of(c[2]); ri = place_of(c[3]) if len(c) > 3 else None
                assert pa, f"no place in {c[2]!r}"
                pages.add(pa[0]); stems = [word(pl)[:3], word(pa)[:3]]; taken = {(pa[0], pa[1]), (pl[0], pl[1])}
                rows = [dict(row(pa[0], pa[1]), partners=[span(pa)])]
                if ri:
                    taken.add((ri[0], ri[1])); rows.append(dict(row(ri[0], ri[1]), rivals=[span(ri)]))
                rows += [row(pa[0], r) for r in fillers(pa[0], pa[1], stems, 3 - len(rows), taken)]
                find.append(dict(id=name, kind="test", relation="same sign" if kind.startswith("same sign") else "same beginning", target=dict(page=pl[0], row=pl[1], image=P.image(pl[0], pl[1]), span=span(pl)), rows=rows))
            else:                                   # sign stands / sign absent, at a token
                sg = c[2].strip("`$ "); sp = span(pl); toks = P.spans(pl[0], pl[1]); words = [norm(t) for t in P.tokens(pl[0])[pl[1]][1]]
                before = max([s[1] for s, w in list(zip(toks, words))[:pl[2] - 1] if s and w not in ("", "¤")] or [0]) if len(pl) > 2 else 0
                zone = None if sp is None else [min(before, sp[0]), sp[1]]          # from the end of the last word before it (a formula or a dash between them belongs to the zone) to its own end
                signs.append(dict(id=name, page=pl[0], row=pl[1], image=P.image(pl[0], pl[1]), expect=[dict(sign=sg, span=zone)] if "stands" in kind else [], absent=[], absent_at=[dict(sign=sg, span=zone)] if "absent" in kind else []))
    # controls from the transcription of the same pages: a long word that stands in two rows, and one that stands in one
    occ = collections.defaultdict(list)
    for n in sorted(pages):
        for r, (layer, toks) in P.tokens(n).items():
            for k, t in enumerate(toks, 1):
                w = norm(t)
                if len(w) >= 8 and P.spans(n, r)[k - 1] and "?" not in t and "[" not in t:
                    occ[w].append((n, r, k))
    used = {(t["target"]["page"], t["target"]["row"]) for t in find}
    twice = sorted(w for w, o in occ.items() if len({(n, r) for n, r, _ in o}) >= 2); once = sorted(w for w, o in occ.items() if len(o) == 1)
    rnd.shuffle(twice); rnd.shuffle(once)
    for w in twice:
        if sum(t["kind"] == "positive" for t in find) >= a.controls:
            break
        (n, r, k), rest = occ[w][0], [o for o in occ[w][1:] if (o[0], o[1]) != occ[w][0][:2]]
        if (n, r) in used or not rest:
            continue
        n2, r2 = rest[0][:2]; fill = fillers(n2, r2, [w[:3]], 2, {(n, r), (n2, r2)})
        if len(fill) < 2:
            continue
        find.append(dict(id=f"control: '{w}' of p{n} r{r} again in p{n2} r{r2}", kind="positive", target=dict(page=n, row=r, image=P.image(n, r), span=P.spans(n, r)[k - 1]),
                         rows=[dict(row(n2, r2), partners=[P.spans(n2, r2)[o[2] - 1] for o in rest if o[:2] == (n2, r2)])] + [row(n2, x) for x in fill]))
    for w in once:
        if sum(t["kind"] == "negative" for t in find) >= a.controls:
            break
        n, r, k = occ[w][0]; other = [m for m in sorted(pages) if m != n] or [n]
        # H64: a negative control chosen by word (no word of the rows begins with the same three letters) drew the same
        # false "same beginning" from both judges.  Now no word of the three rows may begin with the same letter, or
        # with the same first consonant; words for which a page has no three such rows are passed over.
        clear = lambda n2, r2: not any(begins(t) & begins(w) for t in P.tokens(n2)[r2][1] if norm(t))
        fill = [x for x in fillers(other[0], r, [w[:3]], 99, {(n, r)}) if clear(other[0], x)][:3]
        if (n, r) in used or len(fill) < 3:
            continue
        find.append(dict(id=f"control: '{w}' of p{n} r{r}; no word of the three rows begins with {' or '.join(sorted(begins(w)))}", kind="negative", target=dict(page=n, row=r, image=P.image(n, r), span=P.spans(n, r)[k - 1]), rows=[row(other[0], x) for x in fill]))
    for n in sorted(pages):                         # rows for the signs: the single letters of the formulas of a row, without places
        for r, (layer, toks) in sorted(P.tokens(n).items()):
            if sum(x.get("control") for x in signs if x.get("control")) >= a.controls + 1 or any((x["page"], x["row"]) == (n, r) for x in signs):
                continue
            letters = [ch for t in toks if "$" in t for ch in re.findall(r"(?<![\\A-Za-z])[A-Za-z](?![A-Za-z])", t)]
            if 2 <= len(letters) <= 6 and os.path.exists(P.image(n, r)):
                signs.append(dict(id=f"control: p{n} r{r}, letters of its formulas", page=n, row=r, image=P.image(n, r), expect=[dict(sign=ch, span=None) for ch in letters], absent=[], control=1))
    assert not need, "no word position for " + ", ".join(need) + ": give each as --span " + need[0] + "=FROM-TO"
    assert not os.path.exists(a.out), f"{a.out} exists"
    json.dump(dict(seed=a.seed, note="built by inkcheck.py spec from " + ", ".join(a.pred), find=find, signs=signs), open(a.out, "w"), indent=1, ensure_ascii=False)
    print(f"tasks: {len(find)} ({', '.join(f'{k} {v}' for k, v in sorted(collections.Counter(t['kind'] for t in find).items()))}); rows for signs: {len(signs)}")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("spec"); p.add_argument("out"); p.add_argument("--pages", required=True); p.add_argument("--readings", required=True); p.add_argument("--pred", nargs="+", required=True)
    p.add_argument("--span", action="append", help="a place whose position the chain does not have, as p110r19.18=435-495"); p.add_argument("--seed", type=int, default=0); p.add_argument("--controls", type=int, default=2)
    p.set_defaults(f=cmd_spec)
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("dest"); p.add_argument("names", nargs="+"); p.set_defaults(f=cmd_build)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--show", action="store_true"); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
