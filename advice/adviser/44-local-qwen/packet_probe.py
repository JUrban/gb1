"""Synthetic packet and publication probes. See cross-page.md for their revision history."""

from argparse import Namespace
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image
SRC = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SRC / "scripts/ms1927"))
import collate as c


def edit(op, row, where, text="", src="synthetic", cert=90):
    return dict(row=row, op=op, where=where, text=text, src=src, cert=cert, seen="")


def words(*items):
    return [dict(pg=p, row=r, k=k, text=t, struck=False) for p, r, k, t in items]


def texts(T):
    return [t["text"] for t in T]


def context(lists):
    return SimpleNamespace(run="synthetic", lists_of="synthetic", lists=lists,
                           holders={"B": ["A"]})
def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def row(number, text, *sources):
    return dict(line=number, lm_text=text, layout_sources=sources)


def packet_fixture(case, mapping, running_x, running_y, physical_x, physical_y):
    run = case / "run"
    run.mkdir(parents=True)
    put(run / "pages.json", [{"name": "X"}, {"name": "Y"}])
    mp = case / "map.json"
    put(mp, mapping)
    raw = {"X": physical_x, "Y": physical_y}
    running = {"X": running_x, "Y": running_y}
    for page in raw:
        (run / "pages").mkdir(exist_ok=True)
        im = Image.new("L", (90, 60), 230)
        im.save(run / "pages" / f"{page}.png")
        specs = [(str(i), [10, 5, 45, 28]) for i in [r["line"] for r in raw[page]]]
        put(run / "lines" / f"{page}.json", {"lines": [{"line": int(i), "bbox": box} for i, box in specs]})
        for sub, content in {"readings_corrected": raw[page],
                             "readings_corrected_layout_marked": running[page],
                             "readings_corrected_layout_survive": running[page]}.items():
            put(run / sub / f"{page}.json", {"lines": content})
    gallery = case / "gallery"
    put(gallery / "index.json", {"der": ["glyph.png"]})
    Image.new("L", (10, 10), 230).save(gallery / "glyph.png")
    editor, packet = case / "editor", case / "packet"
    notes = case / "doubts.tsv"
    args_e = Namespace(run=str(run), map=str(mp), numbers="1-2", names=None, out=str(editor),
                       sub="readings_corrected_layout_survive", append=False)
    args_p = Namespace(run=str(run), map=str(mp), numbers=None, names="X,Y", out=str(packet),
                       notation=None, gallery=str(gallery), editor=str(notes), editor_rows=f"{editor}_rows.json")
    return args_e, args_p, notes, packet


def packet_probes(root):
    o = io.StringIO()
    X = [row(5, "local")]
    Y = [row(5, "wire center strand")]
    Xrun = [row(5, "local ~~wire~~ strand", ("X", 5, 1), ("Y", 5, 1), ("Y", 5, 3))]
    Yrun = [row(5, "center", ("Y", 5, 2))]
    args_e, args_p, notes, packet = packet_fixture(root / "foreign", {"X": 1, "Y": 2}, Xrun, Yrun, X, Y)
    notes.write_text("01.00\tstrand\tforeign doubt\tcheck\n", encoding="utf-8")
    with patch.object(c, "HERE", str(root)), redirect_stdout(o):
        c.editor_packet(args_e)
        c.packet(args_p)
    a = (packet / "page001/rows.tsv").read_text().splitlines()[1].split("\t")
    b = (packet / "page002/rows.tsv").read_text().splitlines()[1].split("\t")
    assert a[1] == "1:local"
    assert b[1] == "1:~~wire~~ 2:center 3:strand"
    assert "words 1, 3" in b[2] and "page 1" in b[2]
    assert "foreign doubt" not in a[3] and "foreign doubt" in b[3]
    print("packet: strike mark and doubt follow their physical row. The range excludes word 2.")

    args_e, args_p, notes, packet = packet_fixture(root / "duplicate", {"X": 1, "Y": 1}, X, Y, X, Y)
    args_p.names = "X"
    notes.write_text("01.00\tlocal\tfirst part doubt\tcheck\n", encoding="utf-8")
    with patch.object(c, "HERE", str(root)), redirect_stdout(o):
        c.editor_packet(args_e)
        c.packet(args_p)
    rows = json.loads(Path(args_p.editor_rows).read_text())
    assert [(r["id"], r["name"]) for r in rows] == [("01.00", "X"), ("01.00", "Y")]
    a = (packet / "page001_X/rows.tsv").read_text()
    b = (packet / "page001_Y/rows.tsv").read_text()
    assert "first part doubt" not in a and "first part doubt" in b
    print("packet: duplicate editor row IDs route first-part doubt to the second part; explicit --names X also emits Y")


def edition_probe(root):
    machine = SimpleNamespace(calibration=lambda _: None, cased=lambda x: x,
                              for_translation=lambda ws: " ".join(w["tok"] for w in ws))
    modules = {"edition": SimpleNamespace(machine=machine),
               "pipeline": SimpleNamespace(defaults=lambda: {"calibration": "synthetic"})}
    initial = {"A": words(("A", 5, 1, "alpha"), ("B", 5, 1, "beta")),
               "B": words(("B", 0, 1, "origin"))}
    E = {"B": [edit("replace", 5, "1", "corrected")]}
    ctx = context(initial)
    output = root / "applied"
    args = Namespace(run=ctx.run, map=None, out=str(output), dirs="", min=60)
    with patch.object(c, "a", ctx), patch.object(c, "setup"), patch.object(c, "all_edits", return_value=E), \
         patch.object(c, "page_rows", return_value={0, 5}), redirect_stdout(io.StringIO()):
        c.cmd_apply(args)
    data = json.loads((output / "A.json").read_text())
    assert data["collated"] is False and data["changed_by_the_collation_of"] == ["B"]
    assert texts(data["tokens"]) == ["alpha", "corrected"]

    published = root / "edition"
    put(published / "pages.json", [{"run": "synthetic", "name": page, "page": i, "file": f"{page}.md",
                                    "H": 2, "M": 0, "L": 1, "U": 0, "words": 7}
                                   for i, page in enumerate(("A", "B"), 1)])
    body = "# Page\n\n> Existing short note\n\n## Running German text\n\noriginal"
    for page in ("A", "B"):
        (published / f"{page}.md").write_text(body)
    note = root / "note.md"
    note.write_text("New synthetic note", encoding="utf-8")
    args = Namespace(run=ctx.run, dir=str(published), applied=str(output), note=str(note), only=None, skip=None)
    with patch.object(c, "HERE", str(root)), patch.dict(sys.modules, modules), redirect_stdout(io.StringIO()):
        c.cmd_edition(args)
        c.cmd_edition(args)
        glued = words(("B", 5, 1, "¤beta"))
        applied, rejected = c.apply(glued, [edit("formula", 5, "1", "$u$")], page="B")
        assert not rejected and c.collated_text(applied, lambda _: dict(tok="⟨…⟩")) == "$u$ beta"
    a, b = [(published / f"{page}.md").read_text() for page in ("A", "B")]
    updated = json.loads((published / "pages.json").read_bytes())[1]
    assert updated["confidence_words"] == 3 and updated["words"] == 1
    assert a == body and "applied, in the text of [page 1](A.md)" in b
    assert b.count("> New synthetic note") == 2
    print("edition: B claims correction is in A, but uncollated A remains untouched; repeat of an untagged note appends a duplicate")
    print("edition: filling a glued formula gives the unchanged neighboring word the formula's confidence and bypasses its previous mark")

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as sandbox:
        root = Path(sandbox)
        packet_probes(root)
        edition_probe(root)
