"""General German prose for a language model that is not about logic: public-domain texts from
Project Gutenberg (catalogue: pg_catalog.csv; German texts by authors born before 1880, at most
six per author so that no voice dominates).

    python -I src/lm/fetch_gutenberg.py [--n 150]   ->  data/ext/gutenberg_de/NNNN.txt, fetch.log

One request every two seconds, plain-text files only; licence text at the head and foot of each
file is cut off when the corpus is read (`read_corpus`).
"""
import argparse, csv, os, re, sys, time, urllib.request

OUT = "/project/data/ext/gutenberg_de"


def pick(n):
    csv.field_size_limit(10 ** 9)
    rows = [r for r in csv.DictReader(open(f"{OUT}/pg_catalog.csv", encoding="utf-8")) if r.get("Language") == "de" and r.get("Type") == "Text"]
    per, out = {}, []
    for r in sorted(rows, key=lambda r: int(r["Text#"])):
        a = r["Authors"].split(";")[0]
        m = re.search(r"(\d{4})-", a)
        if not m or int(m.group(1)) >= 1880 or int(m.group(1)) < 1700:
            continue
        if re.search(r"Gedichte|Dramen|Lieder|Trauerspiel|Lustspiel|Schauspiel|Tragödie", r["Title"]):
            continue                                    # verse and plays: line-broken text, stage directions
        if per.get(a, 0) >= 6:
            continue
        per[a] = per.get(a, 0) + 1
        out.append(int(r["Text#"]))
    step = max(1, len(out) // n)
    return out[::step][:n]


def read_corpus():
    """Running text of all fetched files, without the Gutenberg header and licence."""
    for f in sorted(os.listdir(OUT)):
        if not re.fullmatch(r"\d+\.txt", f):
            continue
        t = open(f"{OUT}/{f}", encoding="utf-8", errors="ignore").read()
        a = re.search(r"\*\*\* ?START OF TH[EI]S? PROJECT GUTENBERG[^\n]*\n", t)
        b = re.search(r"\*\*\* ?END OF TH[EI]S? PROJECT GUTENBERG", t)
        t = t[a.end() if a else 0: b.start() if b else len(t)]
        yield re.sub(r"(?<!\n)\n(?!\n)", " ", t)       # paragraphs back to single lines


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=150); a = ap.parse_args()
    ids = pick(a.n)
    log = open(f"{OUT}/fetch.log", "a")
    got = 0
    for i in ids:
        f = f"{OUT}/{i}.txt"
        if os.path.exists(f):
            got += 1; continue
        try:
            req = urllib.request.Request(f"https://www.gutenberg.org/cache/epub/{i}/pg{i}.txt", headers={"User-Agent": "generic-research-client"})
            data = urllib.request.urlopen(req, timeout=40).read()
            open(f, "wb").write(data); got += 1
            log.write(f"{i}\t{len(data)}\n")
        except Exception as e:
            log.write(f"{i}\tERROR {e!r}\n")
        log.flush(); time.sleep(2.0)
    print(f"{got} of {len(ids)} texts on disk")
