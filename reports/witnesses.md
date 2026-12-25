# Blind readings against the transcription

*25 Dec 2026.  Tool `scripts/witnesses.py`; readings `reports/witnesses_eye_readings.json`; table
`reports/witnesses.tsv`.*

The experiments of the last days left behind readings of transcribed pages by readers who did not know the
transcription.  Where several of them agree on a word that the transcription does not have, the transcription
may be what is wrong.  This report collects those places.  Nothing is changed in the transcription: the
places are entered in `notes/transcription_doubts.md` and shown on their page of the edition.

## The witnesses

1. **Image-only readers** (`config/eye.md`): an Opus reader that gets the row images of a page and a gallery
   of labelled outlines from other pages, no recogniser's reading and no transcription.  19 pages have such
   a reading (1-5, 16-18, 24, 26-29, 32, 39-43).  Archived in `reports/witnesses_eye_readings.json` (1,063
   rows of 15 readers, the control arms and the Sonnet readers included and named).  This run uses the six
   full readers of the fold experiments: 16 pages, 369 rows; pages 41-43 have three readers, the other
   thirteen one.
2. **The raw letters of the recogniser of the fold**: a network that was trained without the page, read
   out before any dictionary or language model is applied.  It cannot prefer a word because it is good
   German; it can only give letters ("zeiget", "frolgendes", "agewoönlichen").
3. For some places also the chain's blind reading, judges with labelled outlines, or the sense.

The image readers and the chain share a reader's sense of German; the raw letters do not.  A place is
taken only if the raw letters point the same way, or three readers agree.

## The rule and what it gives

`witnesses.py find` aligns every reading word by word with the transcribed row and lists each word a
reader has otherwise: 118 places on 60 of the 369 rows, 29 of them a difference in the ending alone (the
script often leaves endings out; these are not doubts).  For each place it gives how many readers of the row
have that word, how many have the transcription's, and whether the stretch of raw letters under the word
is nearer to the readers' word.

Rule, fixed before the entries were made: every reader of the row has the same other word, it is not an
ending alone, and the raw letters are nearer to it by 0.10 or more (likeness = 1 - edit distance / length)
or three readers agree.  21 places meet it.  Five are short forms (haben / hat, Gründe / Grund, von / der,
die / der, werden / wird) and stay in the table only.  The other sixteen places make fourteen rows; with
two rows that miss the rule because one of three readers has a gap or another word there (41.23, 43.20),
they are these:

| row | transcription | the blind witnesses | raw letters |
|---|---|---|---|
| 1.02 | von der die Vorlesungen behandeln | von der die Vorlesung handeln soll | hundel soll |
| 1.05 | zum Ausdruck gemacht wird | zum Ausdruck gebracht wird | gebracht |
| 1.13-14 | das Schliessen in eine Anwendung von Rechenregeln hinzusehen. Logische | das logische Schliessen in eine Anwendung von Rechenregeln umzusetzen | mizetzen |
| 2.03 | von den Wissenschaften und ... von der mathematischen Welt | von der wissenschaftlichen und ... von der mathematischen Welt | von der wissjeln |
| 2.04 | nicht allzu freundlich gegrüsst worden | nicht allzu freudig begrüsst worden | freidinge begrüsst |
| 2.13 | Im allgemeinen, brauchen wir durch das | im gewöhnlichen Gebrauch werden durch das | agewoönlichen |
| 5.09 | das Verhältnis der Logik und Mathematik | das Verhältnis von Logik und Mathematik | von |
| 16.10 | Notwendigkeit der dritten Formel | Entbehrlichkeit der dritten Formel | entbehrlichkeit |
| 17.17 | darunter kommt ¤ nicht vor | darin kommt ¤ nicht vor | dari |
| 26.01 | sofern man ¤ | sooft man ¤ | simt |
| 41.02 | und dieses gelangt mit Hilfe des Schemas | und dieses gelingt ... (3 of 3) | gelängt |
| 41.03 | würde genügen vorliegendes Schema | würde genügen folgendes Schema (3 of 3; two judges) | frolgendes |
| 41.23 | gilt noch, wenn | gilt auch noch, wenn (3 readers) | gilt auch noch |
| 42.06 | scheitert sich, wenn wir unsere Wertung so modifizieren | zeigt sich, wenn ... (3 of 3) | zeiget |
| 43.02 | Beweis so angerichtet, dass | Beweis so eingerichtet, dass (3 of 3) | ein gerchte |
| 43.20 | alle Hinterglieder der Axiom??. | alle Hinterglieder der Axiome zusammen. (2 of 3) | axiome zusammen |

16.10, 41.02 and 41.03 were entered before on other tests (`reports/investigation.md`,
`reports/hertz_checks.md` 2f) and come out again here.  The other thirteen are new.  In nearly all of
them the witnesses' wording is also the idiomatic one ("zum Ausdruck gebracht", "freudig begrüsst",
"zeigt sich"), which the raw letters could not know.

## What it does not show

* On thirteen of the sixteen pages there is one image-only reader; the rule then rests on that reader and
  the raw letters.  A place where the single reader and the letters agree by chance on a wrong word is possible;
  none of the thirteen has been before a judge with labelled outlines.
* The other way round is as frequent: where the chain is confident and differs from the transcription, the
  image readers side with the transcription about as often as with the chain on the small words
  (42.19 "besteht", three of three against the chain's "steht").  The list is where to look, not a list of
  errors.
* 56 of the 75 transcribed fold pages have no image-only reading.  One reading of a page costs about 42,000 tokens; the
  raw letters of every transcribed page exist already.

## Reproduce

```
scripts/witnesses.py find reports/witnesses_eye_readings.json --readers f0_a,f0_b,f2_a,f2_b,g8,g8_degraded --out reports/witnesses.tsv
```
