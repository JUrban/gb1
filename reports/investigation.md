# A word the transcription does not have: Hertz's *abundant*

25 Dec 2026.  A case study of testing a reading against the ink, prompted by an external review
(`advice/Bernays-investigation.md`, not in the repository) and done with the tools of
`reports/corrector.md`.  Nothing here changes `PB-MathLog27-30.tex`; the places are entered in
`notes/transcription_doubts.md` as candidates for an expert.

## The claim

On pp. 37–40 Bernays reports Paul Hertz's theory of systems of sentences.  The working transcription
reads the recurring technical word as *evident* ("Evidente Sätze. Ein Satz heisst evident wenn …",
"Satz von der Vermeidbarkeit evidenter Sätze beim Beweis von evidenten? Sätzen"), with a question
mark of its own, and at two places leaves the letters it saw ("eines unabhängigen in ab wendnts?
Axiomsystems", p. 37; "ein unabhängiges in ab wendnts Axiomsystem", p. 38).

In the cross-validated run of this chain (p. 37 held out) the text reader had restored *abundante
Sätze … abundant … inabundanten Sätzen* from the recogniser's letter traces, and the image reader had
confirmed it.  That counted as four word errors against the transcription.  The review pointed to
the source: Hertz, *Über Axiomensysteme für beliebige Satzsysteme, Teil II*, Math. Annalen 89 (1923).
I read the scan (Göttinger Digitalisierungszentrum; `robots.txt` allows it):

- p. 93, § 4 **Abundanz**, Definition 57: "In bezug auf ein abgeschlossenes Satzsystem 𝔖 nennen wir
  *abundant* einen zu 𝔖 gehörigen Satz, der in einem zu 𝔖 gehörigen Satz eigentlich enthalten ist;
  einen nicht abundanten Satz nennen wir *inabundant*."
- p. 97, Lehrsätze 72, 73: for a system of inabundant axioms and an inabundant non-tautological
  sentence there is an *inabundant proof* (Definition 71: a proof "ohne … abundante und tautologische
  Sätze"); Lehrsatz 76 speaks of "ein System unabhängiger inabundanter Axiome".

So Hertz has exactly the theorem Bernays states: abundant sentences can be avoided in the proof of
inabundant ones.  A plausible source is not a reading, though.  The question for the ink was:
is the stem *abund-*, and does the prefix *in-* stand where Hertz's statements need it?

## The test

Three kinds of reader, none of whom saw the transcription, the recogniser's output, the review or
each other's answers (Opus agents, each confined to its own folder; tool logs checked):

1. **The recogniser** (A1, p. 37 held out), letter trace without dictionary.
2. **Two unaided readers.**  Each got 30 anonymous row images in a different random order (the rows
   in question, rows of pp. 9, 16, 28, 35, 39, 52, 60 as other cases and controls) and a gallery of
   this hand's known outlines from other pages (none of the pages in question, so no example of the
   word).  Task: read what is visible, group outlines that recur, describe how members of a group
   differ, and only then propose names.  The rows were chosen with the review's kit (`desk.py focus`).
3. **Two judges.**  Each got the nine cuts of the recurring word and a list of eight candidate
   words (evident, abundant, independent, redundant, eminent, identisch, äquivalent, inhaltlich; "none
   of these" allowed), in opposite order for the two, and had to spell out for every candidate which
   signs it needs and which of them are in the ink.  A second question asked what stands before the
   stem (nothing / in / un / nicht / part of the stem / something else).

## What they found

**The stem.**  The recogniser's traces: `ajundente`, `abuldent`, `in abbendente`, `ajundentr`,
`inejendente`, `abundert`.  Both unaided readers put the nine outlines into one group and described the
same frame: a small first sign, a tall b- or t-like sign, n, a d-loop *set low*, n, a long t; adjective
endings -, -e, -er, -en, -es, and once a noun in -nz.  Not knowing the word, both named it
*independent* (45 % and 70 %) and both said the name rested on the ending only: no p, and the tall sign
unexplained.  Neither thought of *evident*, which has no n before the d.  The judges, given candidates:

| | abundant | independent | redundant | evident | none of these |
|---|---|---|---|---|---|
| judge a (abundant first in the list) | 62 | 12 | 8 | 3 | 25 |
| judge b (abundant last in the list) | 90 | 2 | 5 | 1 | 4 |

Their reasons agree: a loopless b as in *gebunden*, *verbindung*; the nd-loop below the line, which in
this script writes the u; n and long t; -nz in the noun.  The main doubt of judge a: the small joined
first sign of the plain form has no gallery example as *a-*.

**The prefix.**  Where is there something before the stem?

| place | transcription | all four readers see | reading |
|---|---|---|---|
| p. 37 row 13 (twice) | Evidente Sätze … heisst evident | stem only | abundante Sätze … heisst abundant |
| p. 37 row 17 | eines unabhängigen in ab wendnts? Axiomsystems | detached small sign and a dot, after *unabhängigen* | eines unabhängigen **in**abundanten Axiomensystems |
| p. 37 row 18 | Vermeidbarkeit evidenter Sätze | stem only | Vermeidbarkeit abundanter Sätze |
| p. 37 row 19 | evidenten? Sätzen | a second small sign joined on (both judges, one unaided reader; the other saw the plain form) | **in**abundanten Sätzen |
| p. 37 row 23 | ist hier evident, weil | stem only | ist hier abundant, weil |
| p. 38 row 11 | unabhängiges in ab wendnts Axiomsystem | detached small sign and a dot, after *unabhängiges* | unabhängiges **in**abundantes Axiomsystem |
| p. 38 row 16 | bei Zulassung evidenter Sätze | stem only | bei Zulassung abundanter Sätze |
| p. 40 row 12 | [Evidenz?] | stem only, noun in -nz | (Verzicht auf die) Abundanz |

The prefix stands at the three places where Hertz's statements need the negative (an independent
*inabundant* system of axioms, twice; the proof of *inabundant* sentences) and at none of the five
where they need the positive.  The judges read the detached sign as *in* (62 % and 82 %), not *un*
(an s-shaped sign in this hand) and not *nicht*.  The transcriber's own "in ab wendnts" stands at
exactly the two places with the detached sign and is the same reading letter by letter:
in-ab-(u)nd-(a)nt-(e)s.  Bernays's definition on p. 37 is Hertz's too: a sentence is abundant if it
arises from another sentence of the system "dadurch, dass man im Vorderglied ein Element hinzufügt".

Two of these places were predictions in the sense of the review: p. 38 was read by nothing of this
chain before, and the review had named in advance where the prefix should be (row 11) and where not
(row 16).  Both came out.  Its third, more speculative prediction did not: on p. 40 it expected
*Inabundanz*; all four readers see the plain noun.

**Controls.**  p. 35 row 4, transcribed "evidente Implikationsformel", is *not* the same stem: both
unaided readers, both judges (93 %, 96 %) and the recogniser's trace read *eigentliche* there (a word
Hertz uses constantly).  p. 60 row 6: the formula after it is one with (Ex), so the sense asks for
*Seinszeichen*; the ink has *Allzeichen* (87 %, 90 %), as the transcription says with an editorial note.
The readers do not write what the mathematics wants.

## Other places examined the same way

| place | transcription | readers | note |
|---|---|---|---|
| p. 16 row 10 | Notwendigkeit der dritten Formel | *Entbehrlichkeit* (both unaided readers; both judges 85 %; the recogniser; the chain in the fold run) | the outline is the same as *Entbehrlichkeit* on p. 9 row 3 and differs from *Notwendigkeit* on p. 52 row 3.  The review also checked the mathematics: the third formula follows from the first two (a 19-line derivation, verified by its script), so "dispensability" is what the heading should say. |
| p. 35 row 4 | evidente Implikationsformel | *eigentliche* (all) | see controls |
| p. 40 row 13 | [Vertauschung?] auf die | *Verzicht* (55 %, 75 %; one unaided reader 50 %) | faint strip; already suspected in the doubts file |
| p. 60 row 6 | All-zeichen | *Allzeichen* | transcription confirmed |

## What this does and does not show

- The readers are language models, not palaeographers.  Their agreement is evidence, not a verdict; the
  places go to an expert with the cuts and the source.  Inflection endings were mostly not decided.
- The gallery cannot contain *abundant* (no page with the word was allowed in), so the stem was
  identified from its parts (b, low nd, nt/nz) and by exclusion of the rivals.
- For the measurement of the chain: five of its "errors" on the folds (four on p. 37, one on p. 16) are
  places where it is very probably right and the transcription wrong.  A reference with slips puts a
  floor under every error figure in `reports/corrector.md`; how high that floor is, is not known yet.
- For the method: an independent reader who sees only ink, then a judge who has to account for every
  sign of every candidate, with the candidate order reversed and with controls that the sense would get
  wrong, separates "it fits the story" from "it is in the ink" at a cost of about 0.6 M agent tokens
  for 17 rows.  That is far too dear for every row and well spent on the words an edition will be
  quoted for.

A by-product: reading rows from the image alone with nothing but the gallery, the two unaided readers
had 31 % and 35 % word errors on the 14 rows with an exact transcription (84 words; punctuation
ignored; the disputed stem counted as right either way).  The trained recogniser with its language
model has 26 % on the same rows.  A reader without any training on this hand is that close.

Answers of all four readers, the keys to the anonymous file names and the instructions:
`data/agents/investigation/` (local).  Scan of Hertz 1923: public domain, not in the repository.
