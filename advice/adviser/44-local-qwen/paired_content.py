"""Count-only comparison on linked physical records. No file or inference interface."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re
import unicodedata

from paired_regions import layout, link, require

LAYERS = ("first", "strict")
WORD = re.compile(r"[^\W_]+", re.UNICODE)
METADATA = {"discard", "artifact", "rule", "drawing", "nontext"}
LOCAL_STATUSES = {"read", "context", "validation", "invalid", "length"}


@dataclass(frozen=True)
class Diplomatic:
    """Only diplomatic content. Ancillary labels must already be mapped by the adapter."""
    text: str
    role: str
    confidence: str


@dataclass(frozen=True)
class Local:
    first: str
    strict: str
    status: str


@dataclass(frozen=True)
class Projection:
    literal: str
    words: tuple[str, ...]
    marks: int
    flags: frozenset[str]


def project(text, diplomatic):
    """Collapse each complete math span to one isolated position. Never complete a broken span."""
    require(isinstance(text, str), "non-text value")
    s = unicodedata.normalize("NFC", text)
    flags = set()
    if any(c in s for c in "⟦⟧"):
        flags.add("cancellation")
    if any(c in s for c in "⟨⟩"):
        flags.add("addition")
    if re.search(r"…|\.{3,}|\[\s*\]", s):
        flags.add("gap")
    if re.search(r"\[[^\]]*\?[^\]]*\]", s):
        flags.add("doubt")
    out = []
    if diplomatic:
        math = False
        start = 0
        for i, c in enumerate(s):
            if c != "$":
                if not math:
                    out.append(c)
                continue
            j = i
            while j and s[j-1] == "\\":
                j -= 1
            if (i - j) % 2:
                if not math:
                    flags.add("markup")
                continue
            if math:
                if not s[start:i].strip() or "?" in s[start:i]:
                    flags.add("math")
                out.append("¤")
            else:
                start = i+1
            math = not math
        if math:
            flags.add("math")
        if "¤" in s:
            flags.add("math")
    else:
        if "$" in s:
            flags.add("math")
        out = list(s)
    literal = " ".join("".join(out).replace("¤", " ¤ ").split())
    if any(c in literal for c in "[]{}\\↑") or "~~" in literal:
        flags.add("markup")
    return Projection(literal, tuple(WORD.findall(literal.casefold())), literal.count("¤"), frozenset(flags))


def merge(parts):
    """Parse records first so unmatched dollar signs in two records cannot close one another."""
    return Projection(" ".join(x.literal for x in parts if x.literal),
                      tuple(w for x in parts for w in x.words), sum(x.marks for x in parts),
                      frozenset().union(*(x.flags for x in parts)))


def edits(a, b):
    row = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        above = row
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(above[j-1]+(x != y), above[j]+1, row[-1]+1))
    return row[-1]


def add_component(c, group, regions, local):
    """Both local layers share all exclusions and a common physical component."""
    a = [regions[i] for i in group.regions]
    b = [local[k] for k in group.rows]
    c.update(components=1, proposals=len(b), regions=len(a),
             low_confidence=sum(r.confidence == "low" for r in a),
             context=sum(x.status == "context" for x in b),
             fallback=sum(x.status not in ("read", "context") for x in b))
    nontext = sum(r.role in METADATA for r in a)
    c.update(nontext=nontext)
    ref = merge([project(r.text, True) for r in a if r.role not in METADATA])
    versions = {k: merge([project(getattr(x, k), False) for x in b]) for k in LAYERS}
    flags = set(ref.flags).union(*(p.flags for p in versions.values()))
    if nontext:
        flags.add("nontext")
    for flag in flags:
        c["exclude_"+flag] += 1
    if "math" not in flags and "nontext" not in flags:
        c.update(math_comparable=1, diplomatic_marks=ref.marks)
        for k, x in versions.items():
            c[k+"_marks"] += x.marks
            c[k+"_same_count"] += int(x.marks == ref.marks)
            c[k+"_both_zero"] += int(not x.marks and not ref.marks)
            c[k+"_shortfall"] += max(0, ref.marks-x.marks)
            c[k+"_excess"] += max(0, x.marks-ref.marks)
    if flags:
        c.update(excluded=1, excluded_proposals=len(b), excluded_diplomatic_runs=len(ref.words))
        for k, x in versions.items():
            c["excluded_"+k+"_runs"] += len(x.words)
        return
    c.update(eligible=1, eligible_proposals=len(b), diplomatic_words=len(ref.words))
    distances = {}
    for k, x in versions.items():
        c[k+"_both_blank"] += int(not x.literal and not ref.literal)
        c[k+"_local_blank_only"] += int(not x.literal and bool(ref.literal))
        c[k+"_astra_blank_only"] += int(bool(x.literal) and not ref.literal)
        c[k+"_exact"] += int(bool(x.literal) and x.literal == ref.literal)
        c[k+"_word_exact"] += int(bool(x.words) and x.words == ref.words)
        c[k+"_words"] += len(x.words)
        c[k+"_denominator"] += max(len(ref.words), len(x.words))
        distances[k] = edits(ref.words, x.words)
        c[k+"_edits"] += distances[k]
    change = distances["strict"] - distances["first"]
    c["closer" if change < 0 else "farther" if change > 0 else "tied"] += 1


def compare(rows, geometry, regions, local):
    """The input adapter supplies row and record IDs with explicit nontext disposition."""
    groups = link(rows, geometry)
    require(set(regions) == {x.number for x in geometry} and list(local) == list(rows),
            "different record population or order")
    require(all(x.status in LOCAL_STATUSES and (x.status == "read" or x.first == x.strict)
                for x in local.values()), "invalid fallback")
    require(all(x.role and x.confidence for x in regions.values()), "missing disposition")
    all_groups, singles, supplemental = Counter(), Counter(), Counter()
    for g in groups:
        if not g.rows:
            item = regions[g.regions[0]]
            supplemental.update(regions=1, nontext=int(item.role in METADATA),
                                nonblank=int(item.role not in METADATA and bool(item.text.strip())))
            continue
        add_component(all_groups, g, regions, local)
        if g.kind == "single":
            add_component(singles, g, regions, local)
    for c in (all_groups, singles):
        require(c["eligible"]+c["excluded"] == c["components"] and
                c["eligible_proposals"]+c["excluded_proposals"] == c["proposals"], "lost component")
        require(c["closer"]+c["farther"]+c["tied"] == c["eligible"], "lost paired result")
    require(all_groups["proposals"] == len(rows) and
            all_groups["regions"]+supplemental["regions"] == len(geometry), "lost row or region")
    return dict(layout=layout(groups), all=all_groups, single=singles, supplemental=supplemental)
