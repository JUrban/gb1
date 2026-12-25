"""The transcription of the 1927 lecture as a text source (lexicon, language model, candidate vocabulary,
templates of synthetic lines).

It is left out (empty) when the environment variable GB_NO_1927 is set.  That is the setting for everything
that is to be tested on the photographs of the 1927 lecture: a language model, a word list or a recogniser
that has seen the transcription of the pages it is asked to read is not being tested.  Whatever is built
this way records it (info.json of a language model, the head of a readings file, args.json of a training)."""
import os

PATH = "/project/data/lm/bernays_1927.txt"


def without_1927() -> bool:
    return bool(os.environ.get("GB_NO_1927"))


def lecture_1927() -> str:
    return "" if without_1927() else open(PATH, encoding="utf-8").read()
