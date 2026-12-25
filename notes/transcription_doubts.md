# Possible problems in the expert transcription, noticed during line alignment

Status: **unverified observations** made by alignment sub-agents (model output)
while placing the transcription on the manuscript lines.  They compare ink
with tokens by shape and count only; none has been checked by a reader of
Gabelsberger.  They are candidates for the evidence log of the edition, not
corrections.  Line ids refer to `data/seg_preview/pNNN.jpg`.

| page | line | observation |
|---|---|---|
| 25 | 6 | outline at "die Logik" is identical to "die Negation" on lines 3 and 11 → possibly "die Negation nicht charakterisieren" |
| 30 | 1 | ink seems to read "von 0 bis 1"; "von" missing in transcription |
| 53 | 23 | small, possibly cancelled, outline before „Ersatzregeln" has no token |
| 88 | 12 | last formula looks like Φ(a); transcription has ψ(a) |
| 88 | 15 | second "eindeutig" (token 146) seems to have no ink of its own |
| 89 | 4 | extra formula (Ex)(Φ(x)&Ψ(x)) at the right is not transcribed |
| 89 | 13 | parenthetical remark at the right, starting („identisch" …, not transcribed |
| 89 | 14 | one or two outlines after „identisch wahr" (possibly "einer Formel") have no tokens |
| 92 | 1 | colon visible after "Entscheidungsproblems"; transcription has a period |
| 92 | 18 | whole line not transcribed: "… . Ableitbarkeit von A_1 & … & A_k → S." |
| 92 | – | tokens 161-163 ("Bzw der Widerspruchsfreiheit") are cut off at the bottom page edge and not segmented |
| 97 | 8-9 | "ist überführt wie in" may be "ist überführbar in" |
| 118 | 6-7 | token 49 ("Erst?") has no matching outline on line 7; may belong to the cancelled end of line 6 |
| 1 | 3 | manuscript has a comma after "symbolische Logik" that the transcription lacks |
| 1 | 15 | struck-out false start (same outlines as "Dieser Gedanke" on p. 2), not transcribed |
| 2 | – | "brauchen" (token 142) corresponds to only a tiny tick (the same tick stands for "braucht" on p. 11) |
| 6 | 2,3,4,6 | struck-out drafts of the horse example, not in the transcription |
| 11 | – | "entlegen" (token 117) is probably "entnehmen" |
| 17 | – | outline for "von" in "System von Pr. Math." looks like "der" |
| 39 | 9-11 | probable eye-skip: line 9 ends "erfüllt, weil" + one sign, line 10 (a_k, k≥6, about ten shorthand signs) ends again "erfüllt, weil", line 11 starts "sie ja nur…"; line 10 has no tokens |
| 39 | – | token 94 is written "a_0…a_{k-1} → a_k, k = 1,…,4" in the manuscript, not a_0 a_1…a_5 |
| 39 | 16 | formula line inside a gap also contains about four untranscribed shorthand signs |
| 91 | 12-13 | after "Variable" a blot and a small sign (als? / All-): a word may be missing, or "Allvariable" straddles the line break |
| 91 | 14 | "Dann ist" (tokens 156-157) = two tiny signs left of line 14, outside all line boxes |
| 113 | 2 | comma-like mark after "Stufe" not in the transcription |
| 23 | – | tokens 140-156 (last line "2.) Weglassung … sind.") are cut off at the page bottom and not segmented |
| 37 | – | token 136 "si" is probably "so" |
| 43 | 11 | one outline more than tokens; the extra one matches "entweder" on p. 37 line 1 → possibly "nur entweder triviale Sätze" |
| 51 | – | formula 82 has "(x - 2)"; manuscript reads (x−y). Formula 57 lacks the leading "<" of "<(x,y)" |
| 51 | – | tokens 112-157 ("Addition from p. 54 … ausgeschaltet werden.") are written on p. 54, not on p. 51 |
| 65 | – | manuscript has "und von Disjunktionsgliedern" (second "von" missing); "durch" written as ditto mark on lines 9 and 14; token 167 "Weglasssen" is a typo |

## From the second-pass review of the translation (2026-12-23)

Observations of the four second readers while comparing German and English.
These are **conjectures from grammar and context only** — no sign evidence yet.
They are listed so that the recogniser's optical evidence can be consulted at
exactly these places (`src/htr/evidence.py`: does the outline support the
transcribed word or the conjectured one?).  Nothing has been changed in the text.

| page | transcribed | conjecture / remark |
|---|---|---|
| 1 | "in eine Anwendung von Rechenregeln hinzusehen" | verb does not fit |
| 2 | "brauchen wir … überblicken" | "können"? |
| 3–5 | "Übersetzungen von Hertz" | "Untersuchungen"? |
| 3–5 | "Die Deutung der theoretischen Logik" | "Bedeutung"? |
| 3–5 | "Urteile sind zweier Form"; "hier nicht uns erörtern müssen?"; "über die log" (breaks off) | corrupt |
| 7 | "rechten Gesetze" | "Rechengesetze"? |
| 8 | "die darstellende Wahrheitsfunktion" | "darzustellende"? |
| 8 | "des einen disjunktiven Gesetzes aus dem anderen" | "distributiven"? |
| 10 | "identisch war" | "wahr" |
| 10 | "konjunktiven normal" | "Normalform" |
| 11 | "rein logisch entlegen kann" | "entnehmen"? |
| 13 | "Rezidualen" | "Reziproken"? |
| 13 | "entweder spitzwinkilig oder rechtwinklig" | the case "stumpfwinklig" of the premises is missing |
| 16 | "[lauter?]" | "letzten"? |
| 17 | "Man habe eg zwei Ausdrücke" | "eg" |
| 18–19 | "durch Einsetzung und $A \seq (B \seq A)$" | "aus"? |
| 22 | "Abhängigkeit vorhaben" | "vorhanden"? |
| 22 | English words "… or also" inside the German | transcriber's slip |
| 23 | "Die andere Formel lautet $\frE$" | "Endformel"? |
| 23 | "und I sind auch alle solche Formeln" | "Aus I"? |
| 24 | "mit Hilfe aus der Zeichen" | corrupt |
| 25 | "die Logik nicht charakterisieren" | "die Negation"? (also noted by the alignment reader) |
| 30 | "jedes Konjunktionsglied von $\frF$" | $\frN$? |
| 32 | "Unter die Prämissen ist Untersatz und Obersatz" | ungrammatical |
| 33 | "übereinliegen?" | |
| 35 | "stellt sich … das" | "dar"? |
| 37, 38 | "in ab … wendnts"; "Es sei speziell bei? $A$ und $B$ ableitbar"; "si $B$" | corrupt |
| 38, 41 | "hier vorliegendes System"; "vorliegendes Schema" | "folgendes"? |
| 39 | "den Ding / zur Ding / dieser Ding" | a feminine noun, e.g. "Menge"? |
| 40 | "durch [Vertauschung?] auf die [Evidenz?]" | "Verzicht auf die Evidenz"? |
| 41 | "dieses gelangt" | "gelingt"? |
| 42 | "scheitert sich" | "zeigt sich"? |
| 43 | "angerichtet" | "eingerichtet"? |
| 45 | "überlegt"; "einerseits" | "ihrerseits"? |
| 47 | "zu suchen, ob … auskommt" | |
| 48 | "Wie können … noch nicht weitere Figuren" | |
| 54 | "bei Anwendung und Konjunktion" | "auf"? |
| 54 | "Beilassung"; "ihren entspricht"; "[entgegen?]" | "entnehmen"? |
| 58 | "… Urteil?? Vorderglied [und?] das?? allgemeine Urteil" | whole sentence doubtful |
| 60 | "Für das All-zeichen Ausgangsformel" followed by $A(a) \seq (Ex)A(x)$ | "Seinszeichen" expected |
| 60, 74, 95, 113 | "Eins-Zeichen", "Einszeichen", "eines eins Zeichens" | "Seins-Zeichen" (the outlines of "eins" and "Seins" may be close; to be tested) |
| 63 | "in die erste Formel"; "Argumente die Formelvariablen vorkommen" | case / missing word |
| 66 | "Zu den Ausschaltung" | "der"? |
| 69 | "ersetz" (truncated); stray ". formulas" | |
| 84 | "[eg?]" | "irgend"? |
| 84 | "Nach der? Methode" | "derselben"? |
| 84 | "weil stets … da Index 1 steht" | "in welcher stets … der Index 1 steht"? |
| 91 | "gelangt" | "gelingt"? |
| 91 | "[da?] endlichen identisch" | "im"? |
| 91 | "Variable Allvariable des Schemas" | "als Variable"? |
| 91 | "Voraussetzen bei der Einsetzung" | "Voransetzen"? |
| 94 | "identisch wahr ist mehr als $k$-zähligen Individuenbereich" | preposition missing ("für einen"?) |
| 96 | "hinter der Seinszeichen" | "die/das" |
| 97 | "ist überführt wie in" (twice) | "überführbar in"? |
| 97 | "Erleds? Allzeichen" | "Erledigung der Allzeichen"? |
| 97 | "Ein Disjunktionsglied aber lässt sich …" | "Konjunktionsglied"? |
| 100 | "Aber mit noch einfachere Überlegung" | "mit" doubtful |
| 102 | "beim vorwahl? - lassen der Grundprädikate" | corrupt |
| 112 | "[Vorhand?] genannten" | "vorhin / vorher"? |
| 113 | "Was dürfte uns [gedrängen?]" | "Das dürfte uns drängen"? |
| 117 | "zur Definition des Zahl eins" | "des Zahlbegriffs"? |
| 124 | "kann so abgesprochen werden" | "ausgesprochen"? |
| 125 | "Urleitungsformeln?" | |

Formulas that look defective in the transcription (typing slips, unbalanced
parentheses; reproduced verbatim in the edition): p. 6 `(A\,\&\,B)\lor C)`,
`(\,\&\,B) \lor (A \,\&\,C)`; p. 7 `B\,\&\,C\,\&\,A ﬂor D)`; p. 10 ¶10, ¶14;
p. 16 `A \seq \overline{A} \seq B)`; p. 22 group I fourth and group IV third
formula; p. 25 `A\him A`; p. 29 `{\rm Max}((B - A), B)`; p. 33 repeated `a\,b \seq r`; p. 39 stray `\seq` before `a_k`; p. 40 last formula; p. 51 `(x + y)(x - 2) = x^2 - y^2`; p. 53 arguments `(a)` swapped; p. 57 `A)r)`; p. 60 `(x)(Ex)(x < y)`; p. 65 missing `)`;
p. 81 quantifier `(Ex)` binding `z`, `Gr(y)`; p. 84 stray `\&`; p. 85 `(Ex)(y))`;
p. 88 `\psi(a)` beside Φ/Ψ; p. 105 "YBC"; pp. 114–116 `x)A(x)`; p. 120 `\o9r`.

One reviewer remark was a bug of this project, not of the transcription: the
relation sign `$<$` had been dropped by `src/texparse.py` (formula spans without
letters or digits were discarded) on pp. 51, 52, 53, 87, 89.  Fixed.

## Checked against the ink by independent readers (25 Dec 2026)

Status: every place was read by model readers who were not told the transcription's wording; how it was
tested stands in the last column.  Three kinds of test occur: two readers of anonymous row images and two
judges who compared the ink with candidate words given in opposite orders (`reports/investigation.md`);
blind readers and judges with labelled outlines (`reports/hertz_checks.md`); and, for the rows marked
"blind witnesses", the agreement of readings that earlier experiments left behind: image-only readers of
the page and the raw letters of a recogniser that had not seen the page (`reports/witnesses.md`).  Still not
checked by a human reader of Gabelsberger; not applied.

| page | row | transcription | reading supported by the ink | evidence |
|---|---|---|---|---|
| 37 | 13 | Evidente Sätze. Ein Satz heisst evident | abundante Sätze … abundant | stem b–(u)nd–nt in all nine occurrences; Hertz 1923 II, § 4 "Abundanz", Def. 57 |
| 37 | 17 | eines unabhängigen in ab wendnts? Axiomsystems | eines unabhängigen inabundanten Axiomensystems | the transcriber's letters are the word; detached *in* and a dot before the stem; Hertz, Lehrsatz 76 |
| 37 | 18–19 | Vermeidbarkeit evidenter Sätze beim Beweis von evidenten? Sätzen | … abundanter Sätze beim Beweis von inabundanten Sätzen | *in* joined on in row 19 (3 of 4 readers); Hertz, Lehrsätze 72–73 |
| 37 | 23 | ist hier evident, weil | ist hier abundant, weil | stem |
| 38 | 11 | ein unabhängiges in ab wendnts Axiomsystem | ein unabhängiges inabundantes Axiomsystem | the transcriber's letters are the word; detached *in* and a dot |
| 38 | 16 | bei Zulassung evidenter Sätze | bei Zulassung abundanter Sätze | stem, no prefix |
| 39 | 2 | Ding ¤ . ¤ soll heissen ¤ gehört zur Ding ¤ | Menge … gehört zur Menge | both places: open hook at the start, not the closed loop of *Ding*; matched blind against labelled examples with controls (`reports/hertz_checks.md`, 2a); a reader given the whole page and a gallery with no outline of page 39, and no candidate word, wrote *Menge* in all five places (2d) |
| 39 | 4 | dieser Ding gehören | dieser Menge gehören | the same test (the weakest of the five: hook reduced, second choice *Dinge*); grammar |
| 39 | 7 | sonst kein Element zu den Ding | … zu der Menge (the article not examined) | the same test |
| 39 | 11 | dass 5 dieser Dinge gehört | dass 5 dieser Menge [an]gehört | the same test; no plural ending seen |
| 1 | 2 | von der die Vorlesungen behandeln | von der die Vorlesung handeln soll | blind witnesses (`reports/witnesses.md`): two image-only readers (certainty 88 and 85); raw letters of the fold's recogniser "hundel soll" |
| 1 | 5 | zum Ausdruck gemacht wird | zum Ausdruck gebracht wird | blind witnesses (`reports/witnesses.md`): two image-only readers (88, 85); raw letters "gebracht" |
| 1 | 13–14 | das Schliessen in eine Anwendung von Rechenregeln hinzusehen. Logische | das logische Schliessen in eine Anwendung von Rechenregeln umzusetzen | blind witnesses (`reports/witnesses.md`): two image-only readers ("umzusetzen" 55 and 80, both mark it doubtful; both have "logische" as an insertion before "Schliessen"); raw letters "mizetzen" |
| 2 | 3 | von den Wissenschaften und insbesondere von der mathematischen Welt | von der wissenschaftlichen und insbesondere von der mathematischen Welt | blind witnesses (`reports/witnesses.md`): two image-only readers (66, 70); raw letters "von der wissjeln" |
| 2 | 4 | nicht allzu freundlich gegrüsst worden | nicht allzu freudig begrüsst worden | blind witnesses (`reports/witnesses.md`): two image-only readers (78, 75); raw letters "freidinge begrüsst" |
| 2 | 13 | Im allgemeinen, brauchen wir durch das | im gewöhnlichen … durch das | blind witnesses (`reports/witnesses.md`): "gewöhnlichen": two image-only readers and raw letters "agewoönlichen"; the next two words are "Gebrauch werden" for the first reader (60) and left open by the second, raw letters unclear |
| 5 | 9 | das Verhältnis der Logik und Mathematik in einer neuen Licht | das Verhältnis von Logik und Mathematik in einem neuen Licht | blind witnesses (`reports/witnesses.md`): two image-only readers (70, 75), the Sonnet reader too; raw letters "von" |
| 17 | 17 | darunter kommt ¤ nicht vor | not "darunter": darin kommt … (one reader) or dabei kommt … (the other) | blind witnesses (`reports/witnesses.md`): the first image-only reader "darin" (75) with raw letters "dari"; the second reader "dabei" (60); neither has the transcription's word |
| 26 | 1 | sofern man ¤ | sooft man ¤ | blind witnesses (`reports/witnesses.md`): two image-only readers (85, 75; both mark it doubtful); the chain's image reader the same; raw letters "simt" |
| 41 | 23 | die Unabhängigkeit gilt noch, wenn | die Unabhängigkeit gilt auch noch, wenn | blind witnesses (`reports/witnesses.md`): three image-only readers have "auch noch"; raw letters "gilt auch noch" |
| 42 | 6 | scheitert sich, wenn wir unsere Wertung so modifizieren | zeigt sich, wenn wir unsere Wertung so modifizieren | blind witnesses (`reports/witnesses.md`): three image-only readers of three; raw letters "zeiget" |
| 43 | 2 | wir speziellen Beweis so angerichtet, dass | … Beweis so eingerichtet, dass | blind witnesses (`reports/witnesses.md`): three image-only readers of three ("eingerichtet", and "wird" for "wir"); raw letters "ein gerchte"; the words before *Beweis* are read by no two alike |
| 43 | 20 | alle Hinterglieder der Axiom??. | alle Hinterglieder der Axiome zusammen. | blind witnesses (`reports/witnesses.md`): the place the transcriber left open: two of three image-only readers and raw letters "axiome zusammen" |
| 41 | 3 | Bei der Konjunktion würde genügen vorliegendes Schema | … würde genügen folgendes Schema | five blind readings of the page made earlier (four image-only readers with four different galleries, and the chain's fold reading) all have *folgendes*; two judges with labelled outlines: the outline is that of *folgendes* 56.08 (wide round bowl and hook after the stem), not that of the words in *vor-* (`reports/hertz_checks.md`, 2f) |
| 38 | 17 | hier vorliegendes System von unabhängige Axiome | hier folgendes System … | the only other *vorliegendes* of the transcription: both judges, asked which labels they would doubt from the shape alone, named this one as the outline of *folgendes* (2f); not read blind in its context |
| 41 | 2 | und dieses gelangt mit Hilfe des Schemas | und dieses gelingt mit Hilfe des Schemas | the same five blind readings all have *gelingt* (three of the four image-only readers mark it doubtful); no labelled example of either word exists, so no judge (2f) |
| 120 | 13 | es gibt eine umkehrbare Abbildung auf einer echten Teilmenge | es gibt eine umkehrbar eindeutige Abbildung … | two blind readers, word for word alike: two outlines, each matching its labelled example from 117.05 (*umkehrbar*, *eindeutig*); the chain's fold reading had the same; row 16 of the page has "umk. eind." in longhand (`reports/hertz_checks.md`, 2e) |
| 121 | 13 | Existenz der ?? in der Zahlentheorie: | Existenz der Summe in der Zahlentheorie: | the outline the transcriber left open: two blind readers (certainty 92 and 90), matching both labelled examples of *Summe* (13.03, 13.05); both also read the struck-out first wording in row 12 as "zB in der Zahlentheorie Existenz der Summe:" (2e) |
| 124 | 3 | not transcribed; the reading chain proposed: ¤, ¤ liefern einen Schnitt [auf?] Ordnung ¤ | ¤, ¤ bestimmen einen Schnitt … Ordnung ¤ | the verb: two blind readers and two judges who compared it with labelled outlines of fourteen verbs (three of *liefern* among them) all give *bestimm-*, *liefern* in nobody's first four; the small word before *Ordnung* stays open (*für die*, an abbreviation in *bez-*, *auf*) (2e) |
| 39 | 10 | not transcribed; the reading chain, which had rows 2, 4 and 11 with *Ding* before it, proposed: betreffenden ¤ zur [Ding?] gehören | [das] betreffende ¤ zur Menge gehört | the whole-page reading without page 39 in the gallery (2d); the chain's own image reader had noted that the outline alone looks like *Menge* |
| 40 | 25 | `B ∨ C → {(B → A) → ((C ∨ C → A) → A))}` | `B ∨ C → {(B → A) → ((C → A) → A))}`: a single C | two blind readers of the row image (anonymous crop among nine other formula rows, 25 Dec 2026) agree symbol for symbol; both count four opening and five closing brackets in the ink, so the surplus bracket is the writer's and the doubled "C ∨" is not on the paper; `reports/hertz_checks.md` section 2c |
| 40 | 12–13 | durch [Vertauschung?] auf die [Evidenz?] | durch Verzicht auf die Abundanz | noun in -nz of the same stem, no prefix seen; *Verzicht* 55–75 % on a faint strip.  *Inabundanz* would suit the sense better and is not what the readers see |
| 35 | 4 | evidente Implikationsformel | eigentliche Implikationsformel | all four readers and the recogniser; not the stem of pp. 37–40 |
| 16 | 10 | Notwendigkeit der dritten Formel | Entbehrlichkeit der dritten Formel | same outline as *Entbehrlichkeit* p. 9 row 3, unlike *Notwendigkeit* p. 52 row 3; the third formula is derivable from the first two |
| 60 | 6 | All-zeichen (editor: Seinszeichen meant) | Allzeichen | transcription confirmed against the sense |
| 22 | 16 | Folgen der systematischen [Anordnung] (heading) | Fragen der systematischen Anordnung | the other worker's outline search over all pages (`advice/adviser/16-headings`: nearest outlines *Fragen* 118.01, *Frage* 9.03 and 17.06) and a blind grouping of his shuffled, unlabelled sheet by a reader who was told no word (25 Dec 2026): the outline went with ten *Frage*, two *Frege* and the *Fragen* of 118.01, apart from the *folgen* of 87.27; the reader remarked that only this outline and 118.01 have the longer wavy ending.  The reader read no word; two judges had earlier put the outline outside the *folg-* group (`reports/hertz_checks.md`) |
| 22 | 20 | auch nur eine Abhängigkeit vorhaben | auch nur eine Abhängigkeit vorhanden | the same search and blind grouping: the outline forms a pair with the *vorhanden* of 31.16 and with nothing else on the sheet (round bow curving back to the left); *vorhaben* gives no sentence |
| 8 | 25 | Ableitung des einen disjunktiven Gesetzes aus dem anderen | … des einen distributiven Gesetzes … | conjectured before from the sense; now the shape: in the blind grouping the outline went with the two *distributiven* of page 42 (long thin rise to a small zigzag above the line) and apart from the ten other *disjunktiv-* outlines; first hit of the other worker's search.  The *disjunktiven* of the next row (8.26) went with the *disjunktiv-* group: the transcription is confirmed there |


## Places proposed by the other worker, read blind (25 Dec 2026, afternoon)

The other worker proposed readings for single places (`advice/adviser/32-avoidance`, `35-triples`,
`36-recursion`) and asked for a reader who knows none of them.  Two checks (`reports/hertz_checks.md`, 2g):

* **A blind reader** (Opus) got four packets of crops cut from our page images at the boxes named in
  those folders, with shuffled tags, the stages one after the other and each answer written before the
  next stage was opened.  It was told no word, no page and no proposal.  It groups outlines well and
  reads few shorthand words, so what it gives is shape evidence.
* **A judge** (Opus, not told the question) then got eleven labelled rows, among them the transcriber's
  only *Vermeidung* ("Regel der Vermeidung von Kollisionen.", 64.03) and ten rows with words of the same
  kind, and the four disputed outlines without labels.

The transcription is not changed.  Three notes of mine on rows the transcriber left out are corrected
(106.12, 107.07, 107.08).

| page | row | before | reading supported by the ink | evidence |
|---|---|---|---|---|
| 32 | 28 | Vermehrung der akzessorischen Elemente; (heading) | Vermeidung der akzessorischen Elemente; | the other worker's proposal.  Blind reader: the outline is one word with the heading 33.14, the margin note 58.18 and an outline of the untranscribed line 59.04; it begins like *Vermeidbarkeit* 37.18 and is unlike the two *mehr* (32.16, 41.14).  Judge: of eleven labelled rows its first choice is the *Vermeidung* of 64.03 ("probable to certain", after the second stage "nearly certain"): flat start, small v, taller slanted stroke, narrow turn, a long shallow straight link, arm and descender; second choice *Verbindung* 23.03, rejected for its short steep link.  The judge's reservation: the small loop at the head of the descender is open in 64.03 and not visible here.  No labelled *Vermehrung* exists to set against it |
| 33 | 14 | Vermehrung trivialer Obersätze: (heading) | Vermeidung trivialer Obersätze: | the same outline, the same two checks and the same reservation (see 32.28) |
| 58 | 18–19 | not transcribed (margin note) | … Vermeidung von Kollisionen! and under it a reference mark with two bars and "S. 59." | the other worker's reading.  Judge: the three signs are those of 64.03, *Vermeidung* "close to certain", *von* and *Kollisionen* "certain", stroke for stroke.  Blind reader: the same two-barred mark stands on page 59 at the left of the line with the sums over φ(n,1) … φ(n,100).  The two underlined signs above the phrase are unread |
| 59 | 4 | not transcribed after the heading's full stop | [Achtung or Richtung] auf die Vermeidung von Kollisionen. | the last three signs: judge "certain" for all three against 64.03.  Second sign: blind reader, with the two *auf die* (7.11, 32.02: hook on top) and not with the two *für die* (3.15, 70.09), "certain".  First sign: the same as *Richtung* 17.13 but for its beginning (flat stroke here, a check-like downstroke there) and the second part of *Betrachtung* 30.06, which fits the other worker's *Achtung* and does not exclude *Richtung*; the judge, who had neither word among the labels, says only that it is not *Vermeidung*.  Second judge (24 labelled rows, told no candidate): from the foot of the long up-stroke to the end the outline is *Richtung* 17.13 ("certain"); the beginning is a level stroke that meets the up-stroke above its foot, where *Richtung* (and *richtiger* 47.02) has a short falling stroke meeting it at the foot, and the first sign of the same heading line begins with that falling stroke; verdict "probably a different word that ends exactly as Richtung".  Two readers now find the beginning unlike *Richtung*; no labelled *Achtung* exists, so the place stays open, with *Achtung* the candidate the ink does not contradict |
| 99 | 17 | not transcribed | the row ends "… 3 [word] [the word of 98.13, 99.07, 100.11: erfüllbar]. … 4 [sign] k" | blind reader: numerals and the letter "certain"; the word after "3 [word]" is one word with 98.13, 99.07, 100.11 and the first such word of 100.12 ("certain"), as the other worker has it.  The sign between 4 and k: "oder (probable), alternatives und or bis"; the other worker reads *bis*.  Second judge: the signs of 99.17 and 99.18 are one sign ("certain") and it is the *bis* of 30.01, "certain as a matter of shape" on the one labelled example (slanted narrow loop, foot, direct rise, small ring at the upper right closing on the up-stroke, no leg); not *oder*, which in all six labelled examples has an upright bowl, a level joining stroke and a heavy leg to the lower right; not *und*.  The two readers disagree, so the place is not entered as supported; the reader who had labelled examples of all three words says *bis* |
| 99 | 18 | not transcribed | the row ends "… 114 [the same sign] kkk." | blind reader: "114" and "kkk" without separators, the 4 certain, the two 1 nearly so; the other worker reads "1 1 4 bis k k k" (triples).  Second judge: numerals "1 1 4", the sign of 99.17, then k three times; the outline before *von* in this row is the word of 99.03 ("certain") |
| 99 | 21 | not transcribed | the row ends "… k [word] [the word of 98.07, 100.15, 82.06: identisch]." | blind reader: one word with 98.07, 100.15, 82.06 and the second such word of 100.12 ("certain"); the other worker reads "k-zählig identisch" |
| 99 | 12 | not transcribed | open: trivialen or Tripeln | blind reader: the outline goes with *trivialen* 43.20 ("probable": the foot runs on to the right in a small wave) and apart from the pair 99.03 = 99.18 (closed curl at the foot), with the remark that its foot is rounder than that of 43.20.  The other worker prefers *Tripeln* from the argument.  Two candidates with sign support: not decided.  Second judge (five labelled *trivial-* forms: 31.20, 33.27, 37.01, 37.22, 43.20): 99.03 and the word of 99.18 are one word ("certain") and 99.12 is the same stem with the small wave of an ending ("certain for the stem"); against *trivial-* the beginning, the filled loop at the end and the wave of *trivialen* 43.20 agree, but all five labelled forms run out in a sharp spur at the lower left on a bent stem, and the three outlines of page 99 have one straight slant into a rounded foot ("5 of 5 against 3 of 3, with no intermediate form"); verdict: the same word as *trivial-* "a guess, and rather unlikely", "a different word with the same beginning and the same end: probable".  The two readers disagree on whether 99.12 goes with the pair; both saw the rounded foot.  A word that begins and ends like *trivialen* and is not it is what *Tripeln* would be; no labelled *Tripel* exists.  Still open, *Tripeln* now the better supported |
| 106 | 12 | not transcribed; my note had f(y), f(f(y)) and A(y, f(y), f(f(y))) | f(y), f((y)) and A(y, f(y), f((y))): doubled parentheses, no second f | the other worker's reading.  Blind reader, counting strokes on the enlarged crop: "function letter, two opening, y, two closing parentheses … certain"; three opening and three closing in the first expression, four and four in the second; (y) without a function letter stands three more times on pages 106 and 107.  The function letter could be φ.  Note corrected |
| 107 | 7 | not transcribed; my note had z = y + a (last letter overwritten) | z = y + b: b written over an earlier a | the other worker's reading.  Blind reader: among nine single letters of the page, shuffled, it set this one and the first letter of the product in row 8 apart as altered: "stands now: b (probable, near certain); first written: a (probable)", a tall loop over a paler small oval with the exit stroke of an a.  Note corrected |
| 107 | 8 | not transcribed; my note had a.n (overwritten) | b . n: b over an earlier a; the a before it stays a | the same sheet: "stands now: b (probable)"; the order of the two letters is less sure here because the lower half is heavily inked.  Note corrected |
