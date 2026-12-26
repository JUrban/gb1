#!/usr/bin/env python3
"""A blind check of what an argument says the ink must show (stage 8c of the scholar loop).

A reader of stage 8b ends its answer with one prediction about the ink ("this outline is the one at ...", "no
letter stands before ...").  This program turns such predictions, written down as a SPEC, into a packet for a
judge who is told nothing of the argument and need not read the shorthand, and scores the judge's answers.

    inkcheck.py build SPEC DEST NAME [NAME ...]   one folder DEST/judges/NAME for each judge; DEST/key.json stays outside
    inkcheck.py score DEST [--show]               the judges' answers against DEST/key.json

SPEC (json): {"find": [task, ...], "signs": [row, ...]}
  task: {"id": "p1", "kind": "test" | "positive" | "negative", "target": {"image": PATH, "span": [x0, x1]},
         "rows": [{"image": PATH, "partners": [[x0, x1], ...], "rivals": [[x0, x1], ...]}, ...]}
     partners: the outlines the prediction (or, for a control, the transcription) says are the target's word;
     rivals: outlines the prediction says the target is NOT to be paired with.
  row:  {"id": "q1", "image": PATH, "expect": [{"sign": "A", "span": [x0, x1]}, ...], "absent": ["A", ...]}
The tasks are shuffled by the seed of the spec, and so are the rows of a task; the judge sees t01.., s01.. only.
"""
import argparse, collections, json, os, random, re, shutil, sys

PIECE = 780          # pixels of the row in one piece; shown at twice the size
LAP = 120


def _ruler(d, x0, x1, y, scale):
    for x in range((x0 // 50 + 1) * 50, x1, 50):
        X = (x - x0) * scale
        d.line([(X, y + (12 if x % 100 else 6)), (X, y + 22)], fill="red")
        if x % 100 == 0:
            d.text((X + 3, y + 1), str(x), fill="red")


def pieces(width):
    """Left edges of the pieces a row of this width is cut into."""
    if width <= PIECE:
        return [0]
    out = [0]
    while out[-1] + PIECE < width:
        out.append(min(out[-1] + PIECE - LAP, width - PIECE))
    return out


def row_sheet(path, out, span=None):
    """The row at twice its size, in pieces under one another, a ruler in the row's own pixels above each piece.
    With `span`: one piece around the span only, and a red bracket above it."""
    from PIL import Image, ImageDraw
    im = Image.open(path).convert("RGB"); w, h = im.size
    if span:
        a = max(0, min(w - PIECE, (span[0] + span[1]) // 2 - PIECE // 2)) if w > PIECE else 0
        cuts = [a]
    else:
        cuts = pieces(w)
    top = 44 if span else 24
    sh = Image.new("RGB", (min(w, PIECE) * 2, len(cuts) * (h * 2 + top)), "white"); d = ImageDraw.Draw(sh); y = 0
    for a in cuts:
        b = min(w, a + PIECE); p = im.crop((a, 0, b, h)).resize(((b - a) * 2, h * 2), Image.LANCZOS)
        _ruler(d, a, b, y, 2); sh.paste(p, (0, y + top))
        if span:
            X0, X1 = (span[0] - a) * 2, (span[1] - a) * 2
            d.line([(X0, y + 38), (X0, y + 28), (X1, y + 28), (X1, y + 38)], fill="red", width=4)
        y += h * 2 + top
    sh.save(out)


def cmd_build(a):
    spec = json.load(open(a.spec)); rnd = random.Random(spec.get("seed", 0)); key = {"find": {}, "signs": {}}
    cfg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
    assert not os.path.exists(a.dest), f"{a.dest} exists"
    pk = f"{a.dest}/packet"; os.makedirs(pk)
    tasks = list(spec["find"]); rnd.shuffle(tasks)
    for i, t in enumerate(tasks, 1):
        tid = f"t{i:02d}"; rows = list(t["rows"]); rnd.shuffle(rows)
        row_sheet(t["target"]["image"], f"{pk}/{tid}_target.png", t["target"]["span"])
        for L, r in zip("ABCDEF", rows):
            row_sheet(r["image"], f"{pk}/{tid}_{L}.png")
        key["find"][tid] = dict(id=t["id"], kind=t["kind"], rows={L: dict(partners=r.get("partners", []), rivals=r.get("rivals", [])) for L, r in zip("ABCDEF", rows)})
    srows = list(spec.get("signs", [])); rnd.shuffle(srows)
    for i, r in enumerate(srows, 1):
        row_sheet(r["image"], f"{pk}/s{i:02d}.png"); key["signs"][f"s{i:02d}"] = dict(id=r["id"], expect=r.get("expect", []), absent=r.get("absent", []))
    shutil.copy(os.path.join(cfg, "inkcheck_judge.md"), f"{pk}/TASK.md")
    json.dump(key, open(f"{a.dest}/key.json", "w"), indent=1)
    for n in a.names:
        shutil.copytree(pk, f"{a.dest}/judges/{n}")
    print(f"tasks: {len(tasks)} ({', '.join(f'{k} {v}' for k, v in sorted(collections.Counter(t['kind'] for t in tasks).items()))}); rows for signs: {len(srows)}; judges: {len(a.names)}")


def span_of(s):
    m = re.search(r"(\d+)\s*[-–—]\s*(\d+)", s)
    return (int(m.group(1)), int(m.group(2))) if m else None


def hits(x, y):
    """Two spans name the same outline: they overlap by at least half of the shorter."""
    if not x or not y:
        return False
    return min(x[1], y[1]) - max(x[0], y[0]) >= 0.5 * min(x[1] - x[0], y[1] - y[0])


def read_tsv(f, n):
    if not os.path.exists(f):
        return []
    return [(r + [""] * n)[:max(n, len(r))] for r in ([y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f, encoding="utf-8", errors="replace")) if r and re.match(r"[ts]\d\d$", r[0])]


def judge_find(task, best, lines):
    """One task of one judge -> (verdict, what was listed).  best: the line of best.tsv or None."""
    none = best is None or re.match(r"none\b", best[1].lower()) is not None
    row = None if none else (re.match(r"([A-F])\b", best[1]) or [None, None])[1]; sp = None if none else span_of(best[1] + " " + best[2])
    on = lambda kind: row in task["rows"] and any(hits(sp, tuple(p)) for p in task["rows"][row][kind])
    listed = collections.Counter()
    for l in lines:                                 # every outline the judge lists for the task
        s = span_of(l[2]); r = task["rows"].get(l[1][:1])
        if r and s:
            listed["partner" if any(hits(s, tuple(p)) for p in r["partners"]) else "rival" if any(hits(s, tuple(p)) for p in r["rivals"]) else "another outline"] += 1
    if task["kind"] == "negative":
        return ("right" if none else "wrong: an outline named where there is none"), listed
    return ("right" if not none and on("partners") else "rival" if not none and on("rivals") else "none named" if none else "another outline"), listed


def sign_of(s):
    """The sign a judge typed, as one character: `$a_0$` -> a."""
    s = re.sub(r"[`$\\_{}^ ]", "", s)
    return s[:1]


def judge_signs(row, lines):
    """The signs a judge lists for a row against what is expected there and what must not be there:
    (expected signs found, expected, signs of a kind the row must not have beyond the expected ones)."""
    got = [(sign_of(l[1]), span_of(l[2])) for l in lines if not re.match(r"none\b", l[1].lower())]
    at = lambda g, s, e: g == e["sign"] and (s is None or hits(s, tuple(e["span"])))
    found = sum(any(at(g, s, e) for g, s in got) for e in row["expect"])
    extra = sum(g in row["absent"] and not any(at(g, s, e) for e in row["expect"]) for g, s in got)
    return found, len(row["expect"]), extra


def cmd_score(a):
    key = json.load(open(f"{a.dest}/key.json")); out = {}
    for n in sorted(os.listdir(f"{a.dest}/judges")):
        d = f"{a.dest}/judges/{n}"; T = collections.Counter(); per = {}
        if not os.path.exists(f"{d}/done.txt"):
            print(f"{n}: not handed in"); continue
        best = {r[0]: r for r in read_tsv(f"{d}/best.tsv", 4)}; ans = read_tsv(f"{d}/answers.tsv", 6); sg = read_tsv(f"{d}/signs.tsv", 5)
        for tid, t in key["find"].items():
            v, listed = judge_find(t, best.get(tid), [l for l in ans if l[0] == tid]); T[f"{t['kind']}: {v}"] += 1; T[f"{t['kind']}: tasks"] += 1
            b = best.get(tid) or ["", "", "", "", ""]
            per[t["id"]] = dict(kind=t["kind"], verdict=v, named=b[1][:20], relation=b[2][:20], certainty=b[3][:5], sign_before_target=b[4][:40], listed=dict(listed))
        for sid, r in key["signs"].items():
            f, of, extra = judge_signs(r, [l for l in sg if l[0] == sid]); T["signs expected, found"] += f; T["signs expected"] += of; T["signs listed where the row is said to have none of that kind"] += extra
            per[r["id"]] = dict(kind="signs", found=f, of=of, unexpected=extra, listed=[f"{l[1]} {l[2]} > {l[3][:40]}" for l in sg if l[0] == sid])
        out[n] = dict(counts=dict(T), tasks=per)
        print(f"{n}: " + "; ".join(f"{k} {v}" for k, v in sorted(T.items())))
        if a.show:
            for k, v in per.items():
                print(f"   {k}: {v}")
    json.dump(out, open(f"{a.dest}/score.json", "w"), indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("dest"); p.add_argument("names", nargs="+"); p.set_defaults(f=cmd_build)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--show", action="store_true"); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
