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
| 40 | 12–13 | durch [Vertauschung?] auf die [Evidenz?] | durch Verzicht auf die Abundanz | noun in -nz of the same stem, no prefix seen; *Verzicht* 55–75 % on a faint strip.  *Inabundanz* would suit the sense better and is not what the readers see.  H64 (26 Dec 2026): two judges shown the rows without any text pair the beginning of the first outline of row 12 with the outline of p. 38 r16 (*abundanter*, no prefix), name no outline of p. 38 r11 and see no detached sign before it (`annotations/scholar_loop/ms2930/inkcheck/h64`).  That speaks for *no prefix*; it does not choose between the stems, the transcription has the same stem at both places too |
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

## The 1927 working transcription: places where a judge sided with the machine reading (25 Dec 2026)

Status: **a judge's preference, not a finding.**  The eleven transcribed blocks of the 1927 notebook that the reading chain was developed on
(the writer's pages 1 to 10) were compared with the chain's reading; at each place where the two have a different word, one model judge
was shown the outline, both words in an order unknown to it, and labelled outlines of the same hand for each word, and chose (notebook, plan H1).
Listed are the places where the judge chose the chain's word with certainty 85 or more: 73 of the 97 places of these two kinds where the judge
chose it at all (against 14 where the judge chose the transcription's word).  One judge per place, candidates shown: on a control
with the 1929/30 transcription the same kind of judge also sided with the chain in 70 % of the places, so either the judge leans to the
chain's kind of word or both transcriptions are wrong at most places where the chain differs; the two cannot be told apart from here.
Rows and word numbers are those of the chain's row frames (run LAY); nothing is applied, and the transcription is not changed.

| page | row, word | transcription | machine reading | the sentence, with the place left open | judge's certainty | what the judge saw |
|---|---|---|---|---|---|---|
| 1 | 2, 12 | die | wie | die wir in der reinen mathematik anwenden misshelligkeiten oder unklarheiten herrschen ____ etwa | 95 | single short bent stroke without the loop of die |
| 1 | 5, 1 | taktgefühl | gefühl | ____ dazu gehörte um die grenzprozesse in richtiger weise auszuführen | 85 | separate ge- stroke, then the long f with small l; no takt part before it in the row |
| 1 | 10, 7 | dem | indem | schlusses welche schon ans philosophische grenzen ____ sie in zusammenhang mit dem | 88 | small in sign followed by a raised dem sign, the same pair as in the indem crop |
| 1 | 10, 8 | es | sie | schlusses welche schon ans philosophische grenzen indem ____ in zusammenhang mit dem | 92 | closed loop with the short stroke going off to the right at the top; es has its stroke coming in from the left |
| 1 | 11, 4 | der | die | problem welcher art ____ rein mathematische erkenntnis ist | 88 | slanted loop with a straight stem and no foot, as in the die crops |
| 1 | 17, 7 | liegt | so | er der cantorschen mengenlehre zugrunde lag ____ ist auf die spitze getrieben wurde | 92 | after the comma stands the small-loop-with-arch sign, identical to the so references; the l-g outline before the comma is lag |
| 1 | 19, 1 | der | die | ____ wesentlichen mathematischen gedanken der theorien konnten aufrecht erhalten werden und es erwuchs so | 87 | loop with straight downstroke and a small cross tick, no curved foot hook as in der |
| 2 | 9, 5 | und | aus | den allgemeinen fall bildet ____ dessen betrachtung man erst das richtige verständnis des endlichen gewinne | 85 | small s-shaped sign with a closed thick foot curling right as in aus, und has no such foot |
| 2 | 17, 8 | ster | stark | ist auch die durch die cantorsche mengenlehre ____ ausgearbeitet wurde insbesondere ist hier | 85 | st with loop, then an r-angle and a straight downstroke below the line for k, which "ster" does not have |
| 3 | 9, 12 | stehenden | entgegenstehenden | nun ist es der sinn der hilbertschen neubegründung zwischen den beiden ____ richtungen | 97 | the full entgegen outline stands directly before the stehenden outline |
| 3 | 11, 4 | verhältheit | vergleich | eine art von ____ zu schaffen | 95 | ver-, gl with small loop and long narrow ch loop identical to the vergleich reference |
| 3 | 16, 10 | in | diese | ausgebildet und nachher auch auf andere gebiete ausgedehnt hat ____ hier | 95 | long looped f-like stroke exactly as in the diese crops |
| 3 | 16, 11 | der | hier | ausgebildet und nachher auch auf andere gebiete ausgedehnt hat diese ____ | 92 | 2-like sign with raised r tick, no loop as in der |
| 4 | 1, 2 | einzurahmen | anzuregen | problemen ____ und sie auch soweit in den gegenstand hineinzuführen dass sie | 85 | short an- hook, zu loop, then r and a middle-high g with -en; no long ein- wave as in einzusetzen |
| 4 | 1, 10 | führen | hineinzuführen | problemen anzuregen und sie auch soweit in den gegenstand ____ dass sie | 90 | outline opens with the hin- hook and a long joining stroke into the zu loop before the crossed f; plain fuehren would start at the f |
| 4 | 2, 6 | lernheit | orientierung | zu einer mitarbeit die nötige ____ erhalten | 93 | ends in the long rising stroke and falling -ung curve as in erläuterung; no -heit stroke |
| 4 | 3, 10 | leitenden | einleitenden | zuerst aber muss ich genauer als in den bisherigen ____ worten darlegen | 90 | begins with a long flat ein- wave before the l and the long t upstroke, end loop -den |
| 4 | 19, 7 | dem | logik | dabei zugleich entwicklung des notwendigen vom ____ kalkül | 94 | flat l curve rising into the steep g-k strokes, as in the logik crops; no small dem sign |
| 4 | 19, 8 | logikkalkül | kalkül | dabei zugleich entwicklung des notwendigen vom logik ____ | 88 | logik stands apart as its own outline; the last outline is only k-l-k-l, with a cramped end |
| 4 | 20, 9 | stufe | elementarstufe | wird sich in mehreren stufen vollziehen die ____ | 95 | the "element" outline with a small raised sign stands joined before the stufe sign |
| 4 | 25, 2 | allgemeine | übliche | ____ zahlentheorie | 95 | crossed small first sign and short -lich ending as in üblichen; no separate ge- stroke |
| 4 | 25, 3 | und | zahlentheorie | übliche ____ | 97 | z-l-n outline plus long th stroke and -rie as in the reference |
| 4 | 28, 2 | partikulare | cantorsche | ____ mengenlehre | 93 | k-n-t start and raised r-sch with descending loop; no long p upstroke |
| 4 | 28, 3 | urteile | mengenlehre | cantorsche ____ | 97 | identical to the three mengenlehre crops |
| 4 | 29, 1 | des | dasjenige | ____ welches | 96 | two-part outline like the labelled dasjenige; des would be one tiny hook |
| 4 | 29, 2 | schliessens | welches | dasjenige ____ | 97 | w hook, small ch and final s loop identical to the welches references |
| 4 | 30, 2 | dasjenige | zermelosche | ____ mengenlehre höhere variablen | 90 | long outline with z loop and descending -sch stroke before mengenlehre; dasjenige is a short el sign |
| 4 | 30, 3 | welches | mengenlehre | zermelosche ____ höhere variablen | 97 | wide zigzag and small l-r signs exactly as in the mengenlehre crops |
| 5 | 20, 3 | betrifft | trifft | zutrifft so ____ es auf alle zahlen zu | 92 | same tr-ff outline as in zutrifft at the start of the row, without the be- fork at the top |
| 5 | 23, 9 | stehen | bestehen | hierzu mehrere bemerkungen die axiome und ____ je aus zwei teilen einer | 88 | extra small open hook on top of the st-stroke, as in "bestehen"; "stehen" has a plain loop |
| 6 | 4, 8 | zu | zyklisches | auf könnte wieder folgen oder ____ zb liefert die eindeutige umkehrung der funktion | 96 | long outline with tall first stroke and end loop, same as the reference; not the single zu loop |
| 6 | 4, 9 | werden | zb | auf könnte wieder folgen oder zyklisches ____ liefert die eindeutige umkehrung der funktion | 95 | zu-like looped shaft followed by a separate small b, as in the first zb crop |
| 7 | 18, 6 | so | es | bezeichnung ____ ist niemals | 95 | small hook with closed loop as in the es crops; so is a large open 6 shape |
| 7 | 18, 7 | dass | ist | bezeichnung es ____ niemals | 93 | small raised 2-shaped sign between es and niemals; no e-loop of dass |
| 7 | 18, 8 | bezeichnung | niemals | bezeichnung es ist ____ | 96 | small n, m and end loop as in als; no long descending strokes of bezeichnung |
| 7 | 24, 3 | heist | dh | ____ | 90 | two tiny signs (d and h) between the formulas; no long st upstroke as in heisst |
| 7 | 28, 1 | nun | ferner | ____ beweist man in jeder zahlenmenge die nicht leer ist | 97 | long f downstroke with small zigzag, identical to the ferner crops |
| 7 | 29, 1 | diese | dazu | ____ braucht man nämlich nur durch vollständige induktion nach den satz zu beweisen dass jede zahlenmenge welche | 97 | open d loop joined to the long looped z, as in the dazu crops |
| 7 | 36, 6 | dass | sodass | es eine zahl gibt ____ | 90 | small so loop joined in front of the e-shaped dass sign |
| 7 | 38, 12 | von | an | hier schliesst sich nun die übliche zahlentheorie mit ihrem ganzen reichtum ____ gedanken | 93 | small raised wave sign written above and after the struck-out words; the pointed sign for von belongs to the deletion |
| 7 | 39, 13 | kennen | ahnen | und problemen an den man von so harmlosen anfängen aus gar nicht ____ würde | 85 | only two joined small n-waves with a short lead-in, as in "ihnen"; no curved k sign at the start |
| 8 | 1, 13 | die | zu | erstens wenn man die beziehung als grundbeziehung nimmt so hat man ____ folgende axiome | 93 | long shaft with lower loop as in zu; die would be a short sign with upper loop |
| 8 | 4, 4 | uns | und | wenn ____ so ist | 93 | open s-like stroke without the closed lower loop of uns |
| 8 | 13, 14 | andes | anders | zweitens die beziehung kann beim ausgehen von dem ersten axiomensystem noch ____ | 92 | and-loop followed by a small low s loop, same as the labelled anders |
| 8 | 15, 9 | vonaxiomen | axiomen | entweder durch implizite definition das heisst hinzufügung von ____ neue grundbeziehung | 90 | the von sign stands apart; the outline itself begins with the a-x wave and ends with m-n |
| 8 | 23, 1 | zu | dem | ____ verfahren | 96 | small 2-shaped sign identical to dem, no long looped stroke of zu |
| 8 | 23, 2 | dem | verfahren | dem ____ | 98 | long upstroke with f-r-n wave at the top; dem is the separate sign before it |
| 8 | 24, 1 | läutern | zu | ____ zwecke ist es vorteilhaft die zahlenreihe mit beginnen zu lassen | 96 | long shaft with lower loop, exactly zu |
| 8 | 25, 11 | beginnen | begonnen | wie lauten unsere ersten axiome wenn mit ____ wird | 86 | the final n group is set low after the downstroke, while in beginnen in the row above it is set high |
| 9 | 1, 8 | dem | vom | wenden wir uns nun zur analysis die ____ standpunkt der anschauung | 92 | wide open loop crossing into a foot like the vom reference; dem would be a plain small 2 |
| 9 | 2, 12 | grössenreihe | reihe | gemässe art ist hier zunächst die grössenlehre zu begründen stetige grössen ____ | 85 | angular v-shape with long stroke to a small hook, standing apart from the preceding "grössen" outline |
| 9 | 19, 3 | beziehung | bezeichnung | in dieser ____ besagt dass niemals ist | 85 | long smooth top stroke running straight into the -ung curve, without the notch that beziehung shows |
| 9 | 19, 4 | sagt | besagt | in dieser bezeichnung ____ dass niemals ist | 94 | initial open b curve before the s loop, same as the besagt crop |
| 9 | 22, 12 | ausser | besagt | grösse eine grössere gibt dass es auch immer eine kleinere gibt ____ | 95 | b-hook, s loop and closing t stroke as in the besagt reference |
| 9 | 27, 10 | dengrössen | grössen | bei jedem schnitt gibt es entweder unter den ____ der ersten klasse eine grösste oder unter denen der zweiten | 85 | single hooked gr- outline; the den sign stands separately before it |
| 10 | 2, 6 | ausgeschaltet | ausgeschlossen | durch dieses dedekindsche axiom wird einerseits die existenz unendlich kleiner grössen ____ andrerseits | 95 | aus, ge- stroke, long sch-l loop and large looped ss with n hook as in abgeschlossen; no t upstroke |
| 10 | 3, 10 | jedwede | jedem | wird dadurch garantiert dass beim ausgehen von einer einheitsgrösse ____ zahlenmässig durch gleichungen oder ungleichungen | 85 | jede outline followed by the 2-like m sign; no further w-d strokes |
| 10 | 4, 1 | bestimm | bestimmbaren | ____ grössenverhältnis auch eine grösse in unserem system entspricht diese beiden bestandteile von dem inhalt des | 90 | after the bestimm stem comes a further upstroke and wave as in the -baren of ableitbaren |
| 10 | 5, 2 | schnittaxioms | axioms | schnitt ____ können wir nach hilbert gesondert zum ausdruck bringen wobei es nötig ist | 86 | schnitt is its own outline and is already in the row; the outline at the place is axioms alone |
| 10 | 5, 3 | nennen | können | schnitt axioms ____ wir nach hilbert gesondert zum ausdruck bringen wobei es nötig ist | 90 | short raised double wave as in the können crops |
| 10 | 6, 2 | anzahlbegriff | begriff | den anzahl ____ allerdings nur im ganz primitiven konkreten sinn heranzuziehen | 85 | two separate outlines: "anzahl" first, and at the place the zigzag with crossed loop below, equal to "begriff" |
| 10 | 7, 1 | de | anzahl | den ____ begriff allerdings nur im ganz primitiven konkreten sinn heranzuziehen | 97 | n wave joined to a looped z with short end stroke, as in the anzahl crops |
| 10 | 8, 1 | a | 6a | ____ sind irgend zwei grössen so ist ein genügend grosses vielfaches von | 97 | longhand 6 and a with bracket are both visible |
| 10 | 8, 11 | ganzes | grosses | 6a sind irgend zwei grössen so ist ein genügend ____ vielfaches von | 90 | tall g-r stem as in grosser with a final s loop at the foot; no z sign |
| 10 | 12, 1 | b | 6b | ____ es ist nicht möglich das system der grössen durch adjunktion idealer elemente so zu erweitern | 96 | the longhand digit 6 stands clearly before the b) |
| 10 | 12, 11 | addition | adjunktion | 6b es ist nicht möglich das system der grössen durch ____ idealer elemente so zu erweitern | 95 | ends in the -junktion group (h-like stroke, dip, long hooked upstroke) as in disjunktion and konjunktion |
| 10 | 13, 6 | deraddition | addition | dass bei passender definition der ____ für den erweiterten bereich die forderungen 6a erfüllt bleiben | 88 | the article is a separate small der sign before the outline, which itself has the -ition ending as in definition |
| 10 | 13, 7 | auf | für | dass bei passender definition der addition ____ den erweiterten bereich die forderungen 6a erfüllt bleiben | 85 | straight slanted stroke without the hooked top of "auf", with a small n-wave joined at the foot |
| 10 | 13, 8 | einen | den | dass bei passender definition der addition für ____ erweiterten bereich die forderungen 6a erfüllt bleiben | 85 | single small n-wave joined to the foot of the slanted stroke; "einen" would need a double wave |
| 10 | 13, 15 | a | 6a | dass bei passender definition der addition für den erweiterten bereich die forderungen ____ erfüllt bleiben | 97 | the digit 6 stands clearly before the a, then a bracket |
| 10 | 20, 14 | vollständig | eindeutig | zerlegt werden man beweist dass durch und die vorgeschriebene anzahl ____ bestimmt ist | 97 | long wave, small loop and high hook as in the reference eindeutig; no f/v downstroke of vollständig |
| 11 | 19, 2 | einfacher | naiver | entweder ____ anzahlbegriff oder beweis mit vollständiger induktion diese ist übrigens nur für die dritte gleichung nötig | 85 | small n wave, then a long downstroke with a small hook at its foot as in disjunktiver/konjunktiver; no flat ein- stroke |
| 11 | 26, 2 | ist | braucht | es ____ nur die erste hälfte bewiesen zu werden die zweite folgt dann ohne weiteres | 92 | small upright s-shaped sign as in the references of "braucht"; "ist" would be a flat z-shape |

## Formulas where three independent readers of the photograph agree against the transcription (25 Dec 2026, notebook H12)

Pages 31, 53, 88, 118, 119 of the 1929/30 manuscript; each place looked at in the enlarged row.  The
transcription is not changed.

| page | transcription | readers (three, independent) | the ink |
|---|---|---|---|
| 31 | $a\,b\,c \rightarrow c$ | $a b d \to c$ | plainly a, b, d |
| 53 | $(A \rightarrow B) \rightarrow (\overline{B} \rightarrow \overline{A(a)})$ and, two lines on, $\ldots \rightarrow \overline{A})$ | the "(a)" in the second formula, not the first | not looked at; the mathematics asks for the readers' form |
| 88 | $\psi(a)$ | $\Phi(a)$ | a capital with a closed loop and a stroke through it, as the other Φ of the page |
| 118 | $(EX)(x)X(x)$ (twice) | $(EX)(y)X(y)$ | plainly y in row 8; the first y of row 4 is blotted |
| 118 | closing bracket missing in three formulas | bracket there | not looked at |
| 118 | $\mathfrak B(A,B,C,a,e)$ | $\ldots a, b)$ | a looped letter nearer e or l than b: the transcription stands |
| 119 | $(Ex)(A(x) \lor \overline{A(x)})$ (twice) | $(Ex)(A(x) \& \overline{A(x)})$ | plainly & in row 14 |


### Two more, from the planted letter test (H15, 25 Dec 2026)

Rows that a judge was shown with one letter blanked and two candidate letters (the key's and another); the
judge answered "neither" and named the sign.  One judge each; I looked at the second row myself afterwards.
The transcription is not changed.

| page | transcription | the judge | the ink |
|---|---|---|---|
| 120, row 3 | $\ldots \,\&\,(X(a)$ `\o9r` $Y(a))$ | the sign is ∨, as earlier in the row | a slip of typing for `\lor` (the source has `\o9r`) |
| 11, row 8 | Wenn $\mathfrak S, \mathfrak T$, so $\mathfrak A$. | $\mathfrak U$ (certainty 80): bowl open at the top, hook at the left | open at the top, two down-strokes; the 𝔄 of the reference rows is closed.  One judge; not confirmed by a second blind reading |

## Places where the outline alone and the transcription's own text both speak for the machine reading (H19, 25 Dec 2026, night)

Status: model output, not checked by a human reader of Gabelsberger; not applied.  Fifty places were drawn at
random from the places where the finished chain differs from this transcription in the word, on pages the
recogniser had not seen (folds 1 and 2 of the cross-validation).  Each was put to two witnesses that share no
input: **a judge who saw only the outline**, cut out of its row, and labelled outlines of both candidate words
from other pages (no sentence, no row); and **a reader who saw only this transcription's rows** with the word
left out and the two candidates unnamed.  The judge was tested on 66 places with a known answer drawn from this
transcription alone, with pairs of the same kind in both directions: right at 55 of the 58 it decided, and at
35 of 35 at certainty 90 or over (notebook, H19c).  Listed are the 21 places where the judge chose the machine
reading at certainty 75 or over and the reader of the transcription's own text chose it too.  Thirteen of them
stand further up in this file on other evidence; eight are new.  At 5 of the 50 both witnesses chose the
transcription's word (the machine reading is wrong there), at 11 they disagree, the rest are undecided or
below 75.  Sheets: `annotations/outline_judge/set_a`.

| page | row | transcription | machine reading | outline alone | reader of the transcription's own text | above? | independent reader (another make) |
|---|---|---|---|---|---|---|---|
| 1 | 5 | analogie zur theoretischen physik zum ausdruck gemacht wird. in der tat hat diese → **gemacht** | **gebracht** | 92 | 98: zum Ausdruck gebracht | yes | machine reading (99) |
| 2 | 4 | nicht allzu freundlich gegrüsst worden. → **gegrüsst** | **begrüsst** | 82 | 93: Erfolg wird begrüsst | yes | machine reading (85) |
| 2 | 8 | können. nun kann daraus aber schon der vergleich mit der geometrie → **daraus** | **uns** | 77 | 88: kann uns aber schon der Vergleich (lehren) | new | machine reading (83) |
| 8 | 13 | ganz ebenso mit drei variablen zugehöriges feld die darstellende wahrheitsfunktion → **mit** | **bei** | 94 | 84: ganz ebenso bei drei Variablen | yes | machine reading (99) |
| 8 | 25 | ableitung des einen disjunktiven gesetzes aus dem anderen. → **disjunktiven** | **distributiven** | 94 | 92: one distributive law from the other | yes | machine reading (96) |
| 10 | 8 | sowie auch ¤ → **sowie** | **also** | 92 | 76: also auch is idiomatic, sowie auch less so | new | machine reading (99) |
| 10 | 17 | sowie ¤ → **sowie** | **also** | 93 | 58: conclusion between formulas; weak | new | machine reading (99) |
| 16 | 10 | notwendigkeit der dritten formel. ersetzbarkeit der drei lauter durch die eine → **notwendigkeit** | **entbehrlichkeit** | 96 | 62: fits replaceability of formulas by one | yes | machine reading (99) |
| 17 | 7 | system von frege (s. 16) system von pr. math. → **von** | **der** | 93 | 72: der Principia Mathematica takes the article | yes | machine reading (98) |
| 17 | 17 | implikation als grundzeichen, unser schema. darunter kommt ¤ nicht vor → **darunter** | **darin** | 85 | 72: im Schema: darin kommt nicht vor | yes | transcription (83) |
| 33 | 14 | vermehrung trivialer obersätze: → **vermehrung** | **vermeidung** | 90 | 72: trivial premisses are to be avoided | yes | machine reading (92) |
| 37 | 19 | evidenten? sätzen. → **evidenten** | **inabundanten** | 90 | 60: technical term, abundant is used in the subject | yes | transcription (72) |
| 37 | 21 | es sei speziell bei? ¤ und ¤ ableitbar; wir ersetzen ¤ durch → **bei** | **zb** | 97 | 54: bei has no object that fits; weak | new | machine reading (99) |
| 42 | 6 | , scheitert sich, wenn wir unsere wertung so modifizieren, dass wir → **scheitert** | **zeigt** | 85 | 95: zeigt sich, wenn wir | yes | machine reading (79) |
| 43 | 2 | nachträge: wir speziellen beweis so angerichtet, dass → **angerichtet** | **eingerichtet** | 90 | 88: Beweis so eingerichtet, dass | yes | machine reading (99) |
| 43 | 20 | methode man nehme alle hinterglieder der axiom??. dann hat man zunächst den trivialen satz → **axiom** | **zusammen** | 96 | 55: man nehme zusammen; der remains unexplained | yes | machine reading (99) |
| 44 | 29 | wenn aus dem a sein das b sein forlg → **forlg** | **folgt** | 80 | 97: A is not a word | new | machine reading (99) |
| 47 | 2 | a, e, i, o in betracht ziehen und zu suchen, ob ein richtiger schluss auskommt; auf diese  → **suchen** | **zusehen** | 92 | 66: zusehen, ob is idiomatic | new | machine reading (93) |
| 84 | 12 | anstelle von ¤ da index 1 steht. → **da** | **der** | 86 | 87: der Index 1 steht: article and subject | yes | machine reading (89) |
| 92 | 17 | an stelle der axiome nur solche ohne freie variablen gesetzt werden. → **nur** | **können** | 93 | 88: modal needed with gesetzt werden | new | machine reading (99)  The other worker (`advice/adviser/79-scope/README.md`, 27 Dec 2026) compared the outline with the same hand on other pages, leaving the page out: nearest by shape *können* (rule right on 13 of 13 *können* and 22 of 24 *nur*), by height above the line *können*, by aspect ratio *nur*; the nearest outline of all is a *nun*.  Their words: it "supports *können* over *nur* given a known interval and two choices. It cannot make the word certain." |
| 92 | 20 | duale bezeichnung: allgemeingültigkeit, erfüllbarkeit. problem der abhängigkeit = problem  → **bezeichnung** | **beziehung** | 95 | 80: duality between validity and satisfiability is a relation | new | machine reading (97) |

Both witnesses for the transcription's word (the machine reading in brackets): p. 8 row 4 nullgliedrige (eingliedrige); p. 9 row 2 hat (habe); p. 43 row 2 speziellen (zu); p. 51 row 16 erwähnung (warnung); p. 92 row 1 fall (fälle).

*Added 26 December.*  The other worker's independent reader (gpt-6.2-sol, of another make than the chain and
than the judge) answered the same sheets blind; its choice is the last column.  It passed its own test on the
planted places (50 of 55 decided) and chose the machine reading at 19 of these 21 and at 33 of the 46
differences it decided.  The two it gives to the transcription: page 17 row 17, and page 37 row 19, where the
labelled outlines themselves come from this transcription's "evident" (see the Hertz comparison above).
Over all 50 places the three witnesses agree on the machine reading at 23 and on the transcription's word at 4.

## The other word differences on the cross-validation pages, read by two outline readers of different make (H20, 26 Dec 2026)

The section above took a sample of 50 places.  These are the remaining 81 places on the same 70 pages where the
machine reading (read blind, by a recogniser that had not seen the page) has another word than this transcription,
endings apart: 51 different words and 30 where one word is part of the other (12 of those differ only in word
division and are left out below).  Three witnesses, none of whom saw the others' answers: an Opus judge and the
other worker's independent reader (gpt-6.2-sol), each with the outline alone and labelled outlines of both words
from other pages; and a reader with this transcription's rows and no image.  Sheets, key and all answers:
`annotations/outline_judge/set_b`; `python scripts/outline_score.py`.

Over the 69 places the Opus judge chose the machine reading at 45 and the transcription at 17; the independent
reader at 37 and 26.  The two made the same choice at 45 of the 58 places both decided; where they differ the
independent reader goes to the transcription 11 times and to the machine reading twice.  **So the list below is
the places both chose the machine reading (31; one more, page 51 row 28, is a fault of my pairing of the two
texts and is left out).**  The reader of the transcription's own text chose the machine reading at 19 of them,
the transcription at 11, and was undecided at 1: where the last column says "transcription", the outline looks
like the machine reading's word to two readers while the sentence speaks for the transcription's, and that is weak
ground for a doubt (the shape is what led the recogniser too).  The column before it says how each word was shown
to the outline readers: where only related words could be shown, the outline readers had less to go on.

| page | row | transcription | machine reading | Opus judge | independent reader | labelled outlines | reader of the transcription's own text |
|---|---|---|---|---|---|---|---|
| 1 | 14 | hinzusehen. logische → **hinzusehen** | **umzusetzen** | 70 | 79 | related words only | machine reading (60): umzusetzen takes an object |
| 2 | 13 | wir sie schlecht übersehen. im allgemeinen, brauchen wir durch das → **brauchen** | **gebrauch** | 85 | 68 | transcription's better | machine reading (60): brauchen does not fit überblicken |
| 3 | 14 | aber sehr dürftig. → **dürftig** | **übrig** | 72 | 93 | machine reading's better | transcription (96): allerdings contrasts with dürftig |
| 3 | 16 | weitere entwicklung, aber erst im zusammenhang mit diesen bekommt er seine → **entwicklung** | **entwickelungen** | 88 | 87 | transcription's better | machine reading (86): plural taken up by diesen |
| 4 | 18 | müssen?. hinweis auf übersetzungen von hertz. → **müssen** | **lassen** | 92 | 99 | both words shown | machine reading (86): nicht unerörtert lassen |
| 5 | 9 | insbesondere erscheint das verhältnis der logik und mathematik in einer neuen licht. → **der** | **von** | 93 | 99 | both words shown | machine reading (91): Verhältnis von X und Y |
| 14 | 18 | schlussprinzip: „kontraposition“, disjunktiver schluss. → **schlussprinzip** | **schlussprinzipien** | 84 | 95 | transcription's better | transcription (54): one principle named, singular heading |
| 16 | 3 | trennung von formeln und regeln. daher unübersichtlichkeit. → **unübersichtlichkeit** | **übersichtlichkeit** | 80 | 79 | related words only | machine reading (66): separating formulas and rules gives clarity |
| 17 | 2 | 1. ausgehend von identische formeln oder axiome → **ausgehend** | **ausgehen** | 78 | 96 | machine reading's better | machine reading (72): noun, parallel to Einsetzung |
| 17 | 12 | weitergehend → **weitergehend** | **weitergehen** | 88 | 96 | related words only | transcription (66): participle heading with direction |
| 17 | 13 | in die richtung des zusammendrängens. formel von nicod → **die** | **der** | 88 | 98 | both words shown | machine reading (68): in der Richtung |
| 24 | 13 | können alle mit hilfe aus der zeichen → **der** | **unserer** | 85 | 99 | transcription's better | machine reading (62): mit Hilfe unserer Zeichen |
| 26 | 1 | ableitung von ¤ aus: sofern man ¤ → **sofern** | **sooft** | 94 | 99 | machine reading's better | transcription (68): sofern man zur Verfügung hat |
| 37 | 22 | ¤ , „wenn ¤ , si ¤ “. das ist eine triviale form der herstellung → **si** | **so** | 87 | 99 | machine reading's better | machine reading (97): wenn, so |
| 41 | 2 | und dieses gelangt mit hilfe des schemas und der formeln i. → **gelangt** | **gelingt** | 62 | 57 | related words only | machine reading (94): dieses gelingt mit Hilfe |
| 84 | 11 | variable, in welcher ¤ als index vorkommt die variablen eingesetzt hat, weil stets → **hat** | **werden** | 95 | 99 | both words shown | machine reading (70): no man in clause, so passive |
| 87 | 23 | erfüllbar. ebenso ¤ → **erfüllbar** | **erfüllt** | 94 | 99 | both words shown | transcription (60): satisfiability is the usual topic |
| 90 | 3 | zurück uf den begriff ¤ - zählig identisch. → **uf** | **auf** | 88 | 99 | machine reading's better | machine reading (98): zurück auf |
| 90 | 14 | ¤ satz. → **satz** | **sätze** | 88 | 97 | both words shown | transcription (56): singular label for one formula |
| 95 | 2 | allgemeine resultate. → **allgemeine** | **allgemeinere** | 93 | 99 | both words shown | undecided (50): both forms fit |
| 95 | 4 | jede formel ist deduktionsgleich mit einer solchen, wo die vorne stehenden all-zeichen sämtlich → **stehenden** | **voranstehenden** | 85 | 99 | transcription's better | transcription (87): vorne stehenden |
| 96 | 18 | so können sukzessiv alle allzeichen hinter der seinszeichen gebracht werden, → **der** | **die** | 90 | 99 | both words shown | machine reading (90): hinter with accusative, plural |
| 104 | 8 | mit allem bisherigen kommt man noch nicth über das endliche hinüber. → **nicth** | **nicht** | 88 | 91 | machine reading's better | machine reading (97): the other is a misspelling |
| 104 | 22 | dann: wir betrachten die menge derjenigen elemente von ¤ , welche die eigenschaft ¤ → **dann** | **denn** | 52 | 61 | both words shown | transcription (93): dann: introduces the step |
| 112 | 18 | element ¤ auch die elemente von ¤ zu enthalten hat. → **enthalten** | **elementen** | 95 | 99 | related words only | machine reading (94): zu Elementen hat |
| 114 | 6 | einer formelvariablen zulassen. daher etwas andere auffassung. → **auffassung** | **fassung** | 88 | 96 | transcription's better | machine reading (76): etwas andere Fassung |
| 120 | 2 | formulieren wie folgend → **formulieren** | **formeln** | 84 | 99 | machine reading's better | transcription (76): formulieren wie folgend |
| 120 | 4 | wir können jetzt unser voriges problem, ob jede allgemeingültige formel der ersten stufe → **jetzt** | **mit** | 96 | 99 | machine reading's better | transcription (97): jetzt; mit is ungrammatical |
| 120 | 13 | andere darstellung: es gibt eine umkehrbare abbildung auf einer echten teilmenge. → **umkehrbare** | **eindeutige** (the machine reading has *umkehrbar eindeutige abbildung*: the transcription lacks the second word) | 95 | 99 | related words only | transcription (57): umkehrbar (eindeutige) Abbildung |
| 120 | 18 | äquivalenz zweier mengen, alle formeln für die zugehörige prädikate. → **alle** | **als** | 95 | 99 | both words shown | machine reading (85): als Formeln |
| 125 | 11 | urleitungsformeln?. entsprechende verrallgemeinerung. → **verrallgemeinerung** | **verallgemeinerung** | 88 | 99 | machine reading's better | machine reading (96): correct spelling |

Both outline readers for the transcription's word, 13 places (the machine reading in brackets; it is wrong there unless noted): p. 1 row 10 besteht (bestand) [text reader: machine reading]; p. 4 row 18 übersetzungen (die); p. 5 row 5 engsten (lauten); p. 5 row 11 literatur (natur); p. 8 row 19 speziellen (zu); p. 9 row 9 sheffersches (sheffers); p. 16 row 11 später (zuletzt); p. 42 row 1 nämlich (indem); p. 42 row 19 besteht (steht); p. 51 row 15 schlussweise (schluss) [text reader: machine reading]; p. 60 row 22 eins (seins) [text reader: machine reading]; p. 104 row 8 hinüber (hinaus) [text reader: machine reading]; p. 125 row 11 urleitungsformeln (formeln) [text reader: machine reading].


## Formulas (26 Dec 2026)

Found by the hidden controls of the second pass over the untranscribed rows (`scripts/gaps2930.py`, `reports/gaps2930.md`):
transcribed rows were given to two formula readers as if they were untranscribed, and every formula of four or more symbols
that both readers typed alike and that is not the transcription's was looked at in the photograph by me.  On the 65 control
rows of the first 57 pages that was 11 formulas of 69.  The transcription is not changed.  In eight the ink has what the
readers typed:

| page | row | transcription | both readers, independently | photograph |
|---|---|---|---|---|
| 6 | 15 | `(\,\&\,B) \lor (A \,\&\,C)` | `(A \& C) \vee (B \& C)` | (A & C) ∨ (B & C), after "(A ∨ B) & C gleichbedeutend mit" |
| 7 | 7 | `B\,\&\,C\,\&\,A ﬂor D)` (mistyped) | `B \& C \& (A \vee D)` | … & C & (A ∨ D) |
| 26 | 2 | `(A \seq \overline{A}) \seq \overline{A})` (a bracket too many) | `(A \to \overline{A}) \to \overline{A}` | (A → Ā) → Ā |
| 33 | 27 | `a\,b\, \seq r` at the second formula of the row | `a b c \to r` | the row has "ab → r" and later "abc → r" |
| 38 | 14 | `a_{k+l} \seq a_k` (letter l) | `a_{k+1} \to a_k` | the index sign is the same as the 1 of "k = 1, 2, …" in the same row |
| 40 | 25 | `… ((C \lor C \seq A) \seq A))\}` | `… ((C \to A) \to A)) \}` | ((C → A) → A))} |
| 51 | 21 | `(x,y)` | `<(x,y)` | a sign < stands before (x, y) |
| 83 | 6 | `A,B,A_1,A_2,B_2` | `A, B, A_1, B_1, B_2` | the fourth item is a B with index 1; the row runs A, B, A₁, B₁, B₂ and a sign for "usw." |

Two more differ only in how a sign is typed and are not doubts: page 42 row 22 (the ink has a dash before q where the
transcription types the sign of negation; a blot stands before the dash) and page 44 row 31 (the transcription types the
line of an inference as a bar over the formula, the readers as a line under the row above).  The eleventh is page 68
row 1: the transcription types the capital as German (`\frA`), both readers as Latin; I count it against the readers.
The transcription types the same letter form as a Latin capital on page 7 row 7, so the two alphabets of this hand are
not typed one way throughout.

On the 22 control rows of the other 39 pages all 11 agreed formulas of four or more symbols are the transcription's.

## Formulas of transcribed rows read by two blind readers of two models (26 Dec 2026)

Notebook, entries of 26 Dec 2026 on the third reading; `reports/gaps2930.md`, "A search for slips in the
transcription's own formulas"; data in `annotations/gaps2930/transcription_formulas.json` and, per page, in block G
of the edition.  241 transcribed rows with a formula of four or more symbols, on the pages of the second pass and
outside the six test pages, were given to a reader (`claude-sonnet-5-6`) with the enlarged photograph of the row, the
words of the row and a mark where each formula stands.  In 223 rows that could be scored the reader typed 178 of 243
such formulas symbol for symbol as the transcription.  The 64 rows with one of the other 65 went to a second reader
of another model (`claude-opus-5-6`), who saw neither the first reading nor the transcription's formula, mixed with
64 rows on which the first reader had the transcription's formulas.  On those the second reader has the
transcription's formula at 71 of 73 places.  On the 65: the transcription's at 14, a third formula at 6, and **at
45 places on 29 pages the first reader's formula, symbol for symbol.**  These are listed here, sorted by what a look
showed.  The transcription is not changed.  The column "transcription" gives the formula with the transcription's
own commands written out (`\rightarrow` for its `\seq`, and so on).

**15 places where the photograph has what the two readers typed.**  I looked at each.

| page | row | transcription | both readers, independently | photograph |
|---|---|---|---|---|
| 10 | 12 | `\overline{A}\lor B)\,\&\,(C \lor \overline{C})` | `\overline{A} \lor B \lor (C \& \overline{C})` | ∨ before the bracket and & inside it; a bracket after B is struck out |
| 22 | 12 | `(A \rightarrow B) \rightarrow ((B \rightarrow A) \rightarrow (A \sim C))` | `(A \to B) \to ((B \to A) \to (A \sim B))` | the last letter is B |
| 28 | 3 | `A \rightarrow (B \rightarrow A \lor B)` | `A \to (B \to A \& B)` | the sign between A and B is & |
| 53 | 1 | `(A \rightarrow B) \rightarrow (\overline{B} \rightarrow \overline{A(a)})` | `(A \to B) \to (\overline{B} \to \overline{A})` | the last term is A under a bar, without (a) |
| 53 | 3 | `(A(a) \rightarrow B(a)) \rightarrow (\overline{B(a)} \rightarrow \overline{A})` | `(A(a) \to B(a)) \to (\overline{B(a)} \to \overline{A(a)})` | the last term is A(a) under one bar; the endings of rows 1 and 3 are exchanged in the transcription |
| 60 | 5 | `(x)(Ex)(x < y)` | `(x)(Ey)(x < y)` | the second quantifier is (Ey) |
| 66 | 14 | `(y)A(y) \rightarrow A(c)` | `(y)A(y) \to A(b)` | the argument is b |
| 81 | 17 | `\,\&\,{\it Inc}(x,u)\,\&\,{\it Inc}(y,u) \rightarrow z = u` | `\& {\it Inc}(x,u) \& {\it Inc}(y,u) \to z = u)` | a closing bracket after u |
| 117 | 19 | `Z(a)\,\&\, Sq(a,b) \rightarrow Z(b))` | `Z(a) \& Sq(a,b) \to Z(b)` | one closing bracket after b, then a full stop |
| 118 | 8 | `(y)A(y) \rightarrow (EX)(x)X(x)` | `(y)A(y) \to (EX)(y)X(y)` | (y) X(y) after (EX) |
| 119 | 11 | `\rightarrow (Ex)(A(x) \lor \overline{A(x)})` | `\to (Ex)(A(x) \& \overline{A(x)})` | the sign between the two terms is & (cramped) |
| 120 | 3 | `(X)(EY)(x)(\overline{X(x)} \lor \overline{Y(x)}) \,\&\,(X(a) \o9r Y(a))` | `(X)(EY)(x)((\overline{X(x)} \lor \overline{Y(x)}) \& (X(x) \lor Y(x)))` | x in both last terms and ∨ between them, two opening brackets after (x); the transcription has a garbled command there |
| 120 | 12 | `\&\,(x)(Ey)Y(x,y))]` | `\& (x)(Ey)Y(x,y)]` | one closing bracket before the square bracket |
| 123 | 10 | `(x)(y)(A(x,y) \sim B(x,y))` | `(x)(y)(A(x,y) \sim B(y,x))` | B(y, x) |
| 123 | 11 | `(x)(y)(ABx,y) \sim A(x,y))` | `(x)(y)(B(x,y) \sim A(x))` | B(x,y) ∼ A(x); the transcription's (ABx,y) is garbled |

**12 places where the transcription's formula is unbalanced or garbled as it is typed.**  Sorted from the typed
formulas alone; I did not look at these photographs.  Both readers typed the formula with the bracket, or the
figure, in question.

| page | row | transcription | both readers, independently | what is wrong as typed |
|---|---|---|---|---|
| 6 | 12 | `(A\,\&\,B)\lor C)` | `(A \& B) \lor C` | a closing bracket too many |
| 10 | 17 | `A\underbrace{\lor B)\,\&\,(A \lor \overline{B})\,\&\,(\overline{A} \lor \overline{B}})` | `(A \lor B) \& (A \lor \overline{B}) \& (\overline{A} \lor \overline{B})` | the opening bracket is missing (the brace under the formula is the transcription's) |
| 16 | 13 | `A \rightarrow \overline{A} \rightarrow B)` | `A \to (\overline{A} \to B)` | the opening bracket is missing |
| 26 | 12 | `\underline{\overline{A} \rightarrow \overline{\overline{A}}) \rightarrow \overline{\overline{A}}}` | `(\overline{A} \to \overline{\overline{A}}) \to \overline{\overline{A}}` | the opening bracket is missing (the underline is the transcription's mark for a premise) |
| 38 | 1 | `a_o,a_1\,a_2,a_3 \dots` | `a_0, a_1 \ a_2, a_3 \dots` | the letter o as an index where both readers have the figure 0 |
| 52 | 2 | `A, A(a), A(a,b,` | `A, A(a), A(a,b)` | the closing bracket is missing |
| 57 | 16 | `A)r) \ : \ r = c` | `A(r) : r = c` | a closing bracket where both readers have an opening one |
| 65 | 14 | `(\overline{ \mathfrak A } \lor \mathfrak B ) \& (\overline{ \mathfrak B } \lor \mathfrak A` | `(\overline{\mathfrak{A}} \lor \mathfrak{B}) \& (\overline{\mathfrak{B}} \lor \mathfrak{A})` | the closing bracket is missing |
| 114 | 4 | `x)A(x) \rightarrow A(a)` | `(x)A(x) \to A(a)` | the opening bracket is missing |
| 118 | 2 | `(x)(A(x) \lor \overline{A(x)}` | `(x)(A(x) \lor \overline{A(x)})` | the closing bracket is missing |
| 118 | 3 | `(X)(x)(X(x) \lor \overline{X(x)}` | `(X)(x)(X(x) \lor \overline{X(x)})` | the closing bracket is missing |
| 118 | 10 | `(y)(A(y) \lor \overline{A(y)}` | `(y)(A(y) \lor \overline{A(y)})` | the closing bracket is missing |

**12 places that are another way of typing the same ink, and no doubt about the transcription.**  Two of them I
looked at (page 22 row 11, page 44 row 26); the others are sorted from the typed formulas.
(28 Dec 2026: three of the twelve, page 123 rows 15 to 17, were no difference at all but a defect of the comparison;
with it repaired the list has 42 places, 9 of this kind.)

| page | row | transcription | both readers, independently | the difference |
|---|---|---|---|---|
| 5 | 22 | `\&, \lor, \rightarrow , \stackrel{\textstyle -}{\ }` | `\&, \lor, \to, ^-` | a bare bar of negation |
| 22 | 11 | `(A \sim B) \rightarrow (B \rightarrow A)` | `\dots \to (B \to A)` | the ink has dots for the first part, which the transcription writes out |
| 26 | 6 | `\underline{ \mathfrak B \rightarrow \mathfrak C }` | `\mathfrak{B} \to \mathfrak{C}` | the transcription underlines a premise; the readers do not type the line |
| 31 | 27 | `\underline{ r\,s\,t\,u \rightarrow v}` | `rstu \to v` | the transcription underlines a premise; the readers do not type the line |
| 32 | 8 | `\underline{ r\,e\,f \rightarrow t}` | `ref \to t` | the transcription underlines a premise; the readers do not type the line |
| 32 | 13 | `\underline{ r\,s\,t\,u \rightarrow v}` | `rstu \to v` | the transcription underlines a premise; the readers do not type the line |
| 32 | 25 | `\underline{ a\,b \rightarrow c}` | `ab \to c` | the transcription underlines a premise; the readers do not type the line |
| 44 | 26 | `\overline{\overline{B} \rightarrow \overline{A}}` | `\overline{B} \to \overline{A}` | bars over B and over A; the long line above is the stroke of the inference, which the transcription types as a bar over the whole (as on row 31 of the page) |
| 63 | 5 | `\underline{ \mathfrak A \rightarrow \mathfrak B }` | `\frac{\mathfrak{A} \to \mathfrak{B}}{\mathfrak{B}}` | the readers type premise and conclusion as a fraction; the transcription underlines the premise |
| 123 | 15 | `\mathfrak E \mathfrak i \mathfrak n \mathfrak d _{x,y}A(x,y)` | `\mathfrak{Eind}._{x y} A(x,y)` | a word in German letters, typed letter by letter or as one group.  Since 28 Dec 2026 the comparison takes the two as the same (notebook H98): **off the list**, the page no longer shows it |
| 123 | 16 | `\mathfrak U \mathfrak m \mathfrak k \mathfrak e \mathfrak i \mathfrak n \mathfrak d _{x,y}A(x,y) \sim \mathfrak E \mathfrak i \mathfrak n \mathfrak d _{x,y}A(x,y)\,\&\, \mathfrak E \mathfrak i \mathfrak n \mathfrak d _{x,y}A(y,x)` | `\mathfrak{Umkeind}._{x,y} A(x,y) \sim \mathfrak{Eind}._{x,y} A(x,y) \& \mathfrak{Eind}_{x,y} A(y,x)` | a word in German letters, typed letter by letter or as one group.  Since 28 Dec 2026 the comparison takes the two as the same (notebook H98): **off the list**, the page no longer shows it |
| 123 | 17 | `\mathfrak E \mathfrak i \mathfrak n \mathfrak d _{x,y}A(x,y)\,\&\,(x)(Ey)A(x,y)` | `\mathfrak{Eind}_{x,y} A(x,y) \& (x)(Ey)A(x,y)` | a word in German letters, typed letter by letter or as one group.  Since 28 Dec 2026 the comparison takes the two as the same (notebook H98): **off the list**, the page no longer shows it |

**6 places I looked at and could not decide.**

| page | row | transcription | both readers, independently | photograph |
|---|---|---|---|---|
| 23 | 16 | `\mathfrak P _1 \rightarrow ( \mathfrak P _2 \rightarrow \dots \rightarrow ( \mathfrak P _t \rightarrow \mathfrak P _k)` | `(\mathfrak{P}_1 \to (\mathfrak{P}_2 \to \dots \to (\mathfrak{P}_k \to \mathfrak{P}_h)` | the indices of the last two letters are hard to tell; an opening bracket stands before the first letter |
| 39 | 4 | `\rightarrow a_k` | `a_k` | no arrow stands before the term in this row; it may belong to the row beside it |
| 51 | 27 | `(f(a) + g(a))(f(a) - g(a)) = f^2(a) - g^2(a)` | `(f(u) + g(u))(f(u) - g(u)) = f^2(u) - g^2(u)` | the six small letters in the brackets: a or u |
| 60 | 17 | `c = 0 \rightarrow (Ex)(x = 0)` | `a = 0 \to (Ex)(x = 0)` | the first letter is written over another |
| 88 | 12 | `\psi(a)` | `\Phi(a)` | to my eye a small phi, not a psi; both readers typed a capital Phi |
| 119 | 9 | `\overline{(X)(Y)(X\,\&\,Y) \rightarrow A}` | `(X)(Y)(X \& Y) \to A` | a long line above the formula: a bar over the whole, or the stroke of an inference |

Nowhere among the 23 places I looked at does the photograph have the transcription's formula against both
readers.  Counting the first two groups, 27 of the 243 formulas of four or more symbols on the 223 rows have a slip in
the transcription, about one in nine; on the hidden control rows of the second pass it was 8 of 80.  The rows that
were not read this way are the 18 that could not be scored, the six test pages, rows with struck or doubtful
tokens or an unsure alignment, and the 87 earlier control rows.

**6 more places where neither reader typed the transcription's formula and the two differ.**  I have not looked
at them.  From the typed forms alone, five are the same signs typed three ways (the stroke of page 9 as a vertical
bar or a slash; several formulas at one mark, of which the first reader typed only the first), and one is a
letter read three ways (page 123 row 18).

| page | row | transcription | first reader | second reader |
|---|---|---|---|---|
| 9 | 10 | `\overline{A}\lor \overline{B} A\, \vert \,B \overline{A}` | `\overline{A} \lor \overline{B}` | `\overline{A} \lor \overline{B} \quad A/B \quad \overline{A}` |
| 9 | 11 | `A \vert B\, {\Big \vert} A \vert B` | `A \circ B` | `A/B \,\big/\, A/B` |
| 9 | 12 | `A \vert A {\Big \vert} \,B \vert B` | `A/A / B/B` | `A/A \,\big/\, B/B` |
| 9 | 13 | `A {\Big \vert} \,B \vert B` | `A / B/B` | `A \,\big/\, B/B` |
| 81 | 18 | `{\it Zw}(x,y,z).{\it Kg}(x,y;u,v)` | `Zw(x,y,z)` | `Zw(x,y,z). \quad Kg(x,y;u,v)` |
| 123 | 18 | `\sim F(x,y)\,A(x,y)` | `\sim \mathfrak{F}_{(x,y)} A(x,y)` | `\sim f_{(x,y)} A(x,y)` |


### A third witness: a reader of the argument alone (28 Dec 2026, notebook H93)

The 45 places were put before a reader (`claude-opus-5-6`) who had the pages as typed and no photograph, with the
transcription's formula and the readers' formula as `A` and `B` in an order drawn at random, both typed out by one
program, and who was not told that a transcription is involved.  Among them, as a check, stood 15 formulas that
the transcription and both readers typed alike beside the same formula with one real change: there it took the
agreed formula 15 times of 15.  Record: `annotations/gaps2930/arbiter_h93/`.  What the argument requires is no
reading of the ink; it is entered here as a third witness, and the transcription is not changed.

**The 15 places where the photograph has the readers' formula:** the argument requires the readers' formula at 12,
the transcription's at 1 (page 118, row 8: the two differ only in the name of a bound variable, which no
argument decides; its lowest certainty), and does not decide at 2.

| page | row | the argument requires | certainty | the reader's reason |
|---|---|---|---|---|
| 10 | 12 | the readers' formula | 93 | the next row distributes over C&not-C into the two disjunctions with C and not-C |
| 22 | 12 | the readers' formula | 97 | introduction of A~B from A→B and B→A; C has no role |
| 28 | 3 | the readers' formula | 96 | replaces the third formula of group II (conjunction): A→(B→A&B) |
| 53 | 1 | the readers' formula | 95 | starting formula with argument-free variables, before the substitution |
| 53 | 3 | the readers' formula | 96 | A(a) and B(a) substituted in all places |
| 60 | 5 | the readers' formula | 95 | composition of (x) and (Ey) over x<y; (x)(Ex) binds x twice and leaves y free |
| 66 | 14 | the readers' formula | 82 | renaming x to y in the row just before, which has A(b); c is not introduced yet |
| 81 | 17 | the readers' formula | 84 | the bracket opened before x≠y must be closed at the end |
| 117 | 19 | the readers' formula | 88 | no bracket is open; A has a surplus closing bracket |
| 118 | 8 | the transcription's formula | 72 | the formula to be proved is (EX)(x)X(x) as in the row above; B differs only by renaming |
| 119 | 11 | the readers' formula | 92 | needs a contradiction for A(x): its negation is (x)(not-A(x) or A(x)) in the next row, so that anything follows |
| 120 | 3 | the readers' formula | 93 | existence of the complement predicate; well-formed, B is garbled with free a |
| 120 | 12 | the readers' formula | 86 | only the square bracket is still open; A has a surplus round bracket |
| 123 | 10 | does not decide | 70 | converse or equality are both relations between predicates; text does not decide |
| 123 | 11 | does not decide | 55 | example of a relation between predicates, both typings doubtful; text does not decide |

**The 6 places not decided from the photograph:** the argument requires the readers' formula at 4 and does not decide at 2.

| page | row | the argument requires | certainty | the reader's reason |
|---|---|---|---|---|
| 23 | 16 | the readers' formula | 80 | chain over all premises P_1..P_k ending in one of them, P_h, as in the special case P_h→(P_k→P_h) |
| 39 | 4 | the readers' formula | 95 | "so muss auch a_k dazu gehören": the element, not an arrow |
| 51 | 27 | does not decide | 85 | the name of the argument variable is not decided by the text |
| 60 | 17 | the readers' formula | 92 | put a=0 for A(a) in A(a)→(Ex)A(x), then 0 for a gives 0=0→(Ex)(x=0) |
| 88 | 12 | the readers' formula | 82 | the logical function is called Phi in the following rows |
| 119 | 9 | does not decide | 58 | the step gives (X)(Y)(X&Y)→A in both; the long bar can only be the inference line of the derivation |

Of the 12 places where the transcription's formula is unbalanced or garbled as typed it took the readers' formula at 10
and did not decide at 2; of the 12 that are another way of typing the same ink it did not decide at 11
(at page 63, row 5, it required the readers' typing, which has the conclusion under the line).

## The 1927 working transcription, development pages: a formula, three additions in the margin, three words typed together (26 Dec 2026, notebook H30 and after)

Status: **observations for the editors, not findings.**  They come from the machine reading of pages the chain
was developed on (so I may read both texts), and I looked at the page photograph myself only where the last
column says so.  I do not read the shorthand; what I can check on a photograph is a formula, a brace, where a
note stands.  The transcription is not changed.

| place | working transcription | machine reading | what speaks for it |
|---|---|---|---|
| p. 7, row 23 (TeX line 755) | `$a' + c = c'$` | `$a'+c=a'$` | On the photograph the right side is an a with a prime (seen by me on the page overview; the formula reader's note: "primes on the first and on the last a, none on the c").  The sentence unfolds `a' < a'` by the definition of `<` and goes on `c + a' = a'`, `(c + a)' = a'`, `c + a = a`: that follows from `a' + c = a'` and not from `c'`. |
| p. 7, note right of that proof (footnote in TeX line 755) | "Beweis nach vollständige Induktion" | "beweis durch vollständige induktion" | Two short lines beside a brace over rows 20 to 24 (seen).  Which small word the ink has I cannot say; "durch vollständige Induktion" is German as it stands, "nach vollständige" is not. |
| p. 8, note right of 4) and 5) (editorial note in the TeX) | "und? ??t sind jedesmal? nicht eine leere Zahlenmenge." | "gemeint sind beidemal nicht leere zahlenmengen" | Three short lines beside a brace that joins points 4) and 5) (seen).  Both points speak of a set of numbers containing a first or a last number, and the remark that non-empty sets are meant both times is what both need.  The transcription's own question marks stand at the words where the two differ.  One machine reading and its collator; no second witness. |
| p. 4, left margin (TeX line 628) | "Einfacher als bei der Geometrie" | the same | Not a doubt: agreement.  Listed because the answer key leaves editorial notes out, so the scorer counted these four words against the reading. |
| p. 4, row 23 | nothing | "definition durch rekursion" between "vollständige induktion als schlussprinzip" and "die erweiterung des …" | Not looked at by me. |
| p. 6, the second number row | `-3^1, -2^1, -1^1 0^1, 1^1 …` | `-3', -2', -1' 0', 1' …` | Typing: the ink has primes (the formula reader: "all seven primes are plain"). |
| TeX lines 801, 864, 884 | vonAxiomen, denGrössen, derAddition | von axiomen, den grössen, der addition | A space is missing. |

## The transcriber's own question marks on 1929/30, beside the blind machine reading (26 Dec 2026)

`transcription/unresolved.tsv` lists 28 words that the transcriber marked with a question mark.  Seven stand in
rows for which a reading exists that was made without the transcription (the blind fold readings; the six test
pages and the pages of the two folds without a blind reading are left out).  Status: one independent machine
reading per place; the figure after the word is the edition's probability for it.

| id | place | transcription | blind reading | |
|---|---|---|---|---|
| U0002 | 2.07 | müsse? | müsse (0.62) | the same word |
| U0538 | 58.03 | und? | und (0.96) | the same word |
| U1310 | 125.10 | Anzahlen? | anzahlen (0.73) | the same word |
| U0067 | 16.10 | "Ersetzbarkeit der drei lauter? durch die eine $…$" | letzten (0.62) | another word, and one that makes the phrase German: the last three replaced by the one |
| U0473 | 51.28 | also? | no word of its own at the place (the reading goes from "Variablenwerte," on) | nothing to add |
| U0890, U1256 | 84.06, 120.05 | eg?, keine? | no word there | nothing to add |

## The scholar loop: places where readers who argue from the mathematics read the transcription otherwise (26 Dec 2026, notebook H38 to H45)

Three tables in `annotations/scholar_loop/ms2930/`, all made by `scripts/scholar_publish.py` from what the
readers of the loop handed in (report: `reports/scholar_loop.md`).  The transcription is not changed by any of
them.  The six test pages are in none.

* `doubts.md` (and `doubts.tsv`): the question round.  90 questions that the whole-lecture reader put to the
  ink, each read twice from the photograph, once by a reader who had the question's reason and once by a reader
  who had only the place.  143 lines, 135 of them on transcribed rows.  Words: read alike by both 83, two
  readings 7, one reader only 5.  Formulas: read alike by both 27, two readings 19 (the strings are compared as typed, so the same formula written with another arrow sign counts as two), one reader only 2.  For the formulas the last column gives the
  calculation: *required* (24) where a line of the ledger fails with the formula as typed and holds with the
  reading; *allowed* (15) where both hold; no line of the ledger on 9.
* `formula_doubts.tsv`: every formula of a transcribed row that a reader of any stage reads otherwise, with who
  proposes it.  76 places; proposed by one kind of reader 22, by two kinds 28, by three and more 26; at 61 a line
  of the ledger fails with the formula as typed; at 22 the typed token is no formula as it stands (brackets that
  do not close, a foreign sign); 52 are proposed (also) by a reader who had no earlier proposal before it.
* `agenda_doubts.tsv`: what the readers of the agenda turn entered at the ink when an open matter of the table
  of results sent them back to a page.  14 places: 8 on transcribed rows (entered as doubts), 6 on rows of
  the machine reading.

What these are worth.  All readers are of one family (`claude-opus-5-6`), and that family reads reproducibly,
its errors included (H36, H39, H43b): two readers who agree are one witness, not two.  The independent evidence
is of another kind and exists for formulas only: a line of the ledger that fails as typed and holds as read is
a calculation anyone can rerun (`ledger/UNIT/checks`), and the planted-error control found 26 of 26 such
errors.  For words there is no such control; the false-question control says only that the readers do not
follow a leading question (0 of 45).  The rule of the loop stands for every line: the mathematics may choose
between readings that the ink allows; it may not put on the page what the ink does not show.

For an expert with an hour: the 24 lines marked *required* in `doubts.md`, then the lines of
`formula_doubts.tsv` whose calculation column says *fails as typed* and whose proposal comes from three kinds of
reader.


## Places raised by the adviser in notes 45 to 70 (26 Dec 2026)

Status: **the adviser's observations, not checked by a reader of Gabelsberger and not checked by me**.  The
other worker's review notes (`advice/adviser/45-…` to `70-…`) name places of 1929/30 where the photograph, a
sign comparison or the mathematics speaks against what stands in the transcription, in our reading or in the
layout.  A reader (claude-sonnet-5-6) went through those notes and made one table of all 144 places; this
section holds the 62 that are a doubt (the note argues for, favours or leaves open another reading),
were not in this file yet, and are not on a reserved page.  Left out: 41 places where the note confirms what
stands, 5 it withdrew itself, 36 already above.  The wording of each row is the reader's summary; **the source
column names the note, which is the authority for what the adviser said**.  Row numbers are as the note gives
them (most count rows from zero; where the note does not say, that is stated).  Nothing in the transcription
or the edition was changed on the strength of this table.

| page | row (numbering) | kind | what stands now | what the note proposes or observes | how strongly | evidence given | note |
|---|---|---|---|---|---|---|---|
| 1 | 1.05 (not said) | word | auxiliary in reading (partner of wird) | read wird | argued | Analogy expressed by Hilbert's name for the subject is singular | `61-disputes/README.md § How often can we ask a useful question?` |
| 2 | 2.05 (not said) | word | hat … mancher vs haben … manche | same problem recurs: hiding one word leaves agreement error in view | open | Follow-up sample | `61-disputes/README.md § Three readings before checking the answers` |
| 3 | 3.05 (zero-based) | word | Mathematikern (reference noun) | noun remains open; ask independent reader whether last turn spells an ending or leaves expansion to grammar | open | Mark resembles Mathematik on 5.09.7 and 51.20.2; no second labelled Mathematikern | `46-continuations/README.md § Inspecting the two apparent wins` |
| 3 | 3.05.1 (zero-based) | word | machine: unter den jüngeren mathematik; reference: unter der jüngeren Mathematikern | please review den; provisional reading unter den jüngeren Mathematikern (machine article, reference noun) | favoured | Short near-horizontal stroke like den elsewhere; nearest der samples have a loop; cosine 0.970 den vs 0.817 der; passage contrasts generations | `46-continuations/README.md § Inspecting the two apparent wins` |
| 4 | 4.09.1 (zero-based) | other | reference expands it to und | image reads Wh. u. Russ. Pr. Math.; conjunction is a small cursive u with a dot; abbreviation and expansion need separate representations | favoured | Consistent with Whitehead and Russell's Principia Mathematica; strongest und examples elsewhere are not close copies | `46-continuations/README.md § Inspecting the two apparent wins` |
| 9 | 9.10–11 (zero-based) | layout or word order | first reader used two marks and two insertions; second put three expressions on first mark and one on last | position relative to German words or ditto signs differs; keep placement disagreement visible | open | Four expressions per row left to right | `57-strokes/README.md § What the two readers supplied` |
| 10 | 10.09 (zero-based) | layout or word order | not said | Two ditto marks and A → A ∨ B follow; a collation pass should preserve the ditto marks even if an expanded reading supplies the two words | argued | Scan confirms the alignment note; replacing A and B by their negations in previous formula explains the line | `47-inference/README.md § A formula can be true and still be a poor reading` |
| 10 | 10.13 (zero-based) | other | ungrouped marks | parentheses in the rendering explain intended scope; keep grouping supplied by the editor separate from visible brackets | argued | Ungrouped marks with modern ∧ precedence change the value on A = 1, B = 0, C = 0 | `47-inference/README.md § A formula can be true and still be a poor reading` |
| 10 | 10.13.0 (zero-based) | word | working label: sowohl | also (… ist dieselbe Wahrheitsfunktion wie … also wie …) | argued | Low loop followed by separate wie; three best also average .964 against .817 for sowohl; differs from broad sign on 18.02 | `47-inference/README.md § How two suspect examples can hide each other` |
| 10 | 10.16 (zero-based) | cancellation | not said | crossed material to the right; wording left unresolved | open | none given | `47-inference/README.md § A formula can be true and still be a poor reading` |
| 12 | 12.13 (zero-based) | other | edition ends in ¤falsch | likely duplicate; underlined formula already contains falsch as in photograph; English gives ¤false | argued | Photograph | `56-places/README.md § What remains after the repair` |
| 13 | 13.24 (zero-based) | other | a colon inside the initial formula and another just outside it | sees one colon | argued | Seen on photograph | `56-places/README.md § What remains after the repair` |
| 14 | 14.05–08 (not said) | other | machine readings | only historical grouping makes 14.05 an identity; 14.06 matches antecedent of 14.08; do not force 14.06 to be a tautology | argued | Chain of equivalences; default grouping fails 14.05 | `66-repairs/README.md § Check what the formula is doing` |
| 15 | 15.07 (zero-based) | formula position | merged German lost f (earlier release) | quoted f is on the page | argued | Collator typed math inside quotation marks | `56-places/README.md § Punctuation in the earlier release` |
| 18 | 18.18 (zero-based) | other | redundant ¤. follows the last expression 𝔅 | photo ends with the letter and a period | argued | Inference 𝔄 → 𝔅 with 𝔄 derived | `56-places/README.md § Punctuation in the earlier release` |
| 19 | 19.05 (zero-based) | cancellation | literal $~~$ and unmatched dollar in edition | row starts with struck A before the four live variables; parse strikes outside protected formula spans first | argued | Edit list; photo shows the cancellation | `56-places/README.md § Punctuation in the earlier release` |
| 19 | 19.06 (zero-based) | formula sign | merged German lost 𝔊; second reader: Latin G | quoted letter; keep its alphabet open | open | Seen on photograph | `56-places/README.md § Punctuation in the earlier release` |
| 19 | 19.16 (zero-based) | formula position | edition's ¤, treated as a word | large letter stands before the small closing signs; readers differ on the letter; cannot decide its name | open | Photograph | `56-places/README.md § Earlier release at 415a54ff, before the repair` |
| 24 | 24.15 (zero-based) | other | only first reader differs | isolated negation bars in lists of symbols on photograph | open | Seen on photograph | `57-strokes/README.md § What to check next` |
| 26 | 26.04 (not said) | layout or word order | not said | Bemerkung goes before über abgeleitete Regeln on 26.03 | argued | Only independent hit of the underline flag on 3,456 boxes | `70-context/README.md § A small optical check` |
| 28 | 28.21–22 (not said) | cancellation | not said | equivalence plausible; cannot determine shorthand wording or resolve cancellations; leave open | open | Mutual implication only | `64-replacement/README.md § What the lower passage can and cannot tell a reader` |
| 31 | 31.06 (zero-based) | other | only first reader differs | line beneath b → c separates the two premises from a → c | argued | Photograph | `57-strokes/README.md § What to check next` |
| 34 | 34.22–23 (not said) | word | not said | restoring können favors wir over wird | favoured | Context completion exercise | `70-context/README.md § What carried over from page 87?` |
| 37 | 37.15 (not said) | word | auxiliary in reading | read erhalten wird; adjective describing this sentence remains a separate dispute | argued | Previous line supplies one sentence, resumed by er | `61-disputes/README.md § How often can we ask a useful question?` |
| 38 | 38.14.2 (zero-based) | word | working label: allein | also (Es bleiben also nur übrig die Sätze …) | argued | Three best also average .968 vs .742 for allein; other allein signs have flatter or descending exit | `47-inference/README.md § How two suspect examples can hide each other` |
| 39 | 39.17 (not said) | formula position | print vs alternative, index slot | schema on 39.16 (} → a _ {) predicts the index slot, gives no numerator or denominator | favoured | Longest repeated cue on neighbouring row | `58-forecast/README.md § Can a page forecast what the scholar will change?` |
| 39 | 39.17–18 (not said) | layout or word order | print puts 7/8 separately under 18 | 7/8 is a subscript of the second a on 17; consume the old occurrence | favoured | Sits low to right of second a as 3/4 does at first; two readers attach it | `58-forecast/ink.md § Two additional checks outside the exact matches` |
| 42 | 42.12–13 (not said) | layout or word order | column and line reading interleave C=b differently | left brace groups A=w, B=a, C=b; C=b level with second formula on right; do not duplicate | argued | Photograph | `58-forecast/ink.md § Two additional checks outside the exact matches` |
| 43 | 43.04 (not said) | word | goklenischen vs gocklenischen | differs by one c; removed from third-word set in a sensitivity check | open | Spelling variant of a name | `55-neither/README.md § Why I would withhold a verdict` |
| 43 | 43.05 (not said) | word | auxiliary in reading | read haben | argued | Alle Obersätze parallel to alle Untersätze earlier | `61-disputes/README.md § How often can we ask a useful question?` |
| 43 | 43.10 (not said) | word | goklenischen vs gocklenischen | differs by one c; removed from third-word set in a sensitivity check | open | Spelling variant of a name | `55-neither/README.md § Why I would withhold a verdict` |
| 47 | 47.01 (zero-based) | word | disputed endings offered by A1 | optical vote restores einer; preserve uncertainty about intended inflection | favoured | Winning sign lands within indexed word interval | `49-agreement/README.md § Can an unexplained sign find the missing word?` |
| 47 | 47.08 (zero-based) | other | arrow back, opening quotation mark missing | compare the collator's „$\to$“!) and the photograph | open | none given | `56-places/README.md § What remains after the repair` |
| 49 | 49.19 (zero-based) | formula position | edition: hier kann nur ¤ [mit?] M vertauscht werden | hier kann nur M [mit?] M̄ vertauscht werden | argued | Two similar letters with clear bar above the second; second reader, older image description; every optimum then puts M at 4 and M̄ at 6 | `56-places/README.md § A wrong choice between equally good positions` |
| 49 | 49.19 (zero-based) | word | mit (doubtful) | keep the connector doubtful | open | Little sign on 49.19 looks different from the one on 49.28 | `56-places/README.md § A wrong choice between equally good positions` |
| 51 | 51.20 (zero-based) | word | disputed endings offered by A1 | optical vote restores solche; preserve uncertainty about intended inflection | favoured | Winning sign lands within indexed word interval | `49-agreement/README.md § Can an unexplained sign find the missing word?` |
| 53 | 53 rows 7 and 9 (zero-based) | layout or word order | transcription: sukzessive Einsetzungen! follows the formula; layout: precedes it | position of marginal note relative to 53.08; joining fragments and placing note after gives 18 symbol errors instead of 35 | open | Matching both words puts the correctly read formula on the wrong side | `50-substitution/README.md § Why H10 can miss a complete formula` |
| 56 | 56.08 (not said) | word | hinzu | considered hierzu and left it alone | open | Page context only | `62-neighbours/README.md § A second opinion where the machines agree` |
| 59 | 59.07–09 (not said) | layout or word order | equals left separate (59.09 response) | 100 and k from 59.07 are upper limits in 59.09 | favoured | joins58 match; reader two leaves equals on 59.08, reader three includes it | `58-forecast/README.md § Link ink once and keep the physical rows` |
| 60 | 60.15–16 (not said) | word | not said | Wir würden leads to also bekommen instead of alle bekommen | favoured | Context completion exercise | `70-context/README.md § What carried over from page 87?` |
| 63 | 63.20 (zero-based) | other | only first reader differs | isolated negation bars in lists of symbols on photograph | open | Seen on photograph | `57-strokes/README.md § What to check next` |
| 66 | 66.17 (not said) | formula sign | third reading contest; contextual conjecture German B(b) | leave C(b) doubtful, with German B(b) as contextual conjecture | open | Looped top and rounded return like C's in 61.20; predicted left extension hard to see | `58-forecast/ink.md § 66.17 · A failed stroke prediction` |
| 77 | 77.02 (zero-based) | word | transcription: zur; A1, Opus text and Opus image: für | Beispiel für Herstellung der Normalform (provisional diplomatic reading; heading) | argued | All nine other zur have lower loop, upstroke, downstroke; here one isolated diagonal below the line; für cosine .992 vs zur .882 | `49-agreement/README.md § A diagonal that changes the reading of page 77` |
| 78 | 78.07 (not said) | layout or word order | seven sign disagreements in H26b count it; blind readers typed both | existential implication is the second piece on the line; second right arrow live, two E's, no cancellation | argued | Both readers supply it in insert after 1 (90, 88); both inclusions hold on all models checked | `58-forecast/README.md § What changed when I kept the extra pieces` |
| 84 | 84.11 (zero-based) | word | both text readers lost it; image pass recovered die | raised loop like die just before the second Variable; leans to singular die Variable in the general description; verb and following connective open | favoured | Example below substitutes variable with index 1 for the one with index 2 | `49-agreement/README.md § Can an unexplained sign find the missing word?` |
| 87 | 27 (not said) | word | all machine outputs: also folgt; transcription: also folgen; image confirmed folgt at 75 | würde calls for folgen; after correcting line 25 the reading folgt is grammatically suspect | argued | Es würde … also folgen: conditional about derivability | `68-witness/README.md § A case for reading the sentence twice` |
| 87 | 87.14 (not said) | layout or word order | boundary within one list | boundary moves left by one item and the dots; scholar kept | open | Simultaneous replacement preserves shared sequence | `58-forecast/README.md § What changed when I kept the extra pieces` |
| 97 | 97.11 (zero-based) | formula sign | formula without negation | check a missing negation first: short horizontal stroke over the A toward the argument; extent unclear | open | Photograph; first reader mentions it but omitted it | `57-strokes/README.md § What to check next` |
| 102 | 102.11–13 (zero-based) | formula position | German closes expression before hinzuzunehmen?; English gives “to add? → P(y))” | retranslate rows 11–13 as one question; right end of formula stands above and to the right of the last shorthand and question mark | argued | Original photograph; open parenthesis; changed formula order relative to words | `56-places/README.md § Read to the end of the question` |
| 103 | 103.15 (zero-based) | other | a quoted mark left; row reports zero | keep unresolved | open | Readers' proposals fell below cutoff | `56-places/README.md § What remains after the repair` |
| 104 | 104 r10 (not said) | other | proposed infinity axiom taken literally has y in x and y in no z | beware of using it as the definition; unit reader noticed reversed membership | open | Set z to x gives contradiction | `69-convergence/README.md § Why a history matters for the manuscript` |
| 104 | 104.04–05 (not said) | layout or word order | row break position | row break moves across the start of a quantified clause; scholar kept | open | Simultaneous replacement preserves shared sequence | `58-forecast/README.md § What changed when I kept the extra pieces` |
| 104 | 104.15 (not said) | formula sign | rival: German D | German D occurs later on 104.22; scholar switched | favoured | Retrieval from later row; semantic clue Durchschnitt | `58-forecast/README.md § Can a page forecast what the scholar will change?` |
| 104 | 104.23 (not said) | word | A1, Sonnet, final Opus: hat | haben (first word on the second line) | argued | Relative clause continues from Elemente; preceding line: elements that have property A; matches archive | `61-disputes/README.md § Look past the line break, even when readers agree` |
| 106 | 106.15 (zero-based) | other | a quoted mark left; row reports zero | keep unresolved | open | Readers' proposals fell below cutoff | `56-places/README.md § What remains after the repair` |
| 112 | 112.17 (zero-based) | word | disputed endings offered by A1 | optical vote restores jede; preserve uncertainty about intended inflection | favoured | Winning sign lands within indexed word interval | `49-agreement/README.md § Can an unexplained sign find the missing word?` |
| 118 | .09 (zero-based) | formula sign | two readings open (c or r for d) | one unresolved choice repeated three times; keeps only a weak prior for c | open | Two marks have a hook at top, one a faint lower sweep; c's on 53.08 and .10 have hooks; no matched unambiguous r | `50-substitution/README.md § 118 · When logic has exhausted its evidence` |
| 118 | 118.09 (zero-based) | formula sign | both second-only differences | argument letter open | open | Substitution leaves it open | `57-strokes/README.md § What to check next` |
| 119 | 119.19 (not said) | formula sign | not said | first connective is overwritten | open | none given | `48-alphabets/README.md § Why 119 breaks the rule` |
| 119 | 119.19–20 (not said) | formula position | not said | initial bars appear over the first binder, right-hand bars over the formula application; a diplomatic transcription should record those physical extents | argued | Physical bar extents on photograph | `48-alphabets/README.md § Why 119 breaks the rule` |
| 119 | rows 3, 5, 6, 7, 8, 9, 10 (not said) | layout or word order | applied order 3, 6, 10, 9, 8, 7, 5 | left-column fragments belong in order 3,5,6,7,8,9,10; right-column additions in rows 7, 8 and 10 | argued | Photograph confirms; collator notes request file order; only this order with proofs on 118 reads forward first | `51-columns/README.md § The instructions and what happened` |
| 122 | 122.11 (zero-based) | cancellation | cancelled row | sign written twice, first low x,y before Y(x,y), then small parenthesised pair before Y(y,x); evidence of notation only | argued | Photograph | `57-strokes/README.md § What is the sign on 123.18?` |

## Asked from an argument: the hard matters of 1929/30 (26 Dec 2026, notebook H62)

Seven readers each worked out one matter of the lecture that no program decides (brief
`config/scholar_argue.md`) and went back to the photographs where the argument hung on a reading.  Nothing here
changes the transcription.  The readers had the page texts with the doubts already on record, so a line that
repeats an earlier doubt is a confirmation by someone who knew it, not an independent reading.  Certainty is the
reader's own.

| page | row, word | what stands now | what the reader saw, and what the argument has to do with it | certainty | new? |
|---|---|---|---|---|---|
| 120 | 5, word 12 | transcription: "(mit [keine?] freien" | a word crossed by slanting strokes: a false start, by its stem and arch probably *Formel* as in row 4; nothing is to be read between *mit* and *freien*.  The argument: formulas of the first stage are to have free formula variables, so "keine" would make the question miss the formulas it is about | 90 | new as a cancelled word; the reader knew that earlier readers doubted "keine" |
| 124 | 21, word 1 | not transcribed | under four or five cancelling strokes a first start of *Einführung* (as in row 20); no remark on choice is hidden there, which the argument had asked | 80 | new |
| 115 | 17, word 7 | machine reading: *früherer* (doubtful) | *voriger*, by the cutting of *voriges* (p. 120, line 4); the sense is the same ("unser voriger Hilfssatz"), and on p. 120 the same word points back seventeen pages, so it does not mean the page before | 86 | new |
| 99 | 21, word 11 | machine reading: *identisch* | the ink has *identisch* (the reader keeps it).  The argument needs *erfüllbar*: "otherwise the formula would be satisfiable for k things" is what contradicts the assumption; with *identisch* the sentence is false (the reader gives a formula).  A slip of the writer, to be noted by an editor and not corrected | 96 for the ink | new as a slip |
| 101 | 14 | machine reading: the formula as typed | a struck *(z)* is visible in the prefix: the writer mended a quantifier in this row himself.  It bears on row 17, whose prefix as written makes the formula valid for every number of things | seen, not rated | new |
| 38 | 14, word 8 | transcription: `a_{k+l}` (letter l) | the index is the figure 1 (short straight stem as in rows 2 and 20; the l of row 13 is a tall loop).  The argument: with 1 these are exactly the sentences no axiom system without superfluous premises can lack; with l they would depend on one another | 97 | on the list (line "38, 14"); confirmed |
| 38 | 11 and 16 | transcription: "in ab wendnts", "evidenter" | *inabundantes*, *abundanter* | 88 | on the list; confirmed |
| 40 | 12–13 | transcription: "[Vertauschung?] auf die [Evidenz?]" | *Verzicht auf die Abundanz*: no *in-* sign and no dot as on p. 38 row 11.  The sense wants "giving up the *restriction on* abundance"; the ink does not have it, so the looseness is the writer's and is not to be mended | 80, 87 | on the list; confirmed |

## Letters cut out and judged blind, at places found by locators who see no letter (27 Dec 2026, notebook H76 to H82)

Two locators (Opus and Sonnet, each alone) get a typed formula row with every variable letter replaced by a
numbered blank and say only where on the page each letter stands; they are told no letter and asked nothing
about content.  At the places both name, the letters are cut out and shown to two judges (Opus and Sonnet, each
alone) who see no formula, no row and no page, only labelled letters and the cut letters, with hidden controls
among them.  Where a page has too few labelled letters, examples come from other pages of the same hand.
Files: `annotations/letter_locate/`, `annotations/letter_check/`.
*A fault found and mended (notebook H79, H80).*  In the first packets with examples from other pages (H78,
and the packet for page 51) the cuts kept the colour of the paper and the examples of rival letters came from
pages of different tint; a judge could have been led by the paper, and one judge said so.  All these places
were put before new judges with grey cuts at fixed levels and with hidden controls taken from pages, and where
possible rows, that hold both rival letters (H80).  Every letter came out as in the first run; each judge named
every hidden control (20 a model in the rerun, 5 in the packet of page 123).  The certainties below are those
of the rerun; page 123 row 10 was never affected.

| page | row | transcription | what was found | status |
|---|---|---|---|---|
| 123 | 10 | `(x)(y)(A(x,y) \sim B(x,y))` | both judges read the two arguments of the second relation as **y, x** (certainty 97 and 98; 99 and 99); each names 5 of 5 hidden controls.  With y, x the row says that B is the converse of A, not that the two hold of the same pairs | on the list (section "Formulas of transcribed rows read by two blind readers", line "123, 10": `B(y,x)`); confirmed by a route that shares nothing with it but the photograph, and by the other worker's reading of the image (note 81) |
| 123 | 11 | `(x)(y)(ABx,y) \sim A(x,y))` | both locators: the last bracket holds **one** letter and no comma (after it come two closing brackets), so the second argument of the last relation has no ink; one adds that before the first pair of letters the ink has one capital and an opening bracket, where the typing has two capitals and no bracket | on the list (same section, line "123, 11": `B(x,y) \sim A(x)`); the build confirmed, the letters not judged |
| 60 | 5 | `(x)(Ex)(x < y)` | both judges read the letter of the second quantifier as **y** (certainty 99 and 99; first run the same) | on the list (line "60, 5": `(x)(Ey)(x < y)`); confirmed by this route |
| 118 | 8 | `(y)A(y) \rightarrow (EX)(x)X(x)` | both judges read the last two letters as **y, y** (98 and 98; 98 and 98; first run the same) | on the list (line "118, 8": `(EX)(y)X(y)`); confirmed by this route |
| 66 | 14 | `(y)A(y) \rightarrow A(c)` | both judges read the last argument as **b** (96 and 93; first run 96 and 92) | on the list (line "66, 14": `A(b)`); confirmed by this route |
| 60 | 17 | `c = 0 \rightarrow (Ex)(x = 0)` | both judges read the first letter as **a**, with low certainty (62 and 55; first run 62 and 60), and both say that one letter is written over another and that the a lies on top | on the list as not decided from the photograph (`a = 0`); now: a over another letter, both judges, low certainty |
| 51 | 27 | `(f(a) + g(a))(f(a) - g(a)) = f^2(a) - g^2(a)` | both judges read the small letter in the brackets as **u** at five of its six places (Opus 72, 85, 82, 88, 95; Sonnet 77, 68, 65, 83, 93) and both say *cannot tell* at the sixth, the argument of g in the second factor (35 and 35): a small blotted mark with neither a bowl nor two clear stems.  The six hidden controls were a and u out of the same rows of pages 31, 32 and 43, all named by both | on the list as not decided from the photograph (`f(u)` … `g^2(u)`); now: u at five places; the sixth is not readable alone, the identity needs one argument throughout and the ink there allows it |
| 63 | 8 | `\mathfrak A \rightarrow \mathfrak B(x)` and `\mathfrak B(x) \rightarrow \mathfrak A` | both judges read the letter in each of the two brackets as **a** (96 and 95; 94 and 95), with x among the letters offered | new on this list.  A reader of the scholar loop, who knew the formula, had changed x to a from the mathematics and the ink (ledger c16 L03, table line R148); now shown to judges who knew neither (H81) |
| 31 | 22 | `a\,b\,c \rightarrow c` | both judges read the third letter as **d** (98 and 98), with c among the letters offered | new on this list; as above (ledger c08 L21, table line R081) |
| 51 | 26 | `(x + y)(x - 2) = x^2 - y^2` | both judges read the sign after the minus as **y** (93 and 93), with 2 among the signs offered and labelled 2s before them, one of them from this row | new on this list; as above (ledger c13 L12, table line R126) |
| 22 | 5, fourth formula (the line our second pass has as row 6) | `(B \seq C) \seq ((A \seq C) \seq (B \seq C))` | both judges read the fourth and the fifth capital as **B, A** (98 and 98; 98 and 97), with C among the signs offered: `(B → C) → ((A → B) → (A → C))`, the chain inference | new on this list.  The loop's reader of the unit had changed the two capitals (ledger c06 L12, table line R053) and our second pass had typed the line so; now shown to judges who knew no formula (H82).  The line of page 53 that uses this axiom (ledger c13 L34, open in its own unit for want of the photograph, settled in the table by the reader of page 22) now rests on a blind reading too |
| 22 | 12 | `(A \seq B) \seq ((B \seq A) \seq (A \sim C))` | both judges read the last capital as **B** (98 and 92), with C among the signs offered | on the list (section "Formulas of transcribed rows read by two blind readers", line "22, 12"); confirmed by this route (ledger c06 L17; the same for the line c13 L44 of page 54) |
| 28 | 3 | `A \seq (B \seq A \lor B)` | both judges read the connective between the last two capitals as **&** (95 and 95), with ∨ among the signs offered and five labelled examples of each | on the list (same section, line "28, 3"); confirmed by this route (ledger c07 L52, table line R070) |
| 29 | 9 | `A \seq B = {\rm Max}((B - A), B)` | both judges read the last sign in the brackets as **0** (88 and 68), with B among the signs offered: one closed slanting oval with a tail to the right, no stem and no bowls | named among the formulas that fail as typed (section "Formulas", p. 29); the loop's reader had read 0 (ledger c07 L75, table line R075); now shown to judges who knew no formula.  The second judge's certainty is the lowest of the run |

*Read as typed in the same run (H81), recorded because a verdict of the loop rests on them.*  Page 60 rows 13
and 14: the digit and the letter of each row are **1, b** and **0, a** (93 and 96, 97 and 97; 93 and 94, 85
and 75), as the transcription has them; the substitution that would give row 15 is the other way round, so the
slip is the writer's.  Page 105 row 12 (a row of the second pass): the last letter is **c** (98 and 97) and the
letter above the struck one in the premise is **e** (90 and 88), as typed; the conclusion that would hold needs
e in the last place.  Page 104 row 10 (second pass): under the bar the first letter is **y** (98 and 99), as
typed, where the axiom would need z; the second was read as the digit **2** by both judges (80 and 97), where
z is typed.  A 2 cannot stand there, and neither judge reads the y that the other order would need.  To my eye,
and I know the formula, it is a z with a round head, like the z of the quantifier in the same row, which the
judges had before them as a labelled z; the digit was among their classes for another place.

*Two rows that are not built as typed, found by the locators (H82).*  A locator sees the typed row with its
letters blanked and is told to say so where the ink is built otherwise.  On page 29 both locators, each alone,
could not place one blank in each of two rows and gave the same reason.  Row 15 (`A \seq (B \seq A) = 0?`):
after the equals sign stands no single sign but a tall brace that opens several lines of longer expressions.
Row 18 (`(A \seq B) \seq ((B \seq C) \seq (A \seq C))`): between the last opening bracket and its arrow the
ink has three signs where the typing has one letter.  Both agree with what readers of the loop had found from
the mathematics and the photograph (ledger c07 L83: a brace of three lines; L85: `(A → C) → ((B → C) → (A ∨ B →
C))`, where the second capital also differs from the typing).  Neither locator knew a letter or was asked
about content.

*Places at the cut edge of the page picture, typed by two readers who saw the page built wider (H89).*  Each
reader alone, with the row's band from the page rebuilt 130 pixels wider and the typed row without its end;
no neighbouring rows, no argument (`annotations/edges/h89/`).  Listed, nothing applied.

| page | row | transcription | what the readers typed | note |
|---|---|---|---|---|
| 120 | 17 | `vollst. Ind. $(Y)$ für alle $X$` | both a closing square bracket **]** after the last sign (85 and 80), followed by a drawn line | the bracket that row 16 opens (`$(EY)[$`) is closed nowhere in the transcription |
| 89 | 13 | `Element vorkommt.` | both a closing round bracket **)** at the right edge (80 and 55) | agrees with the observation in the first table of this file (89, 13: a remark in brackets at the right, not transcribed) |
| 125 | 4 | `$b$ gehört zu der Kette von $a$` followed by the mark for formulas left out | the line of ink goes on after the last word with two outlines and a formula; both typed its end as a closing bracket and a colon (60 and 65) | found because a hidden control built on this row failed; the piece is in no layer of the edition (our rows 5 to 7 are the formulas of the lines below) |

Not listed as a doubt: page 100 row 15, where one reader saw a closing bracket struck through (65) and the
other a brace (30); row 16 ends in the bracket.

*An ending on page 108, rows 13 and 14 (the other worker's notes 93 to 95).*  Both rows have the shape *von
A - Dinge oder von B - Dinge sein*, and the edition prints *Dinge* at all four places.  The other worker
grouped the outlines with their addresses hidden: the two after B share a further low hump with the one
indexed *Dingen* of page 123 row 4, the two after A go with the *Dinge* of row 12; position on the line does
not explain it.  Our first reading had *Dinge … Dingen* in row 13 and the second pass levelled it.  *Dinge …
Dingen* stands as a live alternative in both rows; whether the stroke is the ending is open, and nothing is
changed (no endings stage: H21, H22).

## Places argued by the other worker in notes 117 to 122 (28 Dec 2026)

Not read anew in the ink; listed so that an editor finds the argument.  Not built into the pages (the place is shown there already).

| page | row | what stands | what the note argues | note |
|---|---|---|---|---|
| 87 | 23 | transcription: erfüllbar; all machine stages: erfüllt (row of the table above, both words shown on the page) | favours erfüllt: page 100 rows 7 to 12 are the one distant passage that uses both words, erfüllt for given functions on the numbers and erfüllbar for the existence of a model, and the step on 87 fixes the relation on the numbers; the word was not read again from the photograph | `advice/adviser/121-passages/README.md` |
