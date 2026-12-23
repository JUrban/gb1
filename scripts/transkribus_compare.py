#!/usr/bin/env python
"""Compare the public Transkribus model `Gabelsberger_natural` (id 119053) with our recogniser
on the six test pages, with the same scoring for both.

    python scripts/transkribus_compare.py package            # images (+ PAGE XML with our lines) -> data/transkribus/upload/
    python scripts/transkribus_compare.py run                # needs an account: see below; sends the six page images
    python scripts/transkribus_compare.py score DIR [NAME]   # DIR with PAGE XML files of the pages (p025.xml … or any name containing the page number)
    python scripts/transkribus_compare.py selftest           # scorer check: our own reading written as PAGE XML must score like our reading

Account.  Transkribus offers no account-free programmatic access (its public try-it box accepts
requests from its own web page only, and that was not worked around).  `run` reads
/project/.transkribus.env (not in git):

    TRANSKRIBUS_USER=<e-mail of the account>
    TRANSKRIBUS_PASSWORD=<password>

and then: creates a collection, uploads the six page images as one document, runs Transkribus's
line detection, runs the model without and with its language model, and downloads the PAGE XML
into annotations/transkribus/<run>/.  Cost: one credit per page and recognition run (12 of the
50 free credits a month), possibly plus line detection.  What is sent: the six rectified page
images (JPEG, named pNNN.jpg), a neutral document title, the account's token.

Without API access the same can be done by hand in the web app: upload
data/transkribus/upload/pages.zip, run text recognition with the public model
"Gabelsberger_natural", export as PAGE XML, unpack into a folder and run `score` on it.

Scoring (fixed in notes/NOTEBOOK.md before any output was seen): lines with an exactly placed
expert transcription; Transkribus lines are assigned to ours by vertical overlap; both systems
normalised alike (lower case, ß→ss, punctuation stripped, formula placeholders dropped).
WER, CER, word recall, and recall on word types our recogniser never saw in training.
"""
from __future__ import annotations

import csv, difflib, glob, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, uuid, zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{ROOT}/src")
MODEL = 119053
PAGES = [25, 45, 64, 85, 91, 113]                    # the test pages
UP = f"{ROOT}/data/transkribus/upload"
OUT = f"{ROOT}/annotations/transkribus"
REST = "https://transkribus.eu/TrpServer/rest"
TOKEN = "https://account.readcoop.eu/auth/realms/readcoop/protocol/openid-connect/token"
PUNCT = " .,;:!?()[]{}\"'„“”‚‘’»«–—-…"
NS = "http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15"


# ---------------------------------------------------------------- package
def page_xml(pg, texts=None):
    """PAGE XML with our line regions for page `pg` (texts: {line: str} to fill in, for the self-test)."""
    G = json.load(open(f"{ROOT}/data/lines/p{pg:03d}.json"))
    W, H = G["size"]
    root = ET.Element("PcGts", xmlns=NS)
    ET.SubElement(ET.SubElement(root, "Metadata"), "Creator").text = "line regions of the edition pipeline"
    page = ET.SubElement(root, "Page", imageFilename=f"p{pg:03d}.jpg", imageWidth=str(W), imageHeight=str(H))
    reg = ET.SubElement(page, "TextRegion", id="r1")
    ET.SubElement(reg, "Coords", points=f"0,0 {W},0 {W},{H} 0,{H}")
    for l in G["lines"]:
        x0, y0, x1, y1 = l["bbox"]
        tl = ET.SubElement(reg, "TextLine", id=f"l{l['line']:02d}")
        ET.SubElement(tl, "Coords", points=f"{x0},{y0} {x1},{y0} {x1},{y1} {x0},{y1}")
        yb = int(y0 + 0.7 * (y1 - y0))
        ET.SubElement(tl, "Baseline", points=f"{x0},{yb} {x1},{yb}")
        if texts is not None:
            ET.SubElement(ET.SubElement(tl, "TextEquiv"), "Unicode").text = texts.get(l["line"], "")
    return ET.tostring(root, encoding="unicode")


def package():
    from PIL import Image
    os.makedirs(f"{UP}/page", exist_ok=True)
    with zipfile.ZipFile(f"{UP}/pages.zip", "w", zipfile.ZIP_STORED) as z:
        for pg in PAGES:
            im = Image.open(f"{ROOT}/data/pages/p{pg:03d}.png").convert("RGB")
            im.save(f"{UP}/p{pg:03d}.jpg", "JPEG", quality=90)
            open(f"{UP}/page/p{pg:03d}.xml", "w", encoding="utf-8").write(page_xml(pg))
            z.write(f"{UP}/p{pg:03d}.jpg", f"p{pg:03d}.jpg")
    print(f"{len(PAGES)} page images in {UP}/ (and pages.zip, {os.path.getsize(UP + '/pages.zip') / 2**20:.1f} MB); our line regions in {UP}/page/")


# ---------------------------------------------------------------- run (needs an account)
class Api:
    def __init__(self):
        env = {}
        f = f"{ROOT}/.transkribus.env"
        if not os.path.exists(f):
            sys.exit(f"no {f}: see the head of this script")
        for ln in open(f, encoding="utf-8"):
            if "=" in ln and not ln.lstrip().startswith("#"):
                k, v = ln.strip().split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
        data = urllib.parse.urlencode(dict(grant_type="password", client_id="transkribus-api-client",
                                           username=env["TRANSKRIBUS_USER"], password=env["TRANSKRIBUS_PASSWORD"])).encode()
        self.tok = json.load(self._open(urllib.request.Request(TOKEN, data=data)))["access_token"]

    @staticmethod
    def _open(req):
        try:
            return urllib.request.urlopen(req, timeout=300)
        except urllib.error.HTTPError as e:              # show what the server says, never the credentials
            sys.exit(f"{req.get_method()} {req.full_url.split('?')[0]} -> HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:600]}")

    def call(self, method, path, query=None, body=None, ctype="application/json", raw=False):
        url = REST + path + ("?" + urllib.parse.urlencode(query) if query else "")
        data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
        h = {"Authorization": f"Bearer {self.tok}", "Accept": "application/json"}
        if data is not None:
            h["Content-Type"] = ctype
        r = self._open(urllib.request.Request(url, data=data, headers=h, method=method)).read()
        return r if raw else (json.loads(r) if r.strip()[:1] in (b"{", b"[") else r.decode("utf-8", "replace"))

    def wait(self, job_id, what):
        t0 = time.time()
        while True:
            j = self.call("GET", f"/jobs/{job_id}")
            if j.get("state") in ("FINISHED", "FAILED", "CANCELED"):
                print(f"  {what}: {j.get('state')} after {time.time() - t0:.0f} s {j.get('description') or ''}")
                if j["state"] != "FINISHED":
                    sys.exit(1)
                return j
            time.sleep(5)


def run():
    if not os.path.exists(f"{UP}/pages.zip"):
        package()
    api = Api()
    coll = api.call("POST", "/collections/createCollection", dict(collName="shorthand comparison"))
    coll = int(re.sub(r"\D", "", str(coll)))
    up = api.call("POST", "/uploads", dict(collId=coll),
                  dict(md=dict(title="test pages"), pageList=dict(pages=[dict(fileName=f"p{pg:03d}.jpg", pageNr=i) for i, pg in enumerate(PAGES, 1)])))
    up_id = up["uploadId"]
    job = None
    for pg in PAGES:                                     # one multipart PUT per page
        b = uuid.uuid4().hex
        img = open(f"{UP}/p{pg:03d}.jpg", "rb").read()
        body = (f"--{b}\r\nContent-Disposition: form-data; name=\"img\"; filename=\"p{pg:03d}.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n").encode() + img + f"\r\n--{b}--\r\n".encode()
        r = api.call("PUT", f"/uploads/{up_id}", body=body, ctype=f"multipart/form-data; boundary={b}")
        job = (r.get("jobId") if isinstance(r, dict) else None) or job
    doc = api.wait(job, "document")["docId"]
    full = api.call("GET", f"/collections/{coll}/{doc}/fulldoc")
    pids = [p["pageId"] for p in full["pageList"]["pages"]]
    sel = dict(docList=dict(docs=[dict(docId=doc, pageList=dict(pages=[dict(pageId=p) for p in pids]))]))
    la = api.call("POST", "/LA/analyze", dict(collId=coll, doBlockSeg="true", doLineSeg="true", doWordSeg="false", jobImpl="TranskribusLaJob"), sel)
    for j in (la if isinstance(la, list) else la.get("trpJobStatuses", [la])):
        api.wait(j["jobId"], "line detection")
    for name, q in (("own_layout_nolm", {}), ("own_layout_lm", dict(languageModel="trainDataLanguageModel"))):
        jid = api.call("POST", f"/pylaia/{coll}/{MODEL}/recognition", dict(id=doc, pages=f"1-{len(PAGES)}", **q))
        api.wait(int(re.sub(r"\D", "", str(jid))), f"recognition ({name})")
        os.makedirs(f"{OUT}/{name}", exist_ok=True)
        full = api.call("GET", f"/collections/{coll}/{doc}/fulldoc", dict(nrOfTranscripts=1))
        for pg, p in zip(PAGES, full["pageList"]["pages"]):
            xml = urllib.request.urlopen(p["tsList"]["transcripts"][0]["url"], timeout=120).read()
            open(f"{OUT}/{name}/p{pg:03d}.xml", "wb").write(xml)
        print(f"  PAGE XML in {OUT}/{name}/")
        score(f"{OUT}/{name}", name)
    print(f"collection {coll}, document {doc}: delete them in the web app when no longer needed")


# ---------------------------------------------------------------- score
def norm(s: str):
    """Tokens for comparison: lower case, ß -> ss, punctuation stripped, formula placeholders dropped."""
    out = []
    for t in s.lower().replace("ß", "ss").replace("¬", "").split():
        t = t.strip(PUNCT)
        if t and "¤" not in t:
            out.append(t)
    return out


def read_page_xml(path):
    """(image width, image height, [(x0, y0, x1, y1, text)]) of a PAGE XML file, any schema version."""
    root = ET.parse(path).getroot()
    loc = lambda e: e.tag.split("}")[-1]
    page = next(e for e in root.iter() if loc(e) == "Page")
    lines = []
    for tl in (e for e in root.iter() if loc(e) == "TextLine"):
        co = next((c for c in tl if loc(c) == "Coords"), None)
        if co is None or not co.get("points"):
            continue
        pts = [tuple(map(float, p.split(","))) for p in co.get("points").split()]
        text = ""
        for te in (c for c in tl if loc(c) == "TextEquiv"):        # the line's own text, not that of its words
            u = next((c for c in te if loc(c) == "Unicode"), None)
            text = (u.text or "") if u is not None else text
        lines.append((min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts), text))
    return float(page.get("imageWidth")), float(page.get("imageHeight")), lines


def score(dir_, name=None, quiet=False):
    import editdistance
    from htr.calibrate import train_counts
    from htr.data import DEV_PAGES, TEST_PAGES
    name = name or os.path.basename(dir_.rstrip("/"))
    counts = train_counts(DEV_PAGES + TEST_PAGES)
    tot = {k: dict(ref=0, hit=0, edits=0, cref=0, cedits=0, un=0, unhit=0) for k in ("transkribus", "ours")}
    per_page, rows = {}, []
    for f in sorted(glob.glob(f"{dir_}/*.xml")):
        m = re.search(r"(\d{2,3})(?=\D*\.xml$)", os.path.basename(f))
        if not m or int(m.group(1)) not in DEV_PAGES + TEST_PAGES:
            continue
        pg = int(m.group(1))
        W, H, tls = read_page_xml(f)
        G = json.load(open(f"{ROOT}/data/lines/p{pg:03d}.json"))
        sy = G["size"][1] / H
        R = {l["line"]: l for l in json.load(open(f"{ROOT}/data/readings_blind_rs/p{pg:03d}.json"))["lines"]}
        got = {}
        sx = G["size"][0] / W
        for x0, y0, x1, y1, text in tls:                 # each of their lines goes to the line of ours it matches best:
            x0, x1, y0, y1 = x0 * sx, x1 * sx, y0 * sy, y1 * sy      # vertical overlap over union (our boxes overlap each other),
            best, bo = None, 0.0                         # and the two must share some width
            for g in G["lines"]:
                gx0, gy0, gx1, gy1 = g["bbox"]
                if min(x1, gx1) - max(x0, gx0) <= 0:
                    continue
                o = (min(y1, gy1) - max(y0, gy0)) / max(1e-6, max(y1, gy1) - min(y0, gy0))
                if o > bo:
                    best, bo = g["line"], o
            if best is not None and bo > 0.2:
                got.setdefault(best, []).append((x0, text))
        pp = {k: dict(ref=0, hit=0, edits=0) for k in tot}
        n_lines = 0
        for lid, l in sorted(R.items()):
            if l.get("spec") != "T" or l.get("approx"):
                continue                                 # only lines with an exactly placed transcription are scored
            n_lines += 1
            ref = norm(l["text"])
            hyps = dict(transkribus=norm(" ".join(t for _, t in sorted(got.get(lid, [])))), ours=norm(l.get("lm_text", l["greedy"])))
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
        per_page[pg] = dict(lines_scored=n_lines, their_lines=len(tls),
                            **{k: dict(wer=round(v["edits"] / max(1, v["ref"]), 3), recall=round(v["hit"] / max(1, v["ref"]), 3)) for k, v in pp.items()})
    res = dict(run=name, model=MODEL, pages=sorted(per_page), lines=len(rows), words=tot["ours"]["ref"], per_page=per_page)
    for k, v in tot.items():
        res[k] = dict(wer=round(v["edits"] / max(1, v["ref"]), 4), cer=round(v["cedits"] / max(1, v["cref"]), 4),
                      word_recall=round(v["hit"] / max(1, v["ref"]), 4), words_unseen_by_our_model=v["un"],
                      recall_unseen=round(v["unhit"] / max(1, v["un"]), 4))
    if not quiet:
        json.dump(res, open(f"{ROOT}/reports/data/transkribus_{name}.json", "w"), indent=1)
        os.makedirs(OUT, exist_ok=True)
        with open(f"{OUT}/{name}_lines.tsv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t"); w.writerow(["page", "line", "transcription", "transkribus", "ours"]); w.writerows(rows)
        print(json.dumps({k: res[k] for k in ("run", "pages", "lines", "words", "transkribus", "ours")}, indent=1))
    return res


def selftest():
    """Our own reading, written as PAGE XML on our line regions, must score exactly like our reading."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        for pg in PAGES:
            R = json.load(open(f"{ROOT}/data/readings_blind_rs/p{pg:03d}.json"))
            open(f"{d}/p{pg:03d}.xml", "w", encoding="utf-8").write(page_xml(pg, {l["line"]: l.get("lm_text", l["greedy"]) for l in R["lines"]}))
        r = score(d, "selftest", quiet=True)
    assert r["transkribus"] == r["ours"], (r["transkribus"], r["ours"])
    print("selftest ok:", r["lines"], "lines,", r["words"], "words; our reading under this scoring:", r["ours"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "package":
        package()
    elif cmd == "run":
        run()
    elif cmd == "score" and len(sys.argv) > 2:
        score(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == "selftest":
        selftest()
    else:
        sys.exit(__doc__)
