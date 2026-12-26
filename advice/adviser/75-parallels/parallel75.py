"""Find leads for a scholar question. Local files only. Nothing here edits a reading."""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESERVED = frozenset({25, 45, 64, 85, 91, 113})
PAGES = tuple(n for n in range(1, 126) if n not in RESERVED)
STOP = set(
    """und der die das des den dem ein eine einer einen einem eines ist sind mit wie für dass nicht aber auch von durch nur oder wir haben dann man werden als auf bei einer einem hier zur zum noch sein aus sich kann wird diese diesen diesem also wäre was
the and for one are with that there its which from also has but this when such into their only can have any how will should two about where does have been what our not why then more all each page pages former following after same whether there must given another word formula mark letter read missing written first last second seen outline holds line stroke ink change sign before above without other have between says text variable row question meant would than under over using shown have true might case thus either number
nicht kein keine sei alle ganz ganzes daraus diese jenes dieser solche folgende gilt einer einer seien dasselbe gilt dann habe wir oder wird hierzu ob noch immer not transcribed shorthand ellipsis""".split()
)
# Shared roots, manually specified before the first score. Preserve the word as well.
GLOSSARY = """
infinite infinity infinities unendlich unendlichkeit
finite finit endlich endlichkeit
independent independence independently unabhängig unabhängigkeit
dependent dependence abhängig abhängigkeit
abundant abundance abundanz
inabundant inabundance inabundanz
equivalence equivalent equivalents äquivalenz äquivalent gleichwertig gleichwertigkeit
logical logisch logic logik
lemma hilfssatz hilfsbetrachtung
predicate predicates prädikat prädikate
predicatecalculus prädikatenkalkül
axiom axioms axiome axiomatik postulates postulate
valid validity allgemeingültig allgemeingültigkeit
complete completeness vollständig vollständigkeit
provable derive derivable beweisbar beweisbarkeit ableitbar ableitbarkeit
proof prove proof beweis beweisen
negation negative negated verneinung
implication implies implikation folgerung
disjunction disjunktion disjunktionsglieder
conjunction konjunktion konjunktionsglieder
normal normalform
existence existential existenz seinszeichen
universal allzeichen
distribution distributed distributive verteilung
contradiction inconsistent widerspruch
consistency consistent widerspruchsfreiheit widerspruchsfrei
satisfiable satisfiability erfüllbar erfüllbarkeit
class classes klasse klassen
set sets menge mengen gesamtheit
element elements member members elemente glied glieder
collection collections aggregate aggregates gesamtheiten
system systems systeme
relation relations beziehung beziehungen
function functions funktion funktionen
proposition propositions satz sätze aussage aussagen
definition definitions definitionen
domain domains individuenbereich
identity equality identität gleichheit
oneone injection umkeind umkehrbar
mapping transformation abbildung zuordnung
choice selection auswahl auswahlaxiom
countable enumerable denumerable abzählbar
order ordering ordnung
chain chains kette ketten
cut cuts schnitt schnitte
successor nachfolger
series reihe zahlenreihe
number numbers zahlen zahl anzahl
induction induktion
former previous früherer voriger
"""
ROOTS = {
    v: row.split()[0] for row in GLOSSARY.strip().splitlines() for v in row.split()
}
WORD = re.compile("[a-zäöü]{3,}")
MATH = re.compile(r"\$[^$]*\$")
TAGS = re.compile(r"<sup>\?</sup>|~~.*?~~|<[^>]+>")
REF = re.compile(r"\b(?:page\s+|p\.\s*)0*(\d{1,3})\b", re.I)


def features(text, formulas=True):
    text = TAGS.sub(" ", text)
    seq = []
    for w in WORD.findall(MATH.sub(" ", text).casefold()):
        if w in STOP:
            continue
        base = next(
            (
                v
                for v in [
                    w,
                    w.rstrip("n"),
                    w.rstrip("es"),
                    re.sub("(en|er|es|e|s)$", "", w),
                ]
                if v in ROOTS
            ),
            w,
        )
        seq.append(ROOTS.get(base, w))
    out = [*seq, *["/".join(pair) for pair in zip(seq, seq[1:], strict=False)]]
    if formulas:
        for x in MATH.findall(text):
            x = re.sub(r"\\(?:seq|rightarrow)\b", r"\\to", x)
            x = re.sub(r"\\(?:lor|vee)\b", "∨", x)
            x = re.sub(r"\\(?:mathfrak|fr)(?:\{([A-Z])\}|([A-Z]))", r"\1\2", x)
            x = re.sub(r"\\(?:left|right|quad)\b|\\[,;!]|[{} ]", "", x)
            symbols = re.findall(r"\\[a-z]+|[a-zA-Z0-9()=∨&]", x)
            out += ["$" + " ".join(symbols[i : i + 4]) for i in range(len(symbols) - 3)]
    return out


@dataclass(frozen=True)
class Passage:
    source: str
    page: int | str
    location: str
    text: str


def manuscript(pages):
    for n, lines in pages.items():
        keys = list(lines)
        for i in range(max(1, len(keys) - 3)):
            window = keys[i : i + 4]
            if not window:
                continue
            body = " ".join(lines[r][1] for r in window)
            loc = f"r{window[0]:02}–{window[-1]:02} " + "".join(
                lines[r][0] for r in window
            )
            yield Passage("Bernays", n, loc, body)


class Index:
    """BM25. Distinct by manuscript page or printed book page / section."""

    def __init__(self, passages, formulas=True):
        self.docs = list(passages)
        self.formulas = formulas
        self.post = defaultdict(list)
        counts = [Counter(features(doc.text, formulas)) for doc in self.docs]
        mean = sum(c.total() for c in counts) / len(counts)
        for i, c in enumerate(counts):
            norm = 1.2 * (0.35 + 0.65 * c.total() / mean)
            for w, freq in c.items():
                self.post[w].append((i, 2.2 * freq / (freq + norm)))
        self.idf = {
            w: math.log((len(counts) + 1) / (len(post) + 0.5))
            for w, post in self.post.items()
        }

    def search(self, question, context="", exclude=(), limit=10, source=None):
        weights = Counter(features(question, self.formulas))
        local = Counter(features(context, self.formulas))
        scores = defaultdict(float)
        for w in sorted(weights.keys() | local.keys()):
            if w not in self.idf:
                continue
            factor = (2 * min(weights[w], 2) + min(local[w], 2)) * self.idf[w]
            if w.startswith("$"):
                factor *= 0.28
            for i, tf in self.post[w]:
                scores[i] += factor * tf
        found = []
        seen = set()
        for i in sorted(scores, key=lambda i: (-scores[i], i)):
            doc = self.docs[i]
            key = doc.source, doc.page
            if (source and doc.source != source) or doc.page in exclude or key in seen:
                continue
            seen.add(key)
            found.append(doc)
            if len(found) == limit:
                break
        return found


@dataclass(frozen=True)
class Query:
    key: str
    exclude: tuple[int, ...]
    question: str
    context: str = ""


def context(rows, at):
    ids = [int(x) for x in re.findall(r"r(\d{1,2})", at)]
    return " ".join(
        text for k, (_, text) in rows.items() if any(abs(k - r) <= 1 for r in ids)
    )


def prompt(n, i, fields, pages):
    if n not in PAGES:
        raise ValueError("outside the public experiment")
    if len(fields) < 4 or fields[2].strip() != "argument→ink":
        return None
    return Query(f"{n:03}.{i}", (n,), fields[3], context(pages[n], fields[1]))


def retrieve(ms, bk, q, source=None):
    return ms.search(q.question, q.context, q.exclude), bk.search(
        q.question, q.context, source=source
    )


def render(q, a, b):
    lines = [
        f"# {q.key}   {q.question}",
        "",
        "Search leads only. Check the original formula, scope and ink. A proof supplied from a book is not a transcription.",
        "",
    ]
    for title, hits in [("Other lecture pages", a), ("Books", b)]:
        lines.extend(["## " + title, ""])
        if not hits:
            lines.append("No match.\n")
        for d in hits:
            lines.extend(
                [f"**{d.source} {d.page} {d.location}**", "", "> " + d.text, ""]
            )
    return "\n".join(lines)


def neighbors(exclude):
    return sorted(
        (k for k in PAGES if k not in exclude),
        key=lambda k: (min(abs(k - n) for n in exclude), k),
    )


def blend(q, ms, a):
    """Exploratory. Alternate direct hits, physical neighbours and local hits."""
    near = neighbors(q.exclude)
    local = ms.search("", q.context, q.exclude)
    ranked = []
    for i in range(10):
        for stream in (a, near, local):
            if i >= len(stream):
                continue
            n = stream[i]
            if isinstance(n, Passage):
                n = n.page
            if n not in ranked:
                ranked.append(n)
    return ranked[:10]


def step_queries(lines, exclude):
    """Ask about implicit principles or supplied steps. Ignore check, verdict and answers."""
    for line in lines:
        c = line.split("\t")
        if len(c) < 5 or not re.fullmatch("S[0-9]+", c[0]):
            continue
        if c[3].strip() == "supplied" or c[4].strip() not in ("-", ""):
            question = c[2] + (" " + c[4] if c[4].strip() not in ("-", "") else "")
            yield Query(c[0], exclude, question)


def windows(sections):
    for source, book in sections.items():
        for unit, words in book.items():
            for i in range(0, len(words), 75):
                if i and i + 35 >= len(words):
                    break
                yield Passage(source, unit, f"+{i}", " ".join(words[i : i + 110]))


def original(corpus, pages, ref):
    source, unit = ref.split(":", 1)
    if source == "Bernays":
        return "\n".join(
            f"r{k:02} {tag} {t}" for k, (tag, t) in pages[int(unit)].items()
        )
    if source in corpus["original"]:
        return corpus["original"][source][unit]
    return " ".join(corpus["books"][source][unit])


# Exploratory follow-ups. Keep these out of the primary rank calculation.
TERMS = (
    (r"\bsubstitut(?:ion|e|ing)\b", "Einsetzung"),
    (r"\bformula variables?\b", "Formelvariablen"),
    (r"\bindividual variables?\b", "Individuenvariablen"),
    (r"\bbound (?:letters?|variables?)\b", "gebundenen Variablen"),
    (r"\bfree (?:letters?|variables?)\b", "freien Variablen"),
    (r"\brenam(?:ing|e)\b", "Umbenennung"),
    (r"\b(?:existential|existence) signs?\b", "Seinszeichen"),
    (r"\b(?:universal|all)[ -]signs?\b", "Allzeichen"),
    (r"\bset theory\b", "Mengenlehre"),
    (r"\bfirst (?:order|stage)\b", "ersten Stufe"),
    (r"\bsecond (?:order|stage)\b", "zweiten Stufe"),
)
EX = re.compile(r"\(E[a-z]\)")
OR = re.compile(r"\\(?:lor|vee)\b|∨")
SIGN = re.compile(
    r"existence|existential|quantifier|(?:seins|eins)zeichen|\(E[a-z]\)", re.I
)


def probes(q, pages):
    words = [de for en, de in TERMS if re.search(en, q.question, re.I)]
    if words:
        yield "German terms", " ".join(words)
    if not SIGN.search(q.question + " " + q.context):
        return
    for n in sorted({m + j for m in q.exclude for j in (1, 2)} - set(q.exclude)):
        lines = pages.get(n, {})
        for i, (_, a) in lines.items():
            b = lines.get(i + 1, ("", ""))[1]
            if (
                len(EX.findall(a)) >= 2
                and len(EX.findall(b)) == 1
                and OR.search(a)
                and OR.search(b)
            ):
                # A clue to test, not a derivation. Negating a quantifier also changes the count.
                yield (
                    f"Possible merge of existential signs on p.{n} r{i:02}–{i + 1:02}",
                    r"$(Ex) A(x) \vee (Ex) B(x)$",
                )


def leads(q, pages, ms):
    for why, query in probes(q, pages):
        yield why, query, ms.search(query, exclude=q.exclude, limit=3)


# Post-hoc. Read a very small grammar on numbered Principia displays.
# In this fragment juxtaposition separated by punctuation is conjunction.
def pm_laws(units):
    for unit, text in units.items():
        for label, formula in re.findall(r"(\*\d+·\d+)\.\s+\$(.*?)\$", text, re.S):
            s = re.sub(r"\\(?:vdash|colon|ldotp)\b|\s|[.:]|\\[()]", "", formula)
            s = s.replace(r"(\existsx)", "E").replace("(x)", "U")
            s = s.replace(r"\phix", "A").replace(r"\psix", "B")
            s = s.replace(r"\equiv", "=").replace(r"\supset", ">").replace(r"\lor", "|")
            for sign in ("E", "U"):
                for op in ("", "|"):
                    merged = sign + "A" + op + "B"
                    separate = sign + "A" + op + sign + "B"
                    for left, right, lname, rname in [
                        (merged, separate, "merged", "separate"),
                        (separate, merged, "separate", "merged"),
                    ]:
                        for symbol, meaning in [("=", "iff"), (">", "implies")]:
                            if s == left + symbol + right:
                                yield (
                                    sign,
                                    op or "&",
                                    lname,
                                    meaning,
                                    rname,
                                    unit,
                                    label,
                                )


def law_lines(laws):
    for sign, op, left, rel, right, unit, label in laws:
        yield f"Principia {unit} {label}   {'∃' if sign == 'E' else '∀'} {'∨' if op == '|' else '∧'}   {left} {rel} {right}"


def distribution(q, pages):
    return any(why.startswith("Possible") for why, _ in probes(q, pages)) or bool(
        re.search(
            r"distribution|distributiv|verteilung|disjunktionsglieder|konjunktionsglieder",
            q.question + " " + q.context,
            re.I,
        )
    )


def contrasts(laws):
    return "\n".join(
        [
            "",
            "Quantifier scope parallels. Check the type of the variable.",
            "Merged means Qx(A(x) op B(x)). Separate means (Qx A(x)) op (Qx B(x)).",
            *law_lines(laws),
        ]
    )


def packet(q, pages, ms, a, b, laws, limit=3):
    body = [
        render(q, a[:limit], b[:limit]),
        "Also read the adjacent pages " + " ".join(map(str, neighbors(q.exclude)[:2])),
    ]
    if q.context:
        body.append(
            "Combined reading order " + " ".join(map(str, blend(q, ms, a)[:limit]))
        )
    for why, query, hits in leads(q, pages, ms):
        body.append(f"\n{why}. Try {query}. Check for counterexamples.")
        body.extend(f"* Bernays {d.page} {d.location}" for d in hits[:limit])
    if laws and distribution(q, pages):
        body.append(contrasts(laws))
    return "\n".join(body)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    one = cli.add_mutually_exclusive_group(required=True)
    one.add_argument(
        "--laws",
        action="store_true",
        help="Cross-check quantifier distribution in the historical notation",
    )
    one.add_argument("--ask")
    one.add_argument(
        "--log", type=Path, help="loop.tsv with a pending or past argument→ink question"
    )
    one.add_argument("--steps", type=Path, help="steps.tsv from the argument reader")
    one.add_argument(
        "--open", help="Bernays:74, Russell:p.128 or Dedekind:§89, for example"
    )
    cli.add_argument(
        "--page",
        type=int,
        action="append",
        help="Omit this page from the results. Repeat for a multi-page question.",
    )
    cli.add_argument("--row", help="Context for --ask, e.g. r16")
    cli.add_argument("--book", help="Limit book hits to one source")
    cli.add_argument("--key", help="One step label or log line number")
    cli.add_argument("--limit", type=int, default=3, choices=range(1, 11))
    args = cli.parse_args()
    corpus = json.loads((HERE / "corpus.json").read_text())
    pages = {
        int(n): {int(k): v for k, v in lines.items()}
        for n, lines in corpus["pages"].items()
    }
    if set(pages) != set(PAGES):
        cli.error("Unexpected page list")
    laws = (
        list(pm_laws(corpus["original"]["Principia"]))
        if args.book in (None, "Principia")
        else []
    )
    if args.laws:
        print(contrasts(laws))
        return
    if args.open:
        try:
            print(original(corpus, pages, args.open))
        except (ValueError, KeyError):
            cli.error("No such public source unit")
        return
    if not args.page or not set(args.page) <= set(PAGES):
        cli.error("Supply the public target --page number(s)")
    if args.book and args.book not in corpus["books"]:
        cli.error("Unknown book")
    exclude = tuple(sorted(set(args.page)))
    if args.log:
        if len(exclude) != 1:
            cli.error("One target for a page log")
        queries = (
            prompt(exclude[0], i, line.split("\t")[:4], pages)
            for i, line in enumerate(args.log.read_text().splitlines(), 1)
        )
    elif args.steps:
        queries = step_queries(args.steps.read_text().splitlines(), exclude)
    else:
        queries = [
            Query("ask", exclude, args.ask, context(pages[exclude[0]], args.row or ""))
        ]
    ms = Index(manuscript(pages))
    bk = Index(windows(corpus["books"]), False)
    for q in queries:
        if q is None or (args.key and q.key.split(".")[-1] != args.key):
            continue
        a, b = retrieve(ms, bk, q, args.book)
        print(packet(q, pages, ms, a, b, laws, args.limit))


if __name__ == "__main__":
    main()
