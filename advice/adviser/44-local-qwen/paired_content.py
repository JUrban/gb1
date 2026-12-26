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
# Canonical roles after mapping by the input adapter. Never turn arbitrary reader text into a key.
EDITORIAL = {"cancellation", "addition"}
ROLES = METADATA | EDITORIAL | {"body", "heading", "number", "margin", "formula", "label", "other_text"}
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
    if re.search(r"\[\s*(?:…|\.{3,})?\s*\]", s):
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
    if re.search(r"…|\.{3,}", literal):
        flags.add("gap")
    # Recognized gap and doubt brackets are editorial, not unknown markup.
    rest = re.sub(r"\[([^\[\]]*\?[^\[\]]*|\s*(?:…|\.{3,})?\s*)\]", r"\1", literal)
    if any(c in rest for c in "[]{}\\↑") or "~~" in literal:
        flags.add("markup")
    return Projection(literal, tuple(w.casefold() for w in WORD.findall(literal)), literal.count("¤"), frozenset(flags))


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
    flags.update(r.role for r in a if r.role in EDITORIAL)
    if nontext:
        flags.add("nontext")
    for flag in flags:
        c["exclude_"+flag] += 1
    # A missing span or unsupported markup could hide a formula even when both counts are zero.
    if not flags.intersection({"math", "nontext", "gap", "markup"}):
        c.update(math_comparable=1, diplomatic_marks=ref.marks)
        for k, x in versions.items():
            c[k+"_marks"] += x.marks
            c[k+"_same_count"] += int(x.marks == ref.marks)
            c[k+"_both_zero"] += int(not x.marks and not ref.marks)
            c[k+"_shortfall_components"] += int(x.marks < ref.marks)
            c[k+"_excess_components"] += int(x.marks > ref.marks)
            c[k+"_shortfall"] += max(0, ref.marks-x.marks)
            c[k+"_excess"] += max(0, x.marks-ref.marks)
    if flags:
        c.update(excluded=1, excluded_proposals=len(b), excluded_diplomatic_runs=len(ref.words))
        for k, x in versions.items():
            c["excluded_"+k+"_runs"] += len(x.words)
        return
    c.update(eligible=1, eligible_proposals=len(b), diplomatic_words=len(ref.words))
    distances, lengths = {}, {}
    for k, x in versions.items():
        c[k+"_both_blank"] += int(not x.literal and not ref.literal)
        c[k+"_local_blank_only"] += int(not x.literal and bool(ref.literal))
        c[k+"_astra_blank_only"] += int(bool(x.literal) and not ref.literal)
        c[k+"_exact"] += int(bool(x.literal) and x.literal == ref.literal)
        c[k+"_word_exact"] += int(bool(x.words) and x.words == ref.words)
        c[k+"_words"] += len(x.words)
        lengths[k] = max(len(ref.words), len(x.words))
        c[k+"_denominator"] += lengths[k]
        distances[k] = edits(ref.words, x.words)
        c[k+"_edits"] += distances[k]
    # Compare ratios exactly. A word-empty pair has zero distance and no pooled weight.
    change = (distances["strict"] * max(1, lengths["first"])
              - distances["first"] * max(1, lengths["strict"]))
    raw = distances["strict"] - distances["first"]
    c["raw_closer" if raw < 0 else "raw_farther" if raw > 0 else "raw_tied"] += 1
    c["closer" if change < 0 else "farther" if change > 0 else "tied"] += 1


def compare(rows, geometry, regions, local):
    """The input adapter supplies row and record IDs with explicit nontext disposition."""
    rows, geometry = list(rows), list(geometry)
    groups = link(rows, geometry)
    require(all(type(i) is int for i in (*regions, *local)), "non-integer content ID")
    require(set(regions) == {x.number for x in geometry} and list(local) == list(rows),
            "different record population or order")
    require(all(x.status in LOCAL_STATUSES and (x.status == "read" or x.first == x.strict)
                for x in local.values()), "invalid fallback")
    require(all(x.role in ROLES and x.confidence in {"high", "medium", "low"}
                and isinstance(x.text, str) for x in regions.values()), "unmapped disposition")
    all_groups, singles, supplemental = Counter(), Counter(), Counter()
    for g in groups:
        if not g.rows:
            item = regions[g.regions[0]]
            visible = int(item.role not in METADATA and bool(item.text.strip()))
            supplemental.update(regions=1, nontext=int(item.role in METADATA), nonblank=visible)
            supplemental["role_"+item.role] += 1
            supplemental["nonblank_"+item.role] += visible
            continue
        add_component(all_groups, g, regions, local)
        if g.kind == "single":
            add_component(singles, g, regions, local)
    for c in (all_groups, singles):
        require(c["eligible"]+c["excluded"] == c["components"] and
                c["eligible_proposals"]+c["excluded_proposals"] == c["proposals"], "lost component")
        require(c["closer"]+c["farther"]+c["tied"] == c["eligible"], "lost paired result")
        for k in LAYERS:
            require(c[k+"_same_count"] + c[k+"_shortfall_components"] + c[k+"_excess_components"]
                    == c["math_comparable"], "lost formula comparison")
    require(all_groups["proposals"] == len(rows) and
            all_groups["regions"]+supplemental["regions"] == len(geometry), "lost row or region")
    return dict(layout=layout(groups), all=all_groups, single=singles, supplemental=supplemental)
