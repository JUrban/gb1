from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from xml.sax.saxutils import escape
from pathlib import Path
import re
import argparse

parser = argparse.ArgumentParser(description="Rebuild the illustrated first review")
parser.add_argument("repo", type=Path)
parser.add_argument("pdf", type=Path)
args = parser.parse_args()
if args.pdf.exists():
    parser.error("Choose a fresh output file")
for name, folder, file in [
    ("Text", "open-sans", "OpenSans"),
    ("Ser", "noto", "NotoSerif"),
    ("Code", "liberation", "LiberationMono"),
]:
    for suf in ("Regular", "Italic", "Bold", "BoldItalic"):
        pdfmetrics.registerFont(
            TTFont(
                name + suf,
                "/usr/share/fonts/truetype/" + folder + "/" + file + "-" + suf + ".ttf",
            )
        )
    pdfmetrics.registerFontFamily(
        name + "Regular",
        normal=name + "Regular",
        bold=name + "Bold",
        italic=name + "Italic",
        boldItalic=name + "BoldItalic",
    )
src = [""] + Path(__file__).with_name("Bernays.md").read_text().replace(
    "−", "-"
).splitlines()
W, H = 610, 855
a = 47
D = W - 2 * a
ink = "#172F40"
muted = "#465E6A"
accent = "#016F6B"
rust = "#AB4827"
pale = "#E9F4F1"
col = colors.HexColor
c = canvas.Canvas(str(args.pdf), pagesize=(W, H))
c.setTitle("Reading Bernays one outline at a time")
c.setAuthor("Research notes for JUrban/gb1")


def line(x, y, x1, y1, color, weight=1):
    c.setLineWidth(weight)
    c.setStrokeColor(col(color))
    c.line(x, y, x1, y1)


def string(x, y, txt, font="TextRegular", size=10, color=ink, right=False):
    c.setFillColor(col(color))
    c.setFont(font, size)
    (c.drawRightString if right else c.drawString)(x, y, txt)


def box(x, y, w, h, clr):
    c.setFillColor(col(clr))
    c.rect(x, y, w, h, fill=1, stroke=0)


def rich(s):
    s = escape(s)
    s = re.sub(r"\[(.*?)\]\((.*?)\)", r'<a href="\2" color="' + accent + r'">\1</a>', s)
    s = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.*?)\*", r"<i>\1</i>", s)
    s = re.sub(
        r"`(.*?)`", r'<font name="CodeRegular" color="' + accent + r'">\1</font>', s
    )
    return s


def para(s, size=10.6, leading=None, font="TextRegular", color=ink, align=0):
    return Paragraph(
        rich(s),
        ParagraphStyle(
            "s",
            fontName=font,
            textColor=col(color),
            fontSize=size,
            leading=leading or size * 1.41,
            alignment=align,
            splitLongWords=True,
        ),
    )


def header(n, tag, title, size=10.6):
    global y, fs, num
    num = n
    fs = size
    box(a, H - 37, 17, 5, accent)
    string(a + 24, H - 37, "BERNAYS    /    GABELSBERGER", "TextBold", 8.4)
    string(W - a, H - 37, tag.upper(), "TextBold", 8.4, accent, True)
    line(a, H - 49, W - a, H - 49, "#BCCFCD", 0.65)
    y = H - 68
    if title:
        write(title, sz=22.3, font="SerBold", lead=28, after=15)
    line(a, 42, W - a, 42, "#BCCFCD", 0.65)
    string(
        a,
        25,
        "JUrban/gb1     /     5b2c284     /     Research notes",
        size=8.5,
        color=muted,
    )
    string(W - a, 25, f"{n:02d}    /    11", "TextBold", 8.5, accent, True)
    c.bookmarkPage("p" + str(n))
    c.addOutlineEntry(tag, "p" + str(n))


def write(s, sz=None, font="TextRegular", color=ink, after=9, lead=None, bullet=False):
    global y
    w = D - 14 * bullet
    p = para(s, sz or fs, lead, font, color)
    _, h = p.wrap(w, 1000)
    if bullet:
        box(a + 1, y - 10, 4, 4, accent)
    y -= h
    p.drawOn(c, a + 14 * bullet, y)
    y -= after


def tbl(i):
    global y
    rows = []
    start = i
    wr = {
        13: [0.45, 0.24, 0.31],
        35: [0.46, 0.2, 0.17, 0.17],
        51: [0.39, 0.31, 0.3],
        71: [0.34, 0.19, 0.24, 0.23],
        84: [0.56, 0.18, 0.26],
        181: [0.09, 0.42, 0.49],
    }[i]
    while i < len(src) and src[i].startswith("|"):
        if i != start + 1:
            vals = [s.strip() for s in src[i].strip("|").split("|")]
            cells = [
                para(
                    s,
                    9 if start != 181 else 9.35,
                    12.1 if start != 181 else 13.2,
                    "TextBold" if not rows else "TextRegular",
                    "#ffffff" if not rows else ink,
                    0 if j == 0 or start == 181 else 2,
                )
                for j, s in enumerate(vals)
            ]
            rows.append(cells)
        i += 1
    padding = {71: 3, 84: 3, 181: 6}.get(start, 5)
    tab = Table(rows, [r * D for r in wr])
    tab.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), padding),
                ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("BACKGROUND", (0, 0), (-1, 0), col(ink)),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [col("#F0F6F5"), col("#FAFCFB")]),
                ("LINEBELOW", (0, 1), (-1, -1), 0.3, col("#C6DCD8")),
            ]
        )
    )
    _, h = tab.wrap(D, 1000)
    y -= h
    tab.drawOn(c, a, y)
    y -= 12
    return i


def pages(i, j):
    global y
    while i <= j:
        l = src[i]
        if l.startswith("|"):
            i = tbl(i)
            continue
        if l.startswith("```"):
            box(a, y - 105, D, 105, pale)
            for k, ln in enumerate(src[i + 1 : i + 8]):
                string(a + 14, y - 17 - 12.5 * k, ln, "CodeRegular", 9.55)
            i += 9
            y -= 119
            continue
        if l.startswith("#"):
            y -= 4
            write(
                l.strip("# "), sz=14, font="SerBold", lead=18.2, color=accent, after=7
            )
        elif l.startswith("* "):
            write(l[2:], bullet=True, after=7)
        elif l:
            write(l)
        i += 1


def end():
    print(num, round(y - 47, 1), "spare")
    c.showPage()


def examples(groups, small, caption):
    global y
    line(a, y, W - a, y, "#A7C6C1", 0.7)
    h = small * 96
    step = D / len(groups)
    for k, (label, i, ids) in enumerate(groups):
        x = a + k * step
        string(x, y - 15, label, "TextBold", 9.5, accent)
        for jj, (j, pg) in enumerate(ids):
            dx = x + jj * step / len(ids)
            dy = y - 19 - h
            c.saveState()
            p = c.beginPath()
            p.rect(dx, dy, 142 * small, h)
            c.clipPath(p, stroke=0)
            c.drawImage(
                str(args.repo / f"edition/outlines/sheet_{i // 30 + 1:02}.jpg"),
                dx - (194 + j * 150) * small,
                dy - (3000 - (i % 30) * 100 - 98) * small,
                1390 * small,
                3000 * small,
            )
            c.restoreState()
            string(dx, dy - 8, "p. " + str(pg), "TextRegular", 7.4, muted)
    y -= h + 34
    write(caption, sz=8.4, color=muted, after=13)


def bars(title, items):
    global y
    y -= 4
    string(a, y - 12, title, "TextBold", 9, accent)
    y -= 21
    for i, (l, v) in enumerate(items):
        string(a, y - 12, l, "TextRegular", 9)
        box(a + 171, y - 11, 292, 6, "#E7EDEB")
        box(a + 171, y - 11, 292 * v / 100, 6, accent if i != 0 else rust)
        string(W - a, y - 12, "%.1f%%" % v, "TextBold", 9, ink, True)
        y -= 20
    y -= 8


header(1, "Recommendation", "")
write(src[1].strip("# "), sz=25, lead=31, font="SerBold", after=6)
write(src[3], sz=10, color=accent, after=16)
examples(
    [
        ("Formel", 9, [(2, 120), (3, 68), (5, 12)]),
        ("Formeln", 12, [(1, 61), (3, 41), (4, 16)]),
    ],
    0.57,
    "Bernays’s singular and plural forms on six training pages. Source images from the first gb1 outline sheet.",
)
pages(5, 24)
end()
header(2, "Visual retrieval", "Can an outline retrieve a related word?")
pages(27, 28)
pages(31, 42)
bars(
    "FAMILY RETRIEVAL AMONG THE FIRST FIVE TYPES",
    [
        ("Geometry alone", 14.7),
        ("One example per spelling", 62.6),
        ("All available examples", 78.1),
    ],
)
pages(43, 46)
end()
header(3, "Inflection", "Which endings can the ink decide?", 10.45)
examples(
    [
        ("identisch", 46, [(4, 84), (5, 94)]),
        ("identische", 65, [(0, 17), (6, 100)]),
        ("identischen", 106, [(1, 21), (3, 16)]),
    ],
    0.56,
    "Selected training-page crops from gb1 sheets 2, 3 and 4. Each label is the expert expansion.",
)
pages(49, 64)
end()
header(4, "Training data", "How much usable supervision is there?", 10.15)
pages(67, 94)
end()
header(5, "Diagnosis", "Where are promising readings lost?", 11.1)
pages(99, 101)
y -= 3
box(a, y - 107, D, 107, pale)
string(
    a + 12,
    y - 17,
    "ILLUSTRATIVE EXAMPLE     /     A SWITCH AT A SHARED WORD",
    "TextBold",
    8.6,
    accent,
)
for n, (lab, r) in enumerate(
    [
        ("Candidate 1", "die Formel ist ableitbar"),
        ("Candidate 2", "eine Formel ist identisch"),
        ("Possible join", "die Formel ist identisch"),
    ]
):
    string(a + 12, y - 39 - 19 * n, lab, "TextBold", 9.5)
    string(a + 107, y - 39 - 19 * n, r, "CodeRegular", 10)
string(
    a + 12,
    y - 95,
    "A joined reading still needs verification against the image.",
    "TextItalic",
    8.8,
    muted,
)
y -= 124
pages(103, 108)
end()
header(6, "Proposal model", "Bring the word bank into decoding", 11.1)
pages(111, 113)
y -= 8
for i, (k, title, desc) in enumerate(
    [
        ("01", "Find spans", "Space peaks and ink minima"),
        ("02", "Retrieve outlines", "Off-page examples and families"),
        ("03", "Verify readings", "Local pixels and full-line CTC"),
    ]
):
    x = a + i * 175
    box(x, y - 70, 165, 70, pale)
    string(x + 9, y - 16, k, "TextBold", 9, rust)
    string(x + 9, y - 35, title, "TextBold", 10.7)
    string(x + 9, y - 54, desc, "TextRegular", 8.3, muted)
y -= 88
pages(115, 118)
end()
header(7, "Realizations and spans", "Learn which forms Bernays distinguishes", 10.2)
pages(121, 138)
write(
    "Learn word boundaries and formula extent jointly",
    sz=14,
    font="SerBold",
    color=accent,
    after=7,
)
pages(141, 146)
end()
header(8, "Training strategy", "Get more information per label", 11)
pages(149, 149)
bars(
    "FORMS RETAINED IN THE PUBLIC BANK PROXY",
    [
        ("One occurrence", 100 * 283 / 694),
        ("Two occurrences", 100 * 145 / 232),
        ("Three to nine", 100 * 276 / 316),
        ("Ten or more", 100 * 102 / 104),
    ],
)
pages(151, 156)
end()
header(9, "Research bets", "Four higher-risk experiments", 10.85)
pages(159, 176)
end()
header(10, "Experimental design", "How to decide whether it works", 10.05)
pages(179, 196)
end()
header(11, "Human performance", "What counts as human level?", 10.75)
pages(197, 204)
fs = 9.95
pages(205, 210)
end()
c.save()
