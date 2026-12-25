# Photographs of the lecture manuscripts

Copies of the photographs that came with the project (`readme.txt`, item 2: "photos of originals for the
lectures").  They are here so that everyone working on the repository reads the same images.

| folder | manuscript | photographs | state in this project |
|---|---|---|---|
| `PB-Lect29-30/` | Paul Bernays, *Mathematische Logik*, Göttingen 1929/30 (Hs 973:212; 125 pages, Gabelsberger shorthand) | 68 | the manuscript of the edition in `edition/`; transcribed in `PB-MathLog27-30.tex`, aligned line by line in `annotations/align/` |
| `PB-Vorl1927/` | Paul Bernays, *Mathematische Logik*, Göttingen 1927(?) | 61 | transcribed in `PB-MathLog27-30.tex` (by manuscript page, not by line); not yet read by the pipeline |
| `PB-Lect34LogKalk/` | Paul Bernays, lecture of 1934 on the logical calculus | 33 | no transcription in this repository; not yet read |

Reading the second and third manuscript as well as the methods allow is the long-term aim of the work.

## What these files are

Each file is a copy of a supplied JPEG photograph **with its embedded metadata removed** and its image data
untouched (`scripts/strip_photo_metadata.py`): the supplied files recorded where and when each photograph was
taken, the device, and in some cases a name, none of which belongs in a public repository.  Quantisation
tables, Huffman tables and the compressed image data are copied byte for byte, so the decoded pixels are
identical to the originals (checked for every file).  Where the original said that the picture is to be shown
rotated, that one flag is kept (17 files).

`MANIFEST.tsv` in each folder lists, per file, the SHA-256 of the copy and of the supplied original, the
size in pixels and the orientation flag.  The originals are pinned in `SOURCES.sha256` and stay unchanged
outside the repository (`python scripts/check_sources.py`); the file names are the originals'.  On the
supplier's disk two folder names contain a character that does not survive everywhere (`PB-Lect29/30`,
`PB-Vorl1927?`); here they are `PB-Lect29-30` and `PB-Vorl1927`.

Some of the camera files carried an artist and copyright entry of the person who took the photographs; it is
not reproduced here.  The manuscripts are in the Bernays papers in Zurich.  Nothing in this repository grants
rights in the manuscripts or the photographs: ask before reusing them outside this project.

## Evaluation boundary

The six test pages of the 1929/30 manuscript (25, 45, 64, 85, 91, 113) have been read and scored once and are
spent; nobody should tune on them.  The 1927 photographs have **not** been read by any model of this project
yet: the first reading from the photographs is planned as a test of the whole chain on new material
(`notes/NOTEBOOK.md`), so please do not publish readings of them into training or retrieval material before
that test is recorded.
