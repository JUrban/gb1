"""Lossless row encodings and template measurements. No references, answers or inference."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re

import choice
import forward2
from choice import require
from qwen_local import ALIAS, PORT, Ask, Server

NOTES = {
    "frame": "For a row with 'frame', substitute each numbered phrase at <> to obtain that reading. ∅ means empty.",
    "replace": "For a numbered option containing → replace the exact words before → in first with those after it. ∅ deletes them. Leave literal rows as written."
}
COSTS = {"pilot": 17113, "fold0": 58695, "fold2": 80953}
SPECIAL = ("<>", "∅", "→")


def common(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def frame(words):
    a = words[0]
    start = min(common(a, w) for w in words)
    end = min(common(a[start:][::-1], w[start:][::-1]) for w in words)
    before = " ".join(a[:start]+["<>"]+a[len(a)-end:])
    return before, [" ".join(w[start:len(w)-end]) or "∅" for w in words]


def occurrences(words, old):
    return [i for i in range(len(words)-len(old)+1) if words[i:i+len(old)] == old]


def replacement(first, option):
    best = " ".join(option)
    if first == option:
        return best
    for i in range(common(first, option)+1):
        for j in range(common(first[i:][::-1], option[i:][::-1])+1):
            old = first[i:len(first)-j]
            if not old or len(occurrences(first, old)) != 1:
                continue
            new = option[i:len(option)-j]
            text = " ".join(old)+" → "+(" ".join(new) or "∅")
            if len(text) < len(best):
                best = text
    return best


def lines(opts, first):
    return [f"  {n}{' first' if s == first else ''} : {s}" for n, s in enumerate(opts, 1)]


def recover(rendered, method):
    """Expand from displayed text alone. Preserve the label associated with every option."""
    body = rendered.split("\n")
    template = None
    if body[0] == "  literal":
        body.pop(0)
        method = "literal"
    if method == "frame" and body[0].startswith("  frame : "):
        template = body.pop(0).split(" : ", 1)[1].split()
        require(template.count("<>") == 1, "wrong slot count")
    result, labels = [], []
    for i, line in enumerate(body, 1):
        m = re.fullmatch(r"  (\d+)( first)? : (.*)", line)
        require(m and m[1] == str(i), "wrong option label")
        x = m[3]
        if template is not None:
            pos = template.index("<>")
            x = " ".join(template[:pos]+([] if x == "∅" else x.split())+template[pos+1:])
        elif method == "replace" and "→" in x:
            require(result and x.count("→") == 1, "wrong replacement")
            a, b = (s.split() for s in x.split("→"))
            first = result[0].split()
            at = occurrences(first, a)
            require(a and b and len(at) == 1, "ambiguous replacement")
            x = " ".join(first[:at[0]]+([] if b == ["∅"] else b)+first[at[0]+len(a):])
        result.append(x)
        labels.append(bool(m[2]))
    return result, labels


def render(opts, method):
    require(method in NOTES and opts and all(isinstance(s, str) and "\n" not in s for s in opts), "bad options")
    original = "\n".join(lines(opts, opts[0]))
    words = [s.split() for s in opts]
    if any(ch in original for ch in SPECIAL) or any(" ".join(w) != s for s, w in zip(opts, words)):
        return ("  literal\n" if method == "replace" and "→" in original else "")+original
    if method == "frame":
        header, parts = frame(words)
        proposed = "\n".join(["  frame : "+header]+lines(parts, parts[0]))
    else:
        parts = [opts[0]]+[replacement(words[0], w) for w in words[1:]]
        proposed = "\n".join(lines(parts, parts[0]))
    encoded = proposed if len(proposed) < len(original) else original
    require(recover(encoded, method) == (opts, [s == opts[0] for s in opts]), "round-trip failure")
    return encoded


def rewrite(job, method):
    first, options, req = job
    body = req["prompt"].split("\n\n")
    changed = Counter()
    seen = set()
    for i, block in enumerate(body):
        if not block.startswith("row "):
            continue
        key = block.split("\n", 1)[0][4:]
        if key not in options:
            continue
        require(key not in seen, "duplicate block")
        seen.add(key)
        head, raw, original = block.split("\n", 2)
        opts = list(options[key].values())
        require(opts[0] == first[key] and original == "\n".join(lines(opts, first[key])), "not a forward row")
        new = render(opts, method)
        require(recover(new, method) == (opts, [s == first[key] for s in opts]), "different choices")
        changed.update(rows=1, options=len(opts), changed_rows=int(len(new) < len(original)))
        body[i] = "\n".join([head, raw, new])
    require(seen == set(options), "missing targets")
    return dict(req, prompt="\n\n".join(body), system=req["system"]+"\n"+NOTES[method]), changed


class SizeOnly(Server):
    def request(self, route, body=None):
        require(route in ("/apply-template", "/tokenize"), "sizing only")
        return super().request(route, body)


def tally(original, compact, coverage):
    require(len(original) == len(compact) > 0 and min(original+compact) > 0, "missing size")
    valid = all(b*100 <= a*105 and b+1536 <= 16384 for a,b in zip(original, compact))
    return dict(coverage, tokens=sum(compact), largest=max(compact), saved=sum(original)-sum(compact),
                longer=sum(b > a for a,b in zip(original, compact)),
                percent_saved=round(100*(1-sum(compact)/sum(original)), 3),
                qualified=valid and 100*sum(compact) <= 85*sum(original))


def measure(packet, later):
    ask = Ask(SizeOnly(PORT, ALIAS), None)
    def size(req):
        _, n, limit = ask.text_size(**req)
        require(limit == 768 and n+1536 <= 16384, "insufficient context")
        return n
    panels = {}
    for name, pages in (("pilot", choice.PILOT), ("fold0", choice.TARGETS), ("fold2", forward2.PAGES)):
        jobs = [forward2.design(later,p) if name == "fold2" else choice.design(packet,p,"forward") for p in pages]
        base = [size(j[2]) for j in jobs]
        require(sum(base) == COSTS[name], "different original prompts")
        d = dict(pages=len(pages), tokens=sum(base), largest=max(base))
        for method in NOTES:
            rendered = [rewrite(j, method) for j in jobs]
            d[method] = tally(base, [size(r) for r, _ in rendered], sum((c for _,c in rendered), Counter()))
        panels[name] = d
    valid = [m for m in NOTES if all(p[m]["qualified"] for p in panels.values())]
    return dict(panels=panels, selected=min(valid, key=lambda m:sum(p[m]["tokens"] for p in panels.values()),
                                           default=None))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--later", type=Path, required=True)
    print(json.dumps(measure(**vars(p.parse_args())), indent=2))
