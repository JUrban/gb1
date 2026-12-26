#!/usr/bin/env python
"""Find rows elsewhere in the manuscript: where a word is used, where a rule is stated, where a formula of a given
shape stands.  It reads one file beside it, `lecture_rows.bin` (packed; unit, page, row, layer, text: the pages as
read, the same text your units hold), and nothing else.  It finds leads.  It decides nothing: a row it returns is a machine or
expert reading like any other, to be looked at before it is cited.

    python tools/search.py row PAGE ROW            rows that share words or formula shapes with that row and its neighbours
    python tools/search.py words 'Bindung Negation'      rows that hold these words (any inflection)
    python tools/search.py formula '(Ex) A(x) \\vee (Ex) B(x)'     rows with a formula of that shape (the same shape with the same pattern of letters first)
    python tools/search.py open PAGE [FIRST LAST]  the rows of a page as read

Every search prints two lists and keeps them apart: rows on the pages NEAR the one you ask from (up to four pages
away; with `words` and `formula` give `--from PAGE`), and rows ELSEWHERE.  A nearby row is the likelier continuation;
a distant one is where a rule was introduced.  `-n` sets how many rows a list shows (8).  Each call is written to
`search_log.tsv` in your folder, so that it can be counted afterwards which of your citations came from a search.
"""
import argparse, collections, hashlib, math, os, re, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
STOP = set("""der die das des den dem ein eine einer einen einem eines und oder aber auch nicht ist sind war wird werden wir man es er sie
sich so wie als dass daß da hier nun also dann wenn weil denn zu zur zum von vom mit bei für auf aus in im an am nach über unter durch
um bis noch nur schon sehr kann können hat haben sei seien dies diese dieser dieses diesen jede jeder jedes jeden alle allen ob
the and of to in is are for with that this not be as by or on it we""".split())
ENDINGS = ("en", "er", "es", "em", "e", "n", "s")
NEAR = 4


def stem(w):
    w = re.sub(r"[^a-zäöüß]", "", w.lower())
    for e in ENDINGS:
        if w.endswith(e) and len(w) - len(e) >= 4:
            return w[:-len(e)]
    return w


def split_row(text):
    """The words and the formulas of a row as read (`1:word 2:$formula$ ...` or plain text)."""
    text = re.sub(r"(?:(?<=\s)|^)\d{1,3}:", "", text)
    formulas = re.findall(r"\$([^$]+)\$", text)
    words = [stem(w) for w in re.sub(r"\$[^$]+\$", " ", text).split()]
    return [w for w in words if len(w) >= 3 and w not in STOP], formulas


def shape(tex, letters=False):
    r"""The skeleton of a formula: quantifiers, connectives and brackets, every predicate with its arguments one `P`.
    `(x)` is the universal and `(Ex)` the existential sign, as the manuscript writes them.  `\sim` between two
    operands is the equivalence, before an operand the negation.  With `letters`, also the letter each term stands
    for (None for a sign), so that `A & B -> A` and `A & B -> B` can be told apart."""
    t = re.sub(r"\\(?:[,!;: ]|quad|qquad|left|right|displaystyle)", " ", tex)
    t = re.sub(r"\\(?:mathfrak|mathrm|mathcal|mathbf|text)\s*\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"_\{[^{}]*\}|_[A-Za-z0-9]|\^\{[^{}]*\}|\^[A-Za-z0-9]|'", "", t)
    t = re.sub(r"\(\s*E\s*[a-z]\s*\)|\\exists\s*[a-z]", " ∃ ", t)
    t = re.sub(r"(?<![A-Za-z}\)])\(\s*[a-z]\s*\)|\\forall\s*[a-z]", " ∀ ", t)
    t = re.sub(r"([A-Za-zΑ-ω]|\\[A-Za-z]+)\s*\(\s*[a-z0-9](?:\s*,\s*[a-z0-9])*\s*\)", r"\1", t)      # P(x, y) -> P
    for pat, sym in ((r"\\overline|\\bar|\\neg|\\lnot", "¬"), (r"\\lor|\\vee", "∨"), (r"\\&|\\land|\\wedge|&", "∧"),
                     (r"\\to|\\rightarrow|\\supset|\\seq|\\Rightarrow", "→"), (r"\\leftrightarrow|\\equiv|\\Leftrightarrow", "↔"), (r"\\sim", "~"), (r"=", "=")):
        t = re.sub(pat, f" {sym} ", t)
    out = []; names = []
    for tok in re.findall(r"[∃∀¬∨∧→↔=()~]|\\[A-Za-z]+|[A-Za-z]|\d+", t):
        if tok == "~":                                # after an operand it joins two formulas, before one it denies
            out.append("↔" if out and out[-1] in ("P", "v", "n", ")") else "¬"); names.append(None)
        elif tok in "∃∀¬∨∧→↔=()":
            out.append(tok); names.append(None)
        elif tok.startswith("\\") or tok.isalpha():
            out.append("P" if tok[-1].isupper() or tok.startswith("\\") else "v"); names.append(tok)
        else:
            out.append("n"); names.append(tok)
    slim = []; who = []
    for tok, nm in zip(out, names):                   # runs of letters are one term
        if tok in "Pvn" and slim and slim[-1] in "Pvn":
            slim[-1] = "P" if "P" in (tok, slim[-1]) else slim[-1]; who[-1] += nm
        else:
            slim.append(tok); who.append(nm)
    return (slim, who) if letters else slim


def pattern(who):
    """The letters of a formula by first appearance: A & B -> A is (0, 1, 0)."""
    first = {}
    return tuple(first.setdefault(w, len(first)) for w in who if w is not None)


def grams(seq, n=3):
    return {tuple(seq[i:i + n]) for i in range(max(0, len(seq) - n + 1))} or ({tuple(seq)} if seq else set())


def places(big, small):
    return [i for i in range(len(big) - len(small) + 1) if big[i:i + len(small)] == small] if small else []


def contains(big, small):
    return bool(places(big, small))


class Corpus:
    def __init__(self, path):
        self.rows = []
        raw = open(path, "rb").read(); text = (zlib.decompress(raw) if path.endswith(".bin") else raw).decode("utf-8")
        for l in text.split("\n"):
            c = l.split("\t")
            if len(c) >= 5 and c[1].isdigit():
                words, formulas = split_row(c[4]); sw = [shape(f, letters=True) for f in formulas]
                self.rows.append(dict(unit=c[0], page=int(c[1]), row=c[2], layer=c[3], text=c[4], words=words, shapes=[a for a, _ in sw], who=[b for _, b in sw]))
        df = collections.Counter(w for r in self.rows for w in set(r["words"]))
        self.idf = {w: math.log((1 + len(self.rows)) / (1 + n)) for w, n in df.items()}
        self.at = {(r["page"], r["row"]): i for i, r in enumerate(self.rows)}

    def by_words(self, weights, skip=()):
        hits = []
        for i, r in enumerate(self.rows):
            if (r["page"], r["row"]) in skip:
                continue
            s = sum(weights[w] * self.idf.get(w, 0.0) for w in set(r["words"]) if w in weights)
            if s > 0:
                hits.append((s, i))
        return hits

    def by_shape(self, q, skip=(), part=False, who=None):
        """Rows with a formula that holds the shape `q`; with `part`, also rows whose formula is a part of `q` (a row
        asks with its whole formula, and the rule it uses may be one side of it).  A row that holds the shape with the
        letters repeating as in `who` (the letters of `q`) stands before one that holds the shape with other letters."""
        hits = []; qg = grams(q); bare = [t for t in q if t not in "()"]
        if len(bare) < 2:
            return hits
        for i, r in enumerate(self.rows):
            if (r["page"], r["row"]) in skip:
                continue
            best = 0.0
            for s, w in zip(r["shapes"], r["who"]):
                sb = [t for t in s if t not in "()"]; at = places(s, q)
                best = max(best, 3.0 if at else 2.0 if contains(sb, bare) else len(qg & grams(s)) / len(qg) if len(q) >= 3 else 0.0)
                if at and who is not None and len(pattern(who)) >= 2 and any(pattern(w[i:i + len(q)]) == pattern(who) for i in at):
                    best = max(best, 3.5)
                if part and len(sb) >= 4 and (contains(q, s) or contains(bare, sb)):
                    best = max(best, 1.5)
            if best >= 0.5:
                hits.append((best, i))
        return hits

    def show(self, hits, page, n, out):
        near = sorted((h for h in hits if page is not None and abs(self.rows[h[1]]["page"] - page) <= NEAR), key=lambda h: (-h[0], abs(self.rows[h[1]]["page"] - page), h[1]))
        far = sorted((h for h in hits if page is None or abs(self.rows[h[1]]["page"] - page) > NEAR), key=lambda h: (-h[0], h[1]))
        for title, hs in ((f"NEAR (pages {max(1, page - NEAR)} to {page + NEAR})" if page is not None else None, near), ("ELSEWHERE", far)):
            if title is None:
                continue
            out.append(f"## {title}: {len(hs)} row{'s' if len(hs) != 1 else ''}" + (f", the best {n}" if len(hs) > n else ""))
            for s, i in hs[:n]:
                r = self.rows[i]; out.append(f"p. {r['page']} {r['row']} [{r['layer']}] ({s:.1f}) {r['text']}")
        return len(near), len(far)


def main(argv=None, corpus=None, folder=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("what", choices=("row", "words", "formula", "open")); ap.add_argument("args", nargs="+")
    ap.add_argument("--from", dest="page", type=int); ap.add_argument("-n", type=int, default=8); a = ap.parse_args(argv)
    top = folder or os.path.dirname(HERE); first = os.path.join(top, "first.md"); mark = ""
    if os.path.exists(os.path.join(HERE, "NEED_FIRST")):          # a reader writes down its first view before it searches
        body = open(first, encoding="utf-8", errors="replace").read() if os.path.exists(first) else ""
        if len(body.strip()) < 300:
            print("Write first.md first (the claim as you read it, where the argument stops, the alternatives, what you expect elsewhere; at least 300 characters).  See TASK.md.")
            _log(top, ["refused", a.what, "", "", "", ""]); return None
        mark = hashlib.sha256(body.encode()).hexdigest()[:12]
    C = Corpus(corpus or next(f for f in (os.path.join(HERE, "lecture_rows.bin"), os.path.join(HERE, "lecture_rows.tsv")) if os.path.exists(f) or f.endswith(".tsv")))
    out = []; near = far = 0
    if a.what == "open":
        p = int(a.args[0]); lo, hi = (a.args[1], a.args[2]) if len(a.args) >= 3 else ("", "~")
        rows = [r for r in C.rows if r["page"] == p and lo <= r["row"] <= hi]
        out += [f"p. {r['page']} {r['row']} [{r['layer']}] {r['text']}" for r in rows] or [f"no row of page {p} is in the file (a page held back is in no folder)"]
    elif a.what == "row":
        p, row = int(a.args[0]), a.args[1]; row = row if row.startswith("r") else f"r{int(row):02d}"
        if (p, row) not in C.at:
            out.append(f"p. {p} {row} is not in the file")
        else:
            i = C.at[(p, row)]; weights = collections.Counter(); shapes = []
            for j, w8 in ((i, 1.0), (i - 1, 0.5), (i + 1, 0.5)):
                if 0 <= j < len(C.rows) and C.rows[j]["page"] == p:
                    for w in set(C.rows[j]["words"]):
                        weights[w] = max(weights[w], w8)
                    shapes += list(zip(C.rows[j]["shapes"], C.rows[j]["who"])) if j == i else []
            skip = {(p, r["row"]) for r in C.rows if r["page"] == p}
            hits = collections.defaultdict(float)
            for s, k in C.by_words(weights, skip):
                hits[k] += s
            for q, w in shapes:
                for s, k in C.by_shape(q, skip, part=True, who=w):
                    hits[k] += 2 * s
            out.append(f"# rows like p. {p} {row} (its words and formula shapes; the page itself is left out)")
            near, far = C.show([(s, k) for k, s in hits.items()], p, a.n, out)
    elif a.what == "words":
        weights = collections.Counter({stem(w): 1.0 for w in " ".join(a.args).split() if stem(w)})
        # a row that holds more of the words asked for stands before one that holds fewer, whatever their weights
        hits = [(10 * sum(w in C.rows[k]["words"] for w in weights) + min(s, 9.9), k) for s, k in C.by_words(weights)]
        out.append("# rows with: " + " ".join(sorted(weights)) + "  (the number before the point: how many of the words the row holds)")
        near, far = C.show(hits, a.page, a.n, out)
    else:
        q, w = shape(" ".join(a.args), letters=True)
        out.append("# rows with a formula of the shape: " + " ".join(q) + "  (3.5: the shape with the letters repeating as in yours; 3.0: the shape; below: parts of it)")
        near, far = C.show(C.by_shape(q, who=w), a.page, a.n, out)
    print("\n".join(out))
    _log(top, [a.what, " ".join(a.args), str(a.page or ""), str(near), str(far), mark])
    return out


def _log(top, fields):
    try:
        with open(os.path.join(top, "search_log.tsv"), "a", encoding="utf-8") as f:
            f.write("\t".join(fields) + "\n")
    except OSError:
        pass


if __name__ == "__main__":
    main()
