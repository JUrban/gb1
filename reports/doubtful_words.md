# The transcriber's doubtful words: what the recogniser sees in the ink

The expert transcription marks words with a question mark; 27 of them could be located on a manuscript line (`annotations/examine/lines.tsv`).  For each the table gives the optical evidence at the place of the word: the share of the transcribed word among all candidate words without any language model (*support*) and its *rank*, the optically best candidates, and what the recogniser reads at that place when it reads the line on its own.  *supported* = best or second-best candidate with support ≥ 0.2; *plausible* = among the ten best, or read by the recogniser on its own; *not supported* = neither.

This is evidence, not a ruling: the recogniser gets about three words in four right, it knows only words it has met, and the stretch of ink it assigns to a word can be off.

## Words on pages the recogniser has never seen (7)

These are independent statements (dev and test pages; split model).  Summary: plausible 3, not supported 2, supported 1, word unknown to the recogniser 1.

| page, line | transcribed | judgement | support | rank | optically best candidates | free reading at that place |
|---|---|---|---|---|---|---|
| p. 64, l14 | Sprache? | not supported | 0.000 | 5 | sprich 0.72, sprechen 0.26, speiche 0.03, streich 0.00, sprache 0.00 | zu sprechen kommt |
| p. 64, l15 | Vorläufig? | plausible | 0.000 |  | vorleser 0.89, vorlage 0.08, verleger 0.02, vorwerfen 0.00, vorlesung 0.00 | vorläufig |
| p. 91, l01 | würden? | supported | 0.999 | 1 | würden 1.00, werden 0.00, würzen 0.00, würde 0.00, dürfen 0.00 | würden |
| p. 91, l07 | da? | not supported | 0.000 | 59 | im 0.57, um 0.23, am 0.10, r 0.08, s 0.01 | im |
| p. 91, l19 | Schritten? | word unknown to the recogniser | 0.000 |  | schemata 1.00, schmatz 0.00, schema 0.00, schmal 0.00, schemas 0.00 | schemata ¤ |
| p. 113, l01 | Überleitung? | plausible | 0.000 |  | ableitung 0.80, herleitung 0.18, übersetzung 0.01, überlegung 0.01, überreizung 0.00 | überleitung |
| p. 113, l16 | gedrängen? | plausible | 0.000 |  | gedränge 1.00, gedrängt 0.00, gedanken 0.00, drängen 0.00, gedanke 0.00 | gedrängen |

## Words on training pages (20)

The recogniser was trained on these lines with the transcriber's word as the label.  Support for the word is therefore expected and proves nothing; these rows are listed for completeness.  What may be worth a look is a lack of support *despite* that training (2 words: p. 12 Dann?, p. 120 keine?).  A cleaner test would need a model trained from the start without these lines (about eight GPU hours; not done).

| page, line | transcribed | judgement | support | rank | optically best candidates | free reading at that place |
|---|---|---|---|---|---|---|
| p. 2, l07 | müsse? | supported | 0.999 | 1 | müsse 1.00, müssen 0.00, muss 0.00, füsse 0.00, masse 0.00 | müsse |
| p. 3, l10 | schülerisch? | supported | 1.000 | 1 | schülerisch 1.00, prahlerisch 0.00, malerisch 0.00, syrisch 0.00, tierisch 0.00 | schülerisch |
| p. 11, l09 | wir? | supported | 1.000 | 1 | wir 1.00, wird 0.00, dir 0.00, war 0.00, mir 0.00 | wir |
| p. 11, l10 | diese? | supported | 0.831 | 1 | diese 0.83, dieses 0.07, diesen 0.06, dies 0.03, dieser 0.00 | diese |
| p. 12, l21 | Dann? | not supported | 0.000 | 5 | wenn 1.00, denn 0.00, wann 0.00, wen 0.00, dann 0.00 | wenn |
| p. 16, l10 | lauter? | supported | 0.993 | 1 | lauter 0.99, lauten 0.01, läutern 0.00, läuten 0.00, lautet 0.00 | lauter |
| p. 32, l06 | den? | plausible | 0.142 | 3 | der 0.47, des 0.35, den 0.14, de 0.02, er 0.00 | den |
| p. 39, l11 | Ebenso? | supported | 1.000 | 1 | ebenso 1.00, eben 0.00, ebene 0.00, eden 0.00, geben 0.00 | ebenso |
| p. 40, l12 | Evidenz? | supported | 1.000 | 1 | evidenz 1.00, evident 0.00, residenz 0.00, evidente 0.00, evidenten 0.00 | evidenz |
| p. 40, l13 | Vertauschung? | supported | 0.999 | 1 | vertauschung 1.00, vertauschen 0.00, vertauscht 0.00, vertuschen 0.00, verstauchen 0.00 | vertauschung |
| p. 51, l28 | also? | plausible | 0.012 | 15 | das 0.28, ans 0.17, a 0.08, an 0.06, aas 0.06 | also |
| p. 54, l11 | entgegen? | supported | 1.000 | 1 | entgegen 1.00, entgehen 0.00, entlegen 0.00, engeren 0.00, entnehmen 0.00 | entgegen |
| p. 58, l01 | doch? | supported | 0.991 | 1 | doch 0.99, noch 0.01, koch 0.00, dich 0.00, docht 0.00 | doch |
| p. 58, l03 | und? | supported | 0.999 | 1 | und 1.00, sund 0.00, mund 0.00, rund 0.00, bund 0.00 | und |
| p. 84, l06 | eg? | supported | 0.998 | 1 | eg 1.00, weg 0.00, e 0.00, er 0.00, werg 0.00 | eg |
| p. 101, l08 | weniger? | supported | 0.748 | 1 | weniger 0.75, wenig 0.25, wange 0.00, menge 0.00, wege 0.00 | weniger |
| p. 112, l19 | Vorhand? | supported | 0.850 | 1 | vorhand 0.85, vorhin 0.10, vorhanden 0.05, vorher 0.00, vorhaben 0.00 | vorhand |
| p. 119, l08 | wollen? | supported | 0.538 | 1 | wollen 0.54, wallen 0.24, sollen 0.13, allen 0.06, sole 0.02 | wollen |
| p. 120, l05 | keine? | not supported | 0.000 | 84 | e 0.66, de 0.15, eg 0.04, den 0.03, wen 0.02 | den |
| p. 125, l10 | Anzahlen? | supported | 1.000 | 1 | anzahlen 1.00, auszahlen 0.00, zahlen 0.00, anzahl 0.00, anzahlung 0.00 | anzahlen |

Lines in full (transcription / free reading):

* p. 2, l07: kalküls müsse das logische schliessen sehr abkürzen und beschleunigen  
  → kalküls müsse das logische schliessen sehr abkürzen und beschleunigen
* p. 3, l10: mathematischen logik tatsächlich etwa schülerisch waren. man  
  → mathematischen logik tatsächlich etwa schülerisch waren. man
* p. 11, l09: dann ¤ jedenfalls „wahr“, wenn wir die wahrheitswerte eintragen.  
  → dann ¤ jedenfalls „wahr“, wenn wir die wahrheitswerte eintragen.
* p. 11, l10: wenn umgekehrt diese der fall ist, dann ist jedenfalls, sooft ¤ wahr sind,  
  → wenn umgekehrt diese der fall ist, dann ist jedenfalls, sooft ¤ wahr sind,
* p. 12, l21: dann auch umgekehrt jede identische formel ein schlussprinzip darstellen.  
  → wenn auch umgekehrt jede identische formel ein schlussprinzip darstellen.
* p. 16, l10: notwendigkeit der dritten formel. ersetzbarkeit der drei lauter durch die eine  
  → notwendigkeit der dritten formel. ersetzbarkeit der drei lauter durch die eine
* p. 32, l06: in den betrachteten beispiel erhalten wir eine schärfere konklusion, wenn wir zunächst einsetzen  
  → in den betrachteten beispiel erhalten wir eine schärfere konklusion, wenn wir zunächst einsetzen
* p. 39, l11: sie ja nur etwas fordert, für den fall, dass 5 dieser dinge gehört. ebenso sind die axiome  
  → sie ja nur etwas fordert, für den fall, dass 5 dieser dinge gehört. ebenso sind die axiome
* p. 40, l12: evidenz ein unabhängiges axiomsystem herzustellen  
  → evidenz ein unabhängiges axiomsystem herzustellen
* p. 40, l13: vertauschung auf die  
  → vertauschung auf die
* p. 51, l28: in der mathematik dieselbe? bezeichnung für variablenwerte, also für variable funktionen, dabei aber ist die zahl der argumente  
  → in der mathematik dieselbe bezeichnung für variablenwerte, also für variable funktionen, dabei aber zahl der argumente
* p. 54, l11: hier entgegen wir aus der identischen formel umgekehrt die regel als  
  → hier entgegen wir aus der identischen formel umgekehrt die regel als
* p. 58, l01: nun sind wir aber doch nicht mit der formalisierung des schliessens  
  → nun sind wir aber doch nicht mit der formalisierung des schliessens
* p. 58, l03: allgemeine urteil?? vorderglied und das?? allgemeine urteil  
  → allgemeine urteil im vorderglied und das allgemeine urteil.
* p. 64, l14: auf diesen punkt noch des näheren zur sprache kommen.  
  → auf diesen punkt noch des näheren zu sprechen kommt.
* p. 64, l15: vorläufig wollen wir uns erst mit dem prädikatenkalkül und seiner anwendung  
  → vorläufig wollen wir uns erst mit dem prädikatenkalkül und seiner anwendung
* p. 84, l06: identisch ist, wenn ¤ eg eine anzahl ist.  
  → identisch ist, wenn ¤ eg eine anzahl ist.
* p. 91, l01: wir würden nun entsprechend dem fall beim aussagenkalkül einen satz  
  → wir würden nun entsprechend dem fall beim aussagenkalkül einen satz
* p. 91, l07: bereiche gelöst, in denen der satz gilt, dass jede beweisbare formel da  
  → bereiche gelöst, in denen der satz gilt, dass jede beweisbare formel im
* p. 91, l19: bei den schritten für ¤  
  → bei schemata ¤ für ¤
* p. 101, l08: bei weniger als 4 individuen stimmt das nicht mehr.  
  → bei weniger als 4 individuen stimmt das nicht mehr.
* p. 112, l19: im fall der hinzunahme des vorhand genannten axioms neumann genügt folgende definition: eine ordnungszahl  
  → im fall der hinzunahme des vorhand genannten axioms neumann genügt folgende definition: eine ordnungszahl
* p. 113, l01: überleitung: die mengenlehre hatten wir betrachtet  
  → überleitung: die mengenlehre . wir betrachten
* p. 113, l16: was dürfte uns gedrängen, gebundene formelvariablen einzuführen.  
  → wir für uns gedrängen, gebundene formelvariablen einzuführen.
* p. 119, l08: ¤ wir wollen zb ableiten ¤  
  → ¤ wir wollen zb ableiten
* p. 120, l05: beweisbar ist dahin präzisieren: wenn eine formel der ersten stufe (mit keine freien  
  → beweisbar ist dahin präzisieren: wenn eine formel der ersten stufe (mit den freien
* p. 125, l10: anzahlen als eigenschaften von prädikate  
  → anzahlen als eigenschaften von prädikate
