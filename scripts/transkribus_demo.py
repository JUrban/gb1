#!/usr/bin/env python
"""Try the public Transkribus model `Gabelsberger_natural` (id 119053) on held-out pages and
score it like our own recogniser.

Route: the "Try this model" box on https://www.transkribus.org/model/gabelsberger-natural,
which needs no account.  It is used here exactly as the page offers it to a visitor:

  * at most FIVE images (the box counts five free tries per visitor), enforced by
    data/transkribus/usage.json;
  * of each result only the lines the box shows a visitor who has not signed up
    (pages with 7 or more lines: half of them, at least 4, at most 10); the rest of the
    response is discarded unread;
  * one request at a time, no retry on refusal; a refusal ends the run.

    python scripts/transkribus_demo.py submit 25 45 64 85 91     # sends page images (EU servers)
    python scripts/transkribus_demo.py score                     # compares with the transcription and with our reading

What is sent: the rectified image of one manuscript page as JPEG, and the model id.  Nothing
else (no names, no file names, no account).
"""
from __future__ import annotations

import base64, csv, difflib, io, json, math, os, re, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{ROOT}/src")
APIS = ["https://api.transkribus.org/processing/v1/demo", "https://api-staging.transkribus.org/processing/v1/demo"]
MODEL = 119053
MAX_TRIES = 5
OUT = f"{ROOT}/annotations/transkribus"
STATE = f"{ROOT}/data/transkribus"
PUNCT = " .,;:!?()[]{}\"'„“”‚‘’»«–—-…"


def visible_count(n: int) -> int:
    """Lines the box shows without sign-up (same rule as the page's script)."""
    return n if n <= 6 else min(10, max(4, math.ceil(n * 0.5)))


def call(url, body=None):
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"} if body is not None else {})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def submit(pages):
    from PIL import Image
    os.makedirs(STATE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    uf = f"{STATE}/usage.json"
    usage = json.load(open(uf)) if os.path.exists(uf) else dict(tries=[])
    api = usage.get("api")
    for pg in pages:
        if any(t["page"] == pg and t.get("ok") for t in usage["tries"]):
            print(f"p{pg:03d}: already done"); continue
        if len(usage["tries"]) >= MAX_TRIES:
            sys.exit(f"the {MAX_TRIES} free tries are used; nothing sent for p{pg:03d}")
        im = Image.open(f"{ROOT}/data/pages/p{pg:03d}.png").convert("RGB")
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=90)
        assert buf.tell() < 10 * 2 ** 20, "image over the 10 MB limit of the box"
        body = dict(config=dict(textRecognition=dict(htrId=MODEL)), image=dict(base64=base64.b64encode(buf.getvalue()).decode()))
        try_rec = dict(page=pg, bytes=buf.tell(), size=list(im.size), time=time.strftime("%Y-%m-%d %H:%M:%S"))
        usage["tries"].append(try_rec); json.dump(usage, open(uf, "w"), indent=1)      # count the try before sending
        try:
            res = None
            for a in ([api] if api else APIS):
                try:
                    res = call(a, body); api = a; break
                except urllib.error.HTTPError as e:
                    if e.code == 404 and not api:
                        continue
                    raise
            pid = res["processId"]
            t0 = time.time()
            while True:
                time.sleep(2)
                st = call(f"{api}/{pid}")
                if st.get("status") == "FAILED":
                    raise RuntimeError("processing failed")
                if st.get("status") == "FINISHED" and (st.get("content") or {}).get("regions") is not None:
                    break
                if time.time() - t0 > 300:
                    raise RuntimeError("no result after 5 minutes")
        except Exception as e:                       # a refusal (rate limit, access) ends the run: no retry
            try_rec["error"] = f"{type(e).__name__}: {e}"[:300]
            json.dump(usage, open(uf, "w"), indent=1)
            sys.exit(f"p{pg:03d}: {try_rec['error']} - stopping")
        lines = []
        for ri, reg in enumerate(st["content"]["regions"]):
            for li, ln in enumerate(reg.get("lines") or []):
                lines.append(dict(id=ln.get("id") or f"r{ri}l{li}", text=(ln.get("text") or "").replace("¬", ""), coords=ln.get("coords")))
        n_vis = visible_count(len(lines))
        keep = lines[:n_vis]                         # the rest is not kept and not looked at
        try_rec.update(ok=True, lines_total=len(lines), lines_visible=n_vis, seconds=round(time.time() - t0, 1))
        usage["api"] = api
        json.dump(usage, open(uf, "w"), indent=1)
        json.dump(dict(page=pg, model=MODEL, lines_total=len(lines), lines_visible=n_vis, image_size=list(im.size), lines=keep),
                  open(f"{OUT}/p{pg:03d}.json", "w"), ensure_ascii=False, indent=1)
        print(f"p{pg:03d}: {len(lines)} lines found, {n_vis} visible, {try_rec['seconds']} s")


def norm(s: str):
    """Tokens for comparison: lower case, ß -> ss, punctuation stripped, formula placeholders dropped."""
    out = []
    for t in s.lower().replace("ß", "ss").split():
        t = t.strip(PUNCT)
        if t and "¤" not in t:
            out.append(t)
    return out


def box_of(coords, size):
    """(x0, y0, x1, y1) of a line polygon: `coords` is a PAGE-style point string or a list of points."""
    if isinstance(coords, dict):
        coords = coords.get("points") or coords.get("coords")
    if isinstance(coords, str):
        pts = [tuple(map(float, p.split(","))) for p in coords.split()]
    else:
        pts = [(float(p[0]), float(p[1])) if not isinstance(p, dict) else (float(p["x"]), float(p["y"])) for p in coords]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def score():
    import editdistance
    from htr.calibrate import train_counts
    from htr.data import DEV_PAGES, TEST_PAGES
    counts = train_counts(DEV_PAGES + TEST_PAGES)
    tot = {k: dict(ref=0, hit=0, edits=0, cref=0, cedits=0, un=0, unhit=0) for k in ("transkribus", "ours")}
    per_page, rows = {}, []
    files = sorted(f for f in os.listdir(OUT) if re.fullmatch(r"p\d{3}\.json", f))
    for f in files:
        T = json.load(open(f"{OUT}/{f}")); pg = T["page"]
        G = json.load(open(f"{ROOT}/data/lines/p{pg:03d}.json"))
        sx, sy = G["size"][0] / T["image_size"][0], G["size"][1] / T["image_size"][1]
        R = {l["line"]: l for l in json.load(open(f"{ROOT}/data/readings_blind_rs/p{pg:03d}.json"))["lines"]}
        # each of their lines goes to the line of ours whose vertical extent it overlaps most
        got = {}
        for ln in T["lines"]:
            x0, y0, x1, y1 = box_of(ln["coords"], T["image_size"])
            y0, y1 = y0 * sy, y1 * sy
            best, bo = None, 0.0
            for g in G["lines"]:
                o = min(y1, g["bbox"][3]) - max(y0, g["bbox"][1])
                if o > bo:
                    best, bo = g["line"], o
            if best is not None and bo > 0.3 * (y1 - y0):
                got.setdefault(best, []).append((x0, ln["text"]))
        pp = {k: dict(ref=0, hit=0, edits=0) for k in tot}
        n_lines = 0
        for lid, parts in sorted(got.items()):
            l = R.get(lid)
            if not l or l.get("spec") != "T" or l.get("approx"):
                continue                               # only lines with an exactly placed transcription are scored
            n_lines += 1
            ref = norm(l["text"])
            hyps = dict(transkribus=norm(" ".join(t for _, t in sorted(parts))), ours=norm(l.get("lm_text", l["greedy"])))
            for k, hyp in hyps.items():
                ok = [False] * len(ref)
                for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False).get_opcodes():
                    if tag == "equal":
                        for i in range(i1, i2):
                            ok[i] = True
                e = editdistance.eval(ref, hyp); ce = editdistance.eval(" ".join(ref), " ".join(hyp))
                for d in (tot[k], pp[k]):
                    d["ref"] += len(ref); d["hit"] += sum(ok); d["edits"] += e
                tot[k]["cref"] += len(" ".join(ref)); tot[k]["cedits"] += ce
                for w, o in zip(ref, ok):
                    if not counts.get(w, 0):
                        tot[k]["un"] += 1; tot[k]["unhit"] += int(o)
            rows.append((pg, lid, " ".join(ref), " ".join(hyps["transkribus"]), " ".join(hyps["ours"])))
        per_page[pg] = dict(lines_scored=n_lines, lines_found=T["lines_total"], lines_visible=T["lines_visible"],
                            **{k: dict(wer=round(v["edits"] / max(1, v["ref"]), 3), recall=round(v["hit"] / max(1, v["ref"]), 3)) for k, v in pp.items()})
    res = dict(model=MODEL, pages=sorted(per_page), lines=len(rows), words=tot["ours"]["ref"], per_page=per_page)
    for k, v in tot.items():
        res[k] = dict(wer=round(v["edits"] / max(1, v["ref"]), 4), cer=round(v["cedits"] / max(1, v["cref"]), 4),
                      word_recall=round(v["hit"] / max(1, v["ref"]), 4), words_unseen_by_our_model=v["un"],
                      recall_unseen=round(v["unhit"] / max(1, v["un"]), 4))
    json.dump(res, open(f"{ROOT}/reports/data/transkribus_demo.json", "w"), indent=1)
    with open(f"{OUT}/lines_compared.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t"); w.writerow(["page", "line", "transcription", "transkribus", "ours"]); w.writerows(rows)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "submit":
        submit([int(x) for x in sys.argv[2:]])
    elif len(sys.argv) > 1 and sys.argv[1] == "score":
        score()
    else:
        sys.exit(__doc__)
