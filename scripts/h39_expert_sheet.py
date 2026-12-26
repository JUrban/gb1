#!/usr/bin/env python
"""A blind sheet for a human reader of the shorthand: places where two machine witnesses of different kinds
stand together, or stand against each other, on which of two words is written.

    h39_expert_sheet.py build KEY OPUS2_FOLDERS OPTICAL_TSV DEST [--seed N] [--per-bin 10]
    h39_expert_sheet.py score DEST ANSWERS_TSV

KEY            the private scoring table of H39 (item, packet, draft side, H39 answer, ...): its fourth column is
               the first Opus referee.
OPUS2_FOLDERS  the second Opus referee's folders, joined by commas; each has `items.tsv`, `items/` and `answers.tsv`.
OPTICAL_TSV    `item<TAB>vote` of the optical reader.
DEST           a new folder.  `DEST/sheet/` goes to the reader (sheet.html, img/, answers.tsv to fill in);
               `DEST/key_private.tsv` stays with whoever scores.

The three bins, by item:
  with the chain      both Opus referees and the optical reader choose the chain's word
  with the draft      all three choose the working draft's word
  against each other  the two Opus referees choose one word, the optical reader the other
An item where the two Opus referees differ or one of them chooses no side is in no bin.

The sheet shows what a referee's folder showed for the place (the row, its pieces, the row as read with the
place marked, the two words under A and B) and nothing else: no bin, no vote, no certainty, no count.  `build`
prints counts only; `score` prints counts only.
"""
import argparse, collections, csv, html, os, random, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h39_exchange_score import SIDES, read_key, read_votes, towards  # noqa: E402
from h39_witnesses import votes_from_answers  # noqa: E402

BINS = ("with the chain", "with the draft", "against each other")


def bin_of(first, second, optical):
    """first, second, optical: 'draft', 'chain' or 'no side'."""
    if first != second or first == "no side" or optical == "no side":
        return None
    return ("with the chain" if first == "chain" else "with the draft") if optical == first else "against each other"


def sample(bins, per_bin, seed):
    """bins: name -> list of (item, side the Opus referees chose).  The third bin is drawn half from each side."""
    rnd = random.Random(seed); out = []
    for b in BINS:
        if b != "against each other":
            xs = sorted(i for i, _ in bins[b]); rnd.shuffle(xs); out += [(i, b) for i in xs[:per_bin]]
            continue
        c = sorted(i for i, s in bins[b] if s == "chain"); d = sorted(i for i, s in bins[b] if s == "draft")
        rnd.shuffle(c); rnd.shuffle(d); h = per_bin // 2
        nc = min(len(c), max(h, per_bin - len(d))); nd = min(len(d), per_bin - nc)
        out += [(i, b) for i in c[:nc] + d[:nd]]
    rnd.shuffle(out)
    return out


def read_answers(path, n):
    """place -> 'A', 'B', 'neither' or 'unclear'; a line: place<TAB>answer<TAB>certainty<TAB>what you read."""
    v = {}
    for l in open(path, encoding="utf-8", errors="replace"):
        c = l.rstrip("\n").split("\t")
        if len(c) >= 2 and c[0].strip().isdigit() and 1 <= int(c[0]) <= n:
            a = c[1].strip().lower()
            v[int(c[0])] = "A" if a == "a" else "B" if a == "b" else "neither" if a.startswith("neither") else "unclear"
    return v


def score(rows, answers):
    """rows: dicts of key_private.tsv; answers: place -> vote.  Counts by bin."""
    c = collections.Counter()
    for r in rows:
        b = r["bin"]; a = answers.get(int(r["place"]), "missing"); k = dict(draft=r["draft side"])
        t = towards(a, k) if a in SIDES else ("neither word" if a == "neither" else "cannot tell" if a == "unclear" else "no answer")
        c[f"{b}: places"] += 1; c[f"{b}: the reader: {t}"] += 1
        if t in ("draft", "chain"):
            c[f"{b}: the reader chose a word"] += 1
            c[f"{b}: the reader with the Opus referees"] += t == r["opus"]
            c[f"{b}: the reader with the optical reader"] += t == r["optical"]
    return dict(sorted(c.items()))


def cmd_build(a):
    assert not os.path.exists(a.dest), f"{a.dest} exists"
    key = read_key(a.key); folders = a.opus2.split(",")
    first = {i: {"cannot tell": "unclear"}.get(k["h39"], k["h39"]) for i, k in key.items()}
    second = votes_from_answers(folders, key); optical = read_votes(a.optical, key)
    where = {}
    for f in folders:
        for r in csv.reader(open(os.path.join(f, "items.tsv"), encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r and r[0] in key:
                where[r[0]] = (f, r)
    assert set(where) == set(key), "items of the folders are not the items of the key"
    bins = collections.defaultdict(list)
    for i, k in key.items():
        t = [towards(v[i], k) for v in (first, second, optical)]; b = bin_of(*t)
        if b:
            bins[b].append((i, t[0]))
    for b in BINS:
        print(f"bin '{b}': {len(bins[b])} places")
    print("in no bin:", len(key) - sum(len(v) for v in bins.values()))
    chosen = sample(bins, a.per_bin, a.seed); opus = {i: s for b in bins.values() for i, s in b}
    sheet = os.path.join(a.dest, "sheet"); os.makedirs(os.path.join(sheet, "img"))
    parts = ["<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>Thirty places</title>",
             "<style>body{font-family:serif;max-width:60em;margin:2em auto;padding:0 1em}img{max-width:100%;border:1px solid #999;margin:.3em 0}"
             "h2{margin-top:2.5em;border-top:1px solid #999;padding-top:.6em}td{padding:.1em 1.2em .1em 0}</style></head><body>",
             f"<h1>{len(chosen)} places in a shorthand notebook</h1>",
             "<p>Each place below is one word in a row of a notebook written in Gabelsberger shorthand, German, on "
             "mathematical logic.  Two readings of the word are given, A and B, in no meaningful order.  For each "
             "place the row is shown whole and in pieces, and below it the row as a reader took it down, with the "
             "place marked ⟦?⟧.  That reading of the row may itself be wrong.</p>",
             "<p>Please answer in <code>answers.tsv</code>, one line a place, the columns separated by a tab: "
             "the number of the place; <b>A</b>, <b>B</b>, <b>neither</b> or <b>cannot tell</b>; how sure you are, "
             "0 to 100; and, where you answer <i>neither</i> or want to add something, what you read.  Please "
             "work from the ink.  Nothing on this sheet says which reading anyone else preferred.</p>"]
    ans = []; rows = []
    for n, (i, b) in enumerate(chosen, 1):
        f, r = where[i]; pics = []
        for suf in ("", "_a", "_b"):
            p = os.path.join(f, "items", f"{i}{suf}.png")
            if os.path.exists(p):
                q = f"place{n:02d}{suf}.png"; shutil.copyfile(p, os.path.join(sheet, "img", q)); pics.append(q)
        parts.append(f"<h2>Place {n}</h2>" + "".join(f"<div><img src='img/{q}' alt='place {n}'></div>" for q in pics) +
                     f"<p>The row as read: {html.escape(r[4] if len(r) > 4 else '')}</p>"
                     f"<table><tr><td><b>A</b></td><td>{html.escape(r[2])}</td></tr><tr><td><b>B</b></td><td>{html.escape(r[3])}</td></tr></table>")
        ans.append(f"{n}\t\t\t"); rows.append([n, i, b, key[i]["draft"], opus[i], "chain" if (opus[i] == "chain") == (b != "against each other") else "draft", key[i]["kind"]])
    parts.append("</body></html>")
    open(os.path.join(sheet, "sheet.html"), "w", encoding="utf-8").write("\n".join(parts) + "\n")
    open(os.path.join(sheet, "answers.tsv"), "w", encoding="utf-8").write("\n".join(ans) + "\n")
    with open(os.path.join(a.dest, "key_private.tsv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["place", "item", "bin", "draft side", "opus", "optical", "kind of difference"]); w.writerows(rows)
    c = collections.Counter(r[2] for r in rows)
    print("places on the sheet:", len(rows), "|", ", ".join(f"{b} {c[b]}" for b in BINS), "| seed", a.seed)
    print("sheet for the reader:", sheet); print("key, not for the reader:", os.path.join(a.dest, "key_private.tsv"))


def cmd_score(a):
    rows = list(csv.DictReader(open(os.path.join(a.dest, "key_private.tsv"), encoding="utf-8"), delimiter="\t"))
    for k, v in score(rows, read_answers(a.answers, len(rows))).items():
        print(f"{k}: {v}")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("key"); b.add_argument("opus2"); b.add_argument("optical"); b.add_argument("dest")
    b.add_argument("--seed", type=int, default=20261226); b.add_argument("--per-bin", type=int, default=10)
    s = sub.add_parser("score"); s.add_argument("dest"); s.add_argument("answers")
    a = ap.parse_args(); (cmd_build if a.cmd == "build" else cmd_score)(a)


if __name__ == "__main__":
    main()
