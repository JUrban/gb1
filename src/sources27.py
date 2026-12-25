"""The transcription of the 1927 lecture as a text source (lexicon, language model, candidate vocabulary,
templates of synthetic lines).

It is left out (empty) when the environment variable GB_NO_1927 is set.  That is the setting for everything
that is to be tested on the photographs of the 1927 lecture: a language model, a word list or a recogniser
that has seen the transcription of the pages it is asked to read is not being tested.  Whatever is built
this way records it (info.json of a language model, the head of a readings file, args.json of a training).
With GB_1927_PART=FILE besides, the text of FILE stands in for the lecture (see part_file); that is recorded too."""
import os

PATH = "/project/data/lm/bernays_1927.txt"


def without_1927() -> bool:
    return bool(os.environ.get("GB_NO_1927"))


def part_file():
    """A text file with part of the transcription (GB_1927_PART, read only together with GB_NO_1927): what a test
    on the photographs of the *other* pages may know of the notebook, e.g. the pages 1-10 for a read of page 12 on."""
    return (os.environ.get("GB_1927_PART") or None) if without_1927() else None


def lecture_1927() -> str:
    if without_1927():
        return open(part_file(), encoding="utf-8").read() if part_file() else ""
    return open(PATH, encoding="utf-8").read()
