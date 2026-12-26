"""Five independent reference texts. Supply the original files locally. No network or execution of TeX."""

import hashlib
import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path

# Short label, relative to www.gutenberg.org/, sha256 of the downloaded file.
SOURCES = {
    "Dedekind": (
        "files/21016/21016-t.zip",
        "349ee81a9e40e2482a4802a20497dc057f6e7e471a330ad0d78b0d0a9377fe65",
    ),
    "Frege": (
        "cache/epub/48312/pg48312.txt",
        "ac94beebe21516d9eb0634897c4a7eeae0d78be8eba92a3b3605a2dc1eb3d522",
    ),
    "Couturat": (
        "files/10836/10836-t.zip",
        "9f728d778208d78ddfdd4c7bb1bc4bc024bf1c64f2eb4ce2abd37d305aaa1363",
    ),
    "Russell": (
        "files/41654/41654-h/41654-h.htm",
        "26370ea72ab041e6082cebf837ea6eead7c5ee7b9b96abc0f2336eab4785c581",
    ),
    "Principia": (
        "files/78050/78050-h/78050-h.htm",
        "3428ac7ea3ac5b6b52c95059d7ab2195b78ec189807e1c2861c72a8b200f2d43",
    ),
}


def read(root, label):
    rel, digest = SOURCES[label]
    path = Path(root) / Path(rel).name
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(
            f"{path.name} differs from the reference release. Check the edition."
        )
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            (name,) = [f for f in z.namelist() if f.endswith(".tex")]
            return z.read(name).decode("latin1").replace("\r", "")
    return data.decode("utf-8-sig").replace("\r", "")


class Prose(HTMLParser):
    def __init__(self, inspect):
        self.inspect = inspect
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if self.inspect and tag == "img":
            self.parts.append(" $" + (dict(attrs).get("data-tex") or "[image]") + "$ ")

    def handle_data(self, data):
        self.parts.append(data)


def sections(label, s, inspect=False):
    if label in ("Russell", "Principia"):
        s = (
            s.split('<div class="transnote')[0]
            .split("<h2 title='INDEX'>")[0]
            .split("*** END OF THE PROJECT GUTENBERG")[0]
        )
        parts = re.split(r'<span class="pagenum" id="Page_(\d+)">\[Pg \d+\]</span>', s)
        for n, t in zip(parts[1::2], parts[2::2], strict=True):
            # Leave equation images out. Text hit locations should be checked in the original.
            parser = Prose(inspect)
            parser.feed(t)
            parser.close()
            t = "".join(parser.parts)
            if t.strip():
                yield f"p.{n}", t
    elif label == "Frege":
        parts = re.split(r"^§ (\d+)\. ", s.split("Fußnoten:")[0], flags=re.M)
        for n, t in zip(parts[1::2], parts[2::2], strict=True):
            yield f"§{n}", t.replace("_", "")
    else:
        if label == "Dedekind":
            sections = re.split(
                r"^\\mypara\{\d+\.\}", s.split("% [File: 121.png]")[0], flags=re.M
            )[1:]
            assert len(sections) == 172
        else:
            sections = re.split(
                r"^\\section\{", s.split("\\begin{theindex}")[0], flags=re.M
            )[1:]
            assert len(sections) == 60
        for n, t in enumerate(sections, 1):
            if inspect:
                yield f"§{n}", t
                continue
            t = re.sub(r"%[^\n]*|\\(?:label|index|begin|end)\{[^{}]*\}", " ", t)
            t = re.sub(r"\\[A-Za-z]+|[{}~$]", " ", t)
            yield f"§{n}", t
