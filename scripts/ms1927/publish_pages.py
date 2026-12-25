"""Page reports of a run, made ready for the repository.

    python scripts/ms1927/publish_pages.py RUN OUT --pages 17-19,22-38 --photos photos/PB-Vorl1927 --note FILE [--title T]
                                           [--also RUN2 PAGES2 ...] [--numbers MAPPING]

RUN is a folder of `pipeline.py read` whose pages went through `pipeline.py passes apply` (so RUN/<name>.md exists
for them); pages are positions in RUN/pages.json, counted from 1.  For every page OUT/pNNN.md is written: the
report as the pipeline made it, with a new head (title, link to the published photograph, links to the
neighbouring pages) and, in a quote block on top, the text of FILE: what the reader must know about how far
the reading can be trusted.  The page image and the overlay of the row finder are not copied (they are
derived from the photograph, which is linked).  OUT/pages.json lists what was written, with the run's own
figures per page (scripts/ms1927/indicators.py).  Nothing is read but RUN and FILE; no transcription.

`--also RUN2 PAGES2` (may be repeated) adds pages of another run after the first ones: one folder, one
pages.json, and the links to the previous and the next page run through all of them in the order given.
The runs must count their pages alike (the same page images at the same positions) for the pages named.
`--numbers MAPPING` (annotations/ms1927/mapping.json: page image -> the number the writer put on the page, made
by eye before any reading; with `recovered` for the loose leaves) puts that number into the head of each page
and into pages.json.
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
    ap.add_argument("--numbers", help="JSON: {pages: {page image: writer's page number or null}, recovered: {...}}")
    ap.add_argument("--also", nargs=2, action="append", default=[], metavar=("RUN", "PAGES"), help="pages of another run, put after the first ones (may be repeated)")
    a = ap.parse_args()
    import indicators, pipeline
    from edition import machine
    cal = machine.calibration(pipeline.defaults()["calibration"])
    note = open(a.note, encoding="utf-8").read().strip()
    quote = "\n".join("> " + ln if ln.strip() else ">" for ln in note.split("\n"))
    items = []                                                  # (run, position, entry of that run's page list)
    for run, spec in [(a.run, a.pages)] + [tuple(x) for x in a.also]:
        man = json.load(open(f"{run}/pages.json"))
        items += [(run, k, man[k - 1]) for k in indicators.page_list(spec)]
    pages = [k for _, k, _ in items]
    assert len(set(pages)) == len(pages), "a page is named twice"
    names = {}
    for run, k, m in items:                                     # one position, one page image, in every run
        assert names.setdefault(m["name"], k) == k, f"{m['name']} stands at two positions"
    os.makedirs(a.out, exist_ok=True)
    rel = os.path.relpath(os.path.join(HERE, a.photos), os.path.join(HERE, a.out) if not os.path.isabs(a.out) else a.out)
    listing, numbers = [], {}
    if a.numbers:
        j = json.load(open(a.numbers))
        numbers = {**j.get("pages", j), **j.get("recovered", {})}
    for i, (run, k, m) in enumerate(items):
        src = f"{run}/{m['name']}.md"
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
        no = numbers.get(m["name"])
        head = [f"# {a.title}, page {k} of the photographs ({m['photo']}, {SIDE.get(m['side'], m['side'])})"
                + (f": the writer's page {no}" if no is not None else ""), "", " · ".join(nav), "", quote, ""]
        text = "\n".join(head) + "\n" + body_of(open(src, encoding="utf-8").read())
        open(f"{a.out}/p{k:03d}.md", "w", encoding="utf-8").write(text)
        f = indicators.page_figures(run, a.sub, m["name"], cal)
        listing.append(dict(page=k, name=m["name"], photo=m["photo"], side=m["side"], file=f"p{k:03d}.md", number=no, run=os.path.basename(os.path.normpath(run)), **{x: (round(v, 2) if isinstance(v, float) else v) for x, v in f.items()}))
    json.dump(listing, open(f"{a.out}/pages.json", "w"), indent=1)
    print(f"{len(listing)} pages -> {a.out}")


if __name__ == "__main__":
    main()
