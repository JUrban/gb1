# The transcriber's doubtful words: what the recogniser sees in the ink

The expert transcription marks words with a question mark; 27 of them could be located on a manuscript line (`annotations/examine/lines.tsv`).  For each the table gives the optical evidence at the place of the word: the share of the transcribed word among all candidate words without any language model (*support*) and its *rank*, the optically best candidates, and what the recogniser reads at that place when it reads the line on its own.  *supported* = best or second-best candidate with support ≥ 0.2; *plausible* = among the ten best, or read by the recogniser on its own; *not supported* = neither.

This is evidence, not a ruling: the recogniser gets about three words in four right, it knows only words it has met, and the stretch of ink it assigns to a word can be off.

## Words on pages the recogniser has never seen (7)

These are independent statements (dev and test pages; split model).  Summary: word unknown to the recogniser 3, not supported 2, supported 1, plausible 1.

| page, line | transcribed | judgement | support | rank | optically best candidates | free reading at that place |
|---|---|---|---|---|---|---|
| p. 64, l14 | Sprache? | not supported | 0.000 | 4 | sprechen 1.00, sprühen 0.00, sprich 0.00, sprache 0.00, sporn 0.00 | einen sprich kommt |
| p. 64, l15 | Vorläufig? | word unknown to the recogniser | 0.000 |  | verleger 0.82, vorleser 0.18, vorlage 0.00, verlegung 0.00, verlor 0.00 | vorlegen weil |
| p. 91, l01 | würden? | supported | 0.851 | 1 | würden 0.85, waren 0.10, werden 0.03, würde 0.02, ware 0.00 | würden |
| p. 91, l07 | da? | not supported | 0.000 | 26 | i 0.71, b 0.21, r 0.05, w 0.01, e 0.01 | ∅ |
| p. 91, l19 | Schritten? | word unknown to the recogniser | 0.000 |  | sekte 0.72, schemen 0.10, see 0.09, speer 0.06, setter 0.01 | scheme |
| p. 113, l01 | Überleitung? | plausible | 0.000 |  | ableitung 1.00, herleitung 0.00, leitung 0.00, überlegung 0.00, leistung 0.00 | überleitung |
| p. 113, l16 | gedrängen? | word unknown to the recogniser | 0.000 |  | gedränge 1.00, gedrängt 0.00, drängen 0.00, gudrun 0.00, gering 0.00 | wir füll aus gedränge gebundenen |

## Words on training pages (20)

The recogniser was trained on these lines with the transcriber's word as the label.  Support for the word is therefore expected and proves nothing; these rows are listed for completeness.  What may be worth a look is a lack of support *despite* that training (1 words: p. 51 also?).  A cleaner test would need a model trained from the start without these lines (about eight GPU hours; not done).

| page, line | transcribed | judgement | support | rank | optically best candidates | free reading at that place |
|---|---|---|---|---|---|---|
| p. 2, l07 | müsse? | supported | 0.981 | 1 | müsse 0.98, müssen 0.01, masse 0.01, muse 0.00, maske 0.00 | müsse |
| p. 3, l10 | schülerisch? | supported | 1.000 | 1 | schülerisch 1.00, malerisch 0.00, prahlerisch 0.00, schlich 0.00, schülerschaft 0.00 | schülerisch |
| p. 11, l09 | wir? | supported | 0.997 | 1 | wir 1.00, wird 0.00, dir 0.00, war 0.00, ward 0.00 | wir |
| p. 11, l10 | diese? | supported | 0.927 | 1 | diese 0.93, dies 0.05, diesen 0.01, dieser 0.00, die 0.00 | diese |
| p. 12, l21 | Dann? | supported | 0.962 | 1 | dann 0.96, wann 0.04, mann 0.00, denn 0.00, kann 0.00 | dann |
| p. 16, l10 | lauter? | supported | 1.000 | 1 | lauter 1.00, lauten 0.00, laster 0.00, lautet 0.00, läutern 0.00 | lauter |
| p. 32, l06 | den? | supported | 0.536 | 1 | den 0.54, de 0.38, des 0.08, der 0.01, eden 0.00 | den |
| p. 39, l11 | Ebenso? | supported | 1.000 | 1 | ebenso 1.00, eben 0.00, ebene 0.00, geben 0.00, neben 0.00 | ebenso |
| p. 40, l12 | Evidenz? | supported | 1.000 | 1 | evidenz 1.00, evident 0.00, evidente 0.00, residenz 0.00, eden 0.00 | evidenz |
| p. 40, l13 | Vertauschung? | supported | 1.000 | 1 | vertauschung 1.00, verachtung 0.00, vertauschen 0.00, vertuschen 0.00, überraschung 0.00 | vertauschung |
| p. 51, l28 | also? | not supported | 0.004 | 21 | a 0.49, o 0.07, e 0.06, all 0.06, an 0.06 | ∅ |
| p. 54, l11 | entgegen? | supported | 1.000 | 1 | entgegen 1.00, entgehen 0.00, entlegen 0.00, entnehmen 0.00, engeren 0.00 | entgegen |
| p. 58, l01 | doch? | supported | 0.996 | 1 | doch 1.00, noch 0.00, koch 0.00, docht 0.00, dach 0.00 | doch |
| p. 58, l03 | und? | supported | 1.000 | 1 | und 1.00, bund 0.00, mund 0.00, kund 0.00, sund 0.00 | und |
| p. 84, l06 | eg? | supported | 1.000 | 1 | eg 1.00, e 0.00, gr 0.00, weg 0.00, eger 0.00 | eg |
| p. 101, l08 | weniger? | supported | 1.000 | 1 | weniger 1.00, wenig 0.00, einige 0.00, peiniger 0.00, weigern 0.00 | weniger |
| p. 112, l19 | Vorhand? | supported | 1.000 | 1 | vorhand 1.00, vorhin 0.00, voran 0.00, vorwand 0.00, vorher 0.00 | vorhand |
| p. 119, l08 | wollen? | supported | 1.000 | 1 | wollen 1.00, wallen 0.00, sollen 0.00, wien 0.00, holen 0.00 | wollen |
| p. 120, l05 | keine? | plausible | 0.015 | 15 | denen 0.30, henne 0.11, eine 0.05, tee 0.05, wesen 0.05 | keine |
| p. 125, l10 | Anzahlen? | supported | 1.000 | 1 | anzahlen 1.00, auszahlen 0.00, zahlen 0.00, anzahlung 0.00, anzahl 0.00 | anzahlen |

Lines in full (transcription / free reading):

* p. 2, l07: kalküls müsse das logische schliessen sehr abkürzen und beschleunigen  
  → kalküls müsse das logische schliessen sehr abkürzen und beschleunigen
* p. 3, l10: mathematischen logik tatsächlich etwa schülerisch waren. man  
  → mathematischen logik tatsächlich etwa schülerisch waren. man
* p. 11, l09: dann ¤ jedenfalls „wahr“, wenn wir die wahrheitswerte eintragen.  
  → dann ¤ jedenfalls „wahr“, wenn wir die wahrheitswerte eintragen.
* p. 11, l10: wenn umgekehrt diese der fall ist, dann ist jedenfalls, sooft ¤ wahr sind,  
  → wenn umgekehrt diese der fall ist, dann ist jedenfalls, sooft ¤ wahr sind ,
* p. 12, l21: dann auch umgekehrt jede identische formel ein schlussprinzip darstellen.  
  → dann auch umgekehrt jede identische formel ein schlussprinzip darstellen.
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
  → in der mathematik dieselbe bezeichnung für variablenwerte, für variable funktionen, dabei aber ist die an der argumente
* p. 54, l11: hier entgegen wir aus der identischen formel umgekehrt die regel als  
  → hier entgegen wir aus der identischen formel umgekehrt die regel als
* p. 58, l01: nun sind wir aber doch nicht mit der formalisierung des schliessens  
  → nun sind wir aber doch nicht mit der formalisierung des schliessens
* p. 58, l03: allgemeine urteil?? vorderglied und das?? allgemeine urteil  
  → allgemeine urteil? vorderglied und das? allgemeine urteil
* p. 64, l14: auf diesen punkt noch des näheren zur sprache kommen.  
  → auf diese wir noch des einen sprich kommt.
* p. 64, l15: vorläufig wollen wir uns erst mit dem prädikatenkalkül und seiner anwendung  
  → vorlegen weil wir uns erst mit dem prädikatenkalkül und seiner anwendung
* p. 84, l06: identisch ist, wenn ¤ eg eine anzahl ist.  
  → identisch ist, wenn ¤ eg eine anzahl ist.
* p. 91, l01: wir würden nun entsprechend dem fall beim aussagenkalkül einen satz  
  → wir würden nun entsprechend dem fall beim aussagenkalkül können satz
* p. 91, l07: bereiche gelöst, in denen der satz gilt, dass jede beweisbare formel da  
  → libereiche geleistet, in können der satz gilt, dass jede beweib formel
* p. 91, l19: bei den schritten für ¤  
  → bei scheme ¤
* p. 101, l08: bei weniger als 4 individuen stimmt das nicht mehr.  
  → bei weniger als 4 individuen stimmt das nicht mehr.
* p. 112, l19: im fall der hinzunahme des vorhand genannten axioms neumann genügt folgende definition: eine ordnungszahl  
  → im fall der hinzunahme des vorhand genannten axioms neumann genügt folgende definition: eine ordnungszahl
* p. 113, l01: überleitung: die mengenlehre hatten wir betrachtet  
  → überleitung: die menge t wir betritt
* p. 113, l16: was dürfte uns gedrängen, gebundene formelvariablen einzuführen.  
  → wir füll aus gedränge, gebundenen formelvariablen einzuführen.
* p. 119, l08: ¤ wir wollen zb ableiten ¤  
  → ¤ wir wollen zb ableiten ¤
* p. 120, l05: beweisbar ist dahin präzisieren: wenn eine formel der ersten stufe (mit keine freien  
  → beweisbar ist dahin präzisieren: wenn eine formel der ersten stufe (mit keine freien
* p. 125, l10: anzahlen als eigenschaften von prädikate  
  → anzahlen als eigenschaften von prädikate
