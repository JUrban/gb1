# The transcriber's doubtful words: what the recogniser sees in the ink

The expert transcription marks words with a question mark; 27 of them stand on a line of their own that could be located (`annotations/examine/lines.tsv`).  For each of them the table gives the optical evidence at the place of the word: the share of the transcribed word among all candidate words without any language model (*support*) and its *rank*, the optically best candidates, and what the recogniser reads at that place when it reads the line on its own.  The model that produced these numbers was not trained on these lines.

This is evidence, not a ruling: the recogniser is right about three words in four, it knows only words it has seen, and the stretch of ink it assigns to a word can be off.  *supported* = the transcribed word is the best or second-best candidate with support ≥ 0.2; *plausible* = among the ten best, or read by the recogniser on its own; *not supported* = neither.

Summary: supported 18, not supported 7, plausible 2.

| page, line | transcribed | judgement | support | rank | optically best candidates | free reading at that place |
|---|---|---|---|---|---|---|
| p. 2, l07 | müsse? | supported | 0.475 | 2 | müssen 0.52, müsse 0.48, masse 0.01, missen 0.00, muse 0.00 | müsse |
| p. 3, l10 | schülerisch? | supported | 1.000 | 1 | schülerisch 1.00, malerisch 0.00, schlich 0.00, prahlerisch 0.00, fleisch 0.00 | schülerisch |
| p. 11, l09 | wir? | supported | 0.978 | 1 | wir 0.98, wird 0.01, war 0.01, dir 0.00, wahr 0.00 | wir |
| p. 11, l10 | diese? | plausible | 0.111 | 4 | dies 0.53, die 0.16, des 0.14, diese 0.11, de 0.04 | diese |
| p. 12, l21 | Dann? | supported | 0.575 | 1 | dann 0.57, wann 0.40, denn 0.01, wenn 0.01, mann 0.00 | dann |
| p. 16, l10 | lauter? | supported | 0.996 | 1 | lauter 1.00, lauten 0.00, laut 0.00, lautet 0.00, laster 0.00 | lauter |
| p. 32, l06 | den? | plausible | 0.177 | 3 | de 0.51, des 0.20, den 0.18, der 0.08, die 0.01 | den |
| p. 39, l11 | Ebenso? | supported | 1.000 | 1 | ebenso 1.00, eben 0.00, ebene 0.00, geben 0.00, neben 0.00 | ebenso |
| p. 40, l12 | Evidenz? | supported | 1.000 | 1 | evidenz 1.00, evident 0.00, evidente 0.00, heinz 0.00, residenz 0.00 | evidenz |
| p. 40, l13 | Vertauschung? | supported | 1.000 | 1 | vertauschung 1.00, verachtung 0.00, vertauschen 0.00, vertuschen 0.00, vertun 0.00 | vertauschung |
| p. 51, l28 | also? | not supported | 0.000 | 133 | e 0.42, o 0.31, i 0.05, u 0.04, de 0.03 | ¤ |
| p. 54, l11 | entgegen? | supported | 1.000 | 1 | entgegen 1.00, entgehen 0.00, entlegen 0.00, entnehmen 0.00, entree 0.00 | entgegen |
| p. 58, l01 | doch? | supported | 0.621 | 1 | doch 0.62, noch 0.34, koch 0.04, loch 0.01, ach 0.00 | doch |
| p. 58, l03 | und? | supported | 1.000 | 1 | und 1.00, bund 0.00, mund 0.00, sund 0.00, kund 0.00 | und |
| p. 64, l14 | Sprache? | not supported | 0.001 | 3 | sprich 0.60, sprechen 0.40, sprache 0.00, sprühen 0.00, spicken 0.00 | einen sprich kommt |
| p. 64, l15 | Vorläufig? | not supported | 0.000 | 28 | verleger 0.94, vorleser 0.06, vorlage 0.00, verleugnen 0.00, verlegung 0.00 | vorlegen |
| p. 84, l06 | eg? | supported | 1.000 | 1 | eg 1.00, gr 0.00, weg 0.00, e 0.00, egge 0.00 | eg |
| p. 91, l01 | würden? | supported | 0.965 | 1 | würden 0.96, würde 0.02, werden 0.01, bürde 0.00, waren 0.00 | würden |
| p. 91, l07 | da? | not supported | 0.000 | 28 | b 0.65, i 0.31, a 0.01, r 0.01, br 0.01 | ∅ |
| p. 91, l19 | Schritten? | not supported | 0.000 | 219 | seite 0.50, seiten 0.39, see 0.05, sekte 0.03, schemen 0.01 | seiten für¤ |
| p. 101, l08 | weniger? | supported | 0.999 | 1 | weniger 1.00, wenig 0.00, weiter 0.00, weihen 0.00, weichen 0.00 | weniger |
| p. 112, l19 | Vorhand? | supported | 0.682 | 1 | vorhand 0.68, vorhin 0.32, voran 0.00, vorhaben 0.00, vorher 0.00 | vorhand |
| p. 113, l01 | Überleitung? | supported | 1.000 | 1 | überleitung 1.00, ableitung 0.00, herleitung 0.00, leitung 0.00, überlegung 0.00 | überleitung |
| p. 113, l16 | gedrängen? | not supported | 0.001 | 2 | gedränge 1.00, gedrängen 0.00, gedrängt 0.00, gering 0.00, gern 0.00 | wir füll aus gedränge gebundenen |
| p. 119, l08 | wollen? | supported | 1.000 | 1 | wollen 1.00, wallen 0.00, sollen 0.00, holen 0.00, folgen 0.00 | wollen |
| p. 120, l05 | keine? | not supported | 0.003 | 34 | tee 0.23, denen 0.13, wesen 0.05, de 0.04, weinen 0.04 | den |
| p. 125, l10 | Anzahlen? | supported | 1.000 | 1 | anzahlen 1.00, auszahlen 0.00, anzahl 0.00, anzahlung 0.00, zahlen 0.00 | anzahlen |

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
  → in der mathematik dieselbe? bezeichnung für variablenwerte, ¤ für variable funktionen, dabei aber des die der argumente
* p. 54, l11: hier entgegen wir aus der identischen formel umgekehrt die regel als  
  → hier entgegen wir aus der identischen formel umgekehrt die regel als
* p. 58, l01: nun sind wir aber doch nicht mit der formalisierung des schliessens  
  → nun sind wir aber doch nicht mit der formalisierung des schliessens
* p. 58, l03: allgemeine urteil?? vorderglied und das?? allgemeine urteil  
  → allgemeine urteil vorderglied und das allgemeine urteil.
* p. 64, l14: auf diesen punkt noch des näheren zur sprache kommen.  
  → auf diese für noch des einen sprich kommt.
* p. 64, l15: vorläufig wollen wir uns erst mit dem prädikatenkalkül und seiner anwendung  
  → vorlegen wollen wir uns erst mit dem prädikatenkalkül und einer anwendung
* p. 84, l06: identisch ist, wenn ¤ eg eine anzahl ist.  
  → identisch ist, wenn ¤ eg eine anzahl ist.
* p. 91, l01: wir würden nun entsprechend dem fall beim aussagenkalkül einen satz  
  → wir würden nun entsprechend dem fall beim aussagenkalkül können satz
* p. 91, l07: bereiche gelöst, in denen der satz gilt, dass jede beweisbare formel da  
  → lebereiche geest in können der satz gilt, dass jede beweibare formel
* p. 91, l19: bei den schritten für ¤  
  → bei seiten für¤
* p. 101, l08: bei weniger als 4 individuen stimmt das nicht mehr.  
  → bei weniger als 4 individuen stimmt das nicht mehr.
* p. 112, l19: im fall der hinzunahme des vorhand genannten axioms neumann genügt folgende definition: eine ordnungszahl  
  → im fall der hinzunahme des vorhand genannten axioms neumann genügt folgende definition: eine ordnungszahl
* p. 113, l01: überleitung: die mengenlehre hatten wir betrachtet  
  → überleitung die menger pate wir berichtet
* p. 113, l16: was dürfte uns gedrängen, gebundene formelvariablen einzuführen.  
  → wir füll aus gedränge, gebundenen formelvariablen einzuführen.
* p. 119, l08: ¤ wir wollen zb ableiten ¤  
  → ¤ wir wollen zb ableiten ¤
* p. 120, l05: beweisbar ist dahin präzisieren: wenn eine formel der ersten stufe (mit keine freien  
  → beweisbar ist dahin präzisieren: wenn eine formel der ersten stufe (mit den freien
* p. 125, l10: anzahlen als eigenschaften von prädikate  
  → anzahlen als eigenschaften von prädikate
