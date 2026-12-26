#!/usr/bin/env python
"""A sheet for a human reader of the script: places of the 1929/30 manuscript where two machine judges of different make
were asked which of two words an outline shows (annotations/outline_judge, notebook H19 and H20).

    python scripts/human_check_2930.py [OUT_DIR]        (default reports/human_check_2930)

Chosen by rule from the published keys and answers: every place where the two judges decided differently, and a seeded
draw (seed 26) of ten places where both chose the machine reading's word and ten where both chose the transcription's.
Places that differ only in word division and the one place whose pairing is at fault are left out.  For each place a
sheet shows the row with its neighbours (data/lines, cut from the photographs) and the outline sheet the judges saw.
The key is written apart from the kit, to annotations/outline_judge/human_check_2930_key.tsv.
Nothing here is new evidence; it is the form in which a person can check the two judges."""
import collections, json, os, random, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D = f"{ROOT}/annotations/outline_judge"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/reports/human_check_2930"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def read(path):
    A = {}
    for ln in open(path, encoding="utf-8"):
        f = ln.rstrip("\n").split("\t")
        if len(f) >= 3 and f[0].strip().isdigit():
            c = re.sub(r"\D", "", f[2]); A[int(f[0])] = (f[1].strip(), int(c) if c else 0)
    return A


def places():
    P = []
    for name, folders in (("set_a", ("r0", "r1", "r2")), ("set_b", ("h0", "h1", "h2", "h3"))):
        K = {it["id"]: it for it in json.load(open(f"{D}/KEY_{name}.json", encoding="utf-8"))}
        div = set(json.load(open(f"{D}/set_b_word_division.json"))) if name == "set_b" else set()
        for j in folders:
            so, op = read(f"{D}/{name}/judge_{j}/answers.tsv"), read(f"{D}/{name}/judge_{j}/answers_opus.tsv")
            for n in sorted(op):
                it = K[f"{j}-{n:02d}"]
                if it["kind"] == "control" or it["id"] == "r1-19" or it["id"] in div:
                    continue
                r = {w: it["role"].get(a[n][0], "unresolved") for w, a in (("opus", op), ("sol", so))}
                P.append(dict(it, set=name, folder=j, n=n, opus=r["opus"], sol=r["sol"], opus_cert=op[n][1], sol_cert=so[n][1]))
    return P


def main():
    P = places(); rnd = random.Random(26)
    differ = [p for p in P if {p["opus"], p["sol"]} == {"reading", "reference"}]
    both_c = [p for p in P if p["opus"] == p["sol"] == "reading"]; both_t = [p for p in P if p["opus"] == p["sol"] == "reference"]
    pick = differ + rnd.sample(sorted(both_c, key=lambda p: p["id"]), 10) + rnd.sample(sorted(both_t, key=lambda p: p["id"]), 10)
    rnd.shuffle(pick)
    os.makedirs(f"{OUT}/sheets", exist_ok=True); f1, f2 = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 20); W = 1500
    rows_md = [f"# {len(pick)} places of the 1929/30 manuscript: which word does the outline show?", "", "Instructions: [README.md](README.md).  Write your answers into `answers.tsv`.", "",
               "| no. | page | row | outline no. | A | B | sheet |", "|---|---|---|---|---|---|---|"]
    key = ["no.\tthe machine reading's word\tthe transcription's word\tOpus judge chose\tcertainty\tindependent reader chose\tcertainty\tset and sheet of the judges"]
    ans = ["# Before you start, please say here whether you have read this repository's reports or the transcription of these pages: ", "no.\tyour choice (A, B, neither, cannot tell)\tyour own reading, if neither\tremark"]
    for q, p in enumerate(pick, 1):
        ims = []
        for dr, lab in ((-1, "row above"), (0, "THE ROW"), (1, "row below")):
            f = f"{ROOT}/data/lines/p{p['page']:03d}/l{p['row'] + dr:02d}.png"
            if os.path.exists(f):
                im = ImageOps.invert(Image.open(f).convert("L")); s = min(W - 40, im.width * 2) / im.width; ims.append((lab, im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)))
        sheet = Image.open(f"{D}/{p['set']}/judge_{p['folder']}/items/{p['n']:02d}.png").convert("L")
        if sheet.width > W - 40: sheet = sheet.resize((W - 40, int(sheet.height * (W - 40) / sheet.width)), Image.LANCZOS)
        H = 70 + sum(30 + im.height + 10 for _, im in ims) + 50 + sheet.height + 20
        can = Image.new("L", (W, H), 255); d = ImageDraw.Draw(can); y = 14
        d.text((20, y), f"Place {q:02d}:  page {p['page']}, row {p['row']}, outline no. {p['nth']} of {p['of']} from the left      A = {p['cand']['A']}      B = {p['cand']['B']}", font=f1, fill=0); y += 56
        for lab, im in ims:
            d.text((20, y), lab, font=f2, fill=90); y += 30; can.paste(im, (20, y))
            if lab == "THE ROW": d.rectangle((14, y - 4, 26 + im.width, y + im.height + 4), outline=0, width=2)
            y += im.height + 10
        d.text((20, y + 10), "The outline as the judges saw it, with outlines of this hand labelled from other pages:", font=f2, fill=90); y += 50
        can.paste(sheet, (20, y)); can.convert("RGB").save(f"{OUT}/sheets/{q:02d}.jpg", quality=88)
        rows_md.append(f"| {q:02d} | {p['page']} | {p['row']} | {p['nth']} of {p['of']} | {p['cand']['A']} | {p['cand']['B']} | [sheets/{q:02d}.jpg](sheets/{q:02d}.jpg) |")
        lab = {v: k for k, v in p["role"].items()}; ch = lambda r: lab.get(r, "undecided")
        key.append(f"{q:02d}\t{lab['reading']}\t{lab['reference']}\t{ch(p['opus'])}\t{p['opus_cert']}\t{ch(p['sol'])}\t{p['sol_cert']}\t{p['set']} judge_{p['folder']} {p['n']:02d}")
        ans.append(f"{q:02d}\t\t\t")
    open(f"{OUT}/places.md", "w", encoding="utf-8").write("\n".join(rows_md) + "\n")
    open(f"{D}/human_check_2930_key.tsv", "w", encoding="utf-8").write("\n".join(key) + "\n")
    if not os.path.exists(f"{OUT}/answers.tsv"): open(f"{OUT}/answers.tsv", "w", encoding="utf-8").write("\n".join(ans) + "\n")
    print(f"judged places: {len(P)} | the judges differ: {len(differ)} | both for the machine reading: {len(both_c)} | both for the transcription: {len(both_t)} | on the sheet: {len(pick)}")
    print("pages on the sheet:", sorted({p["page"] for p in pick}))


if __name__ == "__main__":
    main()
