"""Combine frozen readings without an answer key. A gap can also be left open."""

import itertools
import re
from collections import Counter
from difflib import SequenceMatcher


def spans(left, right):
    """Offer either side between runs of identical words in a single row."""
    for tag, a, b, c, d in SequenceMatcher(
        None, left, right, autojunk=False
    ).get_opcodes():
        yield (left[a:b],) if tag == "equal" else (left[a:b], right[c:d])


def bridge(primary, donor, words):
    """Fill just one explicit unknown between two agreed, locally unique anchors.

    Inputs are the row strings from the two adapters. Outputs are word tokens,
    number of gaps filled and number of gap marks. Keep punctuation and math
    out of the score as in score1927, but never use a formula as a bridge.
    """
    raw = re.split(r"(⟨\?⟩)", primary)
    gaps = len(raw) // 2
    original = words(primary)
    if not gaps or "¤" in primary or "¤" in donor or "⟨" in donor:
        return original, 0, gaps
    seq = [w for k, x in enumerate(raw) for w in ([None] if k % 2 else words(x))]
    if [x for x in seq if x] != original:
        return original, 0, gaps  # a mark inside a token
    other = words(donor)
    here, there = Counter(seq), Counter(other)
    out, n = [], 0
    for i, t in enumerate(seq):
        if t:
            out.append(t)
        elif 0 < i < len(seq) - 1:
            a, b = seq[i - 1], seq[i + 1]
            if a and b and all(here[x] == there[x] == 1 for x in (a, b)):
                j = other.index(a)
                if other.index(b) == j + 2:
                    out.append(other[j + 1])
                    n += 1
    return out, n, gaps


def distance(a, b):
    # Levenshtein, applied to normalised word spellings here, independent of scorer.
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        now = [i]
        for j, y in enumerate(b, 1):
            now.append(min(now[-1] + 1, prev[j] + 1, prev[j - 1] + (x != y)))
        prev = now
    return prev[-1]


def shortlist(key, readings, neighborhood, k=5):
    """Alternative long spellings from the same passage. No reference argument."""
    # readings[(page,row)] -> list of word sequences. Only one fold at a time.
    seen = {w for row in readings[key] for w in row}
    forms = seen | {a + b for row in readings[key] for a, b in itertools.pairwise(row)}
    sources = {}
    for q in sorted(neighborhood):
        for row in readings[q]:
            for w in row:
                if len(w) >= 6 and w not in seen:
                    sources.setdefault(w, set()).add(q)

    def quality(w):
        gap = min(
            (distance(w, x) / max(len(w), len(x)) for x in forms if len(x) >= 3),
            default=1,
        )
        return (gap, -len(sources[w]), w)

    return (
        [
            (w, sorted(sources[w]), quality(w)[0])
            for w in sorted(sources, key=quality)[:k]
        ]
        if forms
        else []
    )


def copy_control(final, hints):
    """Deliberately simple comparison. Only replace a unique similar token."""
    if not hints or hints[0][2] > 0.20:
        return final
    suggestion, _, d = hints[0]
    matches = [
        i
        for i, t in enumerate(final)
        if distance(t, suggestion) / max(len(t), len(suggestion)) == d
    ]
    if len(matches) != 1:
        return final
    i = matches[0]
    return [*final[:i], suggestion, *final[i + 1 :]]
