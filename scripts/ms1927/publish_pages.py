"""Page reports of a run, made ready for the repository.

    python scripts/ms1927/publish_pages.py RUN OUT --pages 17-19,22-38 --photos photos/PB-Vorl1927 --note FILE [--title T]

RUN is a folder of `pipeline.py read` whose pages went through `pipeline.py passes apply` (so RUN/<name>.md exists
for them); pages are positions in RUN/pages.json, counted from 1.  For every page OUT/pNNN.md is written: the
report as the pipeline made it, with a new head (title, link to the published photograph, links to the
neighbouring pages) and, in a quote block on top, the text of FILE: what the reader must know about how far
the reading can be trusted.  The page image and the overlay of the row finder are not copied (they are
derived from the photograph, which is linked).  OUT/pages.json lists what was written, with the run's own
figures per page (scripts/ms1927/indicators.py).  Nothing is read but RUN and FILE; no transcription.
"""
from __future__ import annotations

import argparse, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "src"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SIDE = {"L": "left side", "R": "right side", "S": "single leaf"}


def body_of(report: str) -> str:
    """The report from its first section on; the head (title, page image, overlay link) is replaced."""
    i = report.index("## Reading, line by line")
    return report[i:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run"); ap.add_argument("out")
    ap.add_argument("--pages", required=True)
    ap.add_argument("--photos", required=True, help="folder of the published photographs, relative to the repository")
    ap.add_argument("--note", required=True, help="text file: the statement put on top of every page")
    ap.add_argument("--title", default="1927 notebook")
    ap.add_argument("--sub", default="readings_corrected")
    a = ap.parse_args()
    import indicators, pipeline
    from edition import machine
    cal = machine.calibration(pipeline.defaults()["calibration"])
    man = json.load(open(f"{a.run}/pages.json"))
    note = open(a.note, encoding="utf-8").read().strip()
    quote = "\n".join("> " + ln if ln.strip() else ">" for ln in note.split("\n"))
    pages = indicators.page_list(a.pages)
    os.makedirs(a.out, exist_ok=True)
    rel = os.path.relpath(os.path.join(HERE, a.photos), os.path.join(HERE, a.out) if not os.path.isabs(a.out) else a.out)
    listing = []
    for i, k in enumerate(pages):
        m = man[k - 1]
        src = f"{a.run}/{m['name']}.md"
        if not os.path.exists(src):
            print(f"page {k}: no report {src}")
            continue
        assert os.path.exists(os.path.join(HERE, a.photos, m["photo"])), f"{m['photo']} is not among the published photographs"
        nav = [f"[photograph]({rel}/{m['photo']})"]
        if i > 0:
            nav.append(f"[previous page read](p{pages[i - 1]:03d}.md)")
        if i + 1 < len(pages):
            nav.append(f"[next page read](p{pages[i + 1]:03d}.md)")
        nav.append("[all pages](README.md)")
        head = [f"# {a.title}, page {k} of the photographs ({m['photo']}, {SIDE.get(m['side'], m['side'])})", "", " · ".join(nav), "", quote, ""]
        text = "\n".join(head) + "\n" + body_of(open(src, encoding="utf-8").read())
        open(f"{a.out}/p{k:03d}.md", "w", encoding="utf-8").write(text)
        f = indicators.page_figures(a.run, a.sub, m["name"], cal)
        listing.append(dict(page=k, name=m["name"], photo=m["photo"], side=m["side"], file=f"p{k:03d}.md", **{x: (round(v, 2) if isinstance(v, float) else v) for x, v in f.items()}))
    json.dump(listing, open(f"{a.out}/pages.json", "w"), indent=1)
    print(f"{len(listing)} pages -> {a.out}")


if __name__ == "__main__":
    main()
