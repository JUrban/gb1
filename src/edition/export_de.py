"""Write the expert transcription as marked-up German, one file per transcription block:
transcription/de/pNNN.md (or pNNN-MMM.md for blocks spanning several manuscript pages)."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from edition.german import render  # noqa: E402

ROOT = "/project"


def block_name(pages):
    return f"p{pages[0]:03d}" if len(pages) == 1 else f"p{pages[0]:03d}-{pages[-1]:03d}"


def main():
    P = json.load(open(f"{ROOT}/data/transcript/pages.json"))
    n = 0
    for b in P:
        txt = render(b["tokens"], paragraphs=b["par"]).strip()
        if not txt:
            continue
        open(f"{ROOT}/transcription/de/{block_name(b['pages'])}.md", "w", encoding="utf-8").write(txt + "\n")
        n += 1
    print("blocks written", n)


if __name__ == "__main__":
    main()
