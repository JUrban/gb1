"""Printed logic/mathematics text -> the conventions of the lecture notes: a formula or a single letter
used as a sign becomes the placeholder ¤, "z. B." -> "zb", "d. h." -> "dh", "u. s. w." -> "usw" ..."""
import re
ABB = [(r"\bz\.?\s?B\.", "zb"), (r"\bd\.\s?h\.", "dh"), (r"\bu\.\s?s\.\s?[wf]\.", "usw"), (r"\busw\.", "usw"), (r"\bbzw\.", "bzw"), (r"\bresp\.", "resp"),
       (r"\bu\.\s?a\.", "ua"), (r"\bvgl\.", "vgl"), (r"\bd\.\s?i\.", "das ist"), (r"\bsog\.", "sog"), (r"\bNr\.", "nr"), (r"\bS\.\s?(\d)", r"seite \1"),
       (r"\bm\.\s?a\.\s?W\.", "mit anderen worten"), (r"\bevtl?\.", "evt"), (r"\bdaß\b", "dass"), (r"\bfo\b", "so"), (r"\bjo\b", "so"), (r"\bift\b", "ist")]
ABB = [(re.compile(a, re.I if a not in (r"\bS\.\s?(\d)",) else 0), b) for a, b in ABB]
MATH = re.compile(r"[=+<>^|\\_∈≠≤≥∧∨¬→↔∀∃×·∪∩⊂∑∏√∞*~{}\[\]#$%&/@°²³¹\u0370-\u03ff\u2070-\u209f\u2200-\u22ff\u2190-\u21ff]")
CORE = re.compile(r"^([(„“\"»«'‚]*)(.*?)([.,:;!?)“”\"»«'’…]*)$", re.S)
def ismath(c):
    if not c: return False
    if c == "¤": return True
    if re.fullmatch(r"[A-Za-z]['’]*", c): return True
    if MATH.search(c): return not re.fullmatch(r"[A-Za-zÄÖÜäöüß]{3,}(/[A-Za-zÄÖÜäöüß]{3,})+", c)
    if re.search(r"\d", c) and re.search(r"[A-Za-z]", c): return len(c) < 8 or not re.search(r"[a-zäöü]{4,}", c)
    if re.fullmatch(r"[A-Za-z]{1,2}\(.*", c) or re.fullmatch(r"\(?[A-Za-z](,[A-Za-z])+\)?", c): return True
    if re.fullmatch(r"[bcdfghjklmnpqrstvwxz]{2,3}", c): return c not in ("zb", "dh", "zt", "bzw", "vgl", "nr", "st", "sc")
    return False
def clean(text):
    for a, b in ABB: text = a.sub(b, text)
    out = []
    for ln in text.split("\n"):
        o, num = [], False
        for t in ln.split():
            a, c, z = CORE.match(t).groups()
            dash = c in ("-", "—", "–")
            if dash and o and o[-1] == "¤": o[-1] = "¤ "; continue
            if ismath(c) or (c.isdigit() and o and o[-1] in ("¤", "¤ ")):
                pre = a.replace("(", "") if not ")" in z else a
                if o and o[-1] in ("¤", "¤ ") and not pre: o.pop()
                z2 = z if "(" in a or "(" not in c else z.replace(")", "")
                if pre: o.append(pre)
                o.append("¤")
                if z2: o.append(z2)
            else: o.append(t)
        out.append(" ".join(x.strip() for x in o))
    return "\n".join(out)
if __name__ == "__main__":
    import glob, random, sys
    random.seed(1)
    for f in ("hausdorff_mengenlehre", "dedekind_zahlen", "hilbert_geometrie", "weyl_kontinuum"):
        t = clean(open(f"/project/data/agents/logic_texts/text/{f}.txt").read()); i = random.randrange(len(t) - 600); print("==", f, t[i:i + 450].replace("\n", " "))
