"""Estimate which already-reviewed rows need an unprompted reading. No reference input."""

from math import exp


def confidence(items):
    values = [float(c["sure"]) for c in items if c.get("sure") is not None]
    return [len(items), 100 - min(values, default=100), sum(v < 75 for v in values)]


def text_features(strings, words, distance, changes, checks):
    first, final = strings[0], strings[3]
    a, t, g, f, b = [words(s) for s in strings]
    n = len(f)
    return [
        n,
        len(a),
        len(t),
        len("".join(f)),
        len("".join(a)),
        len("".join(t)),
        int(not f),
        int("„ „" in final),
        final.count("¤"),
        first.count("¤"),
        final.count("⟨"),
        int(any(c.isdigit() for c in final)),
        distance(a, f),
        distance(t, f),
        distance(a, t),
        distance(t, g),
        distance(f, b),
        max(len(a) - n, 0),
        max(len(t) - n, 0),
        *confidence(changes),
        *confidence(checks),
        sum(c.get("kind") == "conjecture" for c in changes),
        sum(c.get("verdict") == "unsure" for c in checks),
        sum(c.get("verdict") == "reverted" for c in checks),
    ]


def add_geometry(text, geom):
    # count separated groups in excess of proposed words and formula regions
    f = text[0] + text[8]
    return [
        *text,
        *geom,
        *[max(0, m - f) for m in geom[:3]],
        *[max(0, f - m) for m in geom[:3]],
    ]


def predict(model, x):
    return exp(
        model["bias"] + sum(a * b for a, b in zip(model["weights"], x, strict=True))
    )


def before(text):
    """Only fields available before the image reader is invoked."""
    # The character and word counts of the first and strict text readings,
    # formula count in the first, distances first->text and text->best,
    # confidence of the text changes and number marked conjectural.
    return [text[i] for i in [1, 2, 4, 5, 9, 14, 15, 19, 20, 21, 25]]
