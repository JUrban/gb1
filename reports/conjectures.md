# Alternative wordings of single lines, weighed by the recogniser

Where the hand alignment, the translation review or the recogniser itself suggested that a line reads differently from the expert transcription, the candidates were written down (`annotations/examine/conjectures.tsv`) together with a control wording, and the recogniser was asked how well each wording fits the ink of the line: the CTC log-likelihood of the whole line, in nats, relative to the best candidate (`src/htr/compare.py`).

A difference of a few nats means nothing; tens of nats are a clear statement **about what the recogniser sees in this line image** — which is evidence, not proof: it shares the recogniser's blind spots (words it has never seen, misplaced line boundaries).  The transcription is not changed.

## Lines on pages the recogniser has never seen (5)

### p. 25, line 6

Raw reading without lexicon: `das diese stve formeln tiat sächli aber nicht die negation charakterisen geht dau hefer, dass`  
(model `models/b5_bank2/best.pt`; page held out)

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | dass diese Formeln tatsächlich aber nicht die Negation charakterisieren, geht daraus hervor, dass | conjecture (word order, Negation) |
| -246.5 | dass diese Formeln aber tatsächlich die Negation nicht charakterisieren, geht daraus hervor, dass | control (transcribed order, Negation) |
| -317.1 | dass diese Formeln aber tatsächlich die Logik nicht charakterisieren, geht daraus hervor, dass | transcription |

### p. 30, line 1

Raw reading without lexicon: `hier über tatt der werte von 0 b ji die dreit werte 0`  
(model `models/b5_bank2/best.pt`; page held out)

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | hier würden statt der Werte von 0 bis 1 die drei Werte ¤ | conjecture (von) |
| -38.9 | hier würden statt der Werte 0 bis 1 die drei Werte ¤ | transcription |
| -45.8 | hier würden statt der Werte für 0 bis 1 die drei Werte ¤ | control (für) |

### p. 89, line 7

Raw reading without lexicon: `einer logischen funktion von zwei argumenten entspricht eine minge von paaren`  
(model `models/b5_bank2/best.pt`; page held out)

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | einer logischen Funktion von zwei Argumenten entspricht eine Menge von Paaren | machine reading |
| -3.3 | einer logischen Funktion von zwei Argumente entspricht eine Menge von Paaren | transcription |

### p. 91, line 13

Raw reading without lexicon: `variablen des schemas für ¤odr ¤ arendent werde.`  
(model `models/b5_bank2/best.pt`; page held out)

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | Variable des Schemas für ¤ oder ¤ verwendet wird. | control |
| -37.5 | Allvariable des Schemas für ¤ oder ¤ verwendet wird. | transcription |
| -54.1 | als Variable des Schemas für ¤ oder ¤ verwendet wird. | conjecture |

### p. 118, line 7

Raw reading without lexicon: `wir heaet die formeln.`  
(model `models/b5_bank2/best.pt`; page held out)

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | wir haben die Formel | conjecture (order) |
| -54.8 | haben die Formel | control |
| -90.7 | haben wir die Formel | transcription |

## Lines the recogniser was trained on (4): no independent test

These lines are on training pages.  The recogniser has learnt them with the transcription as the label (also the model fine-tuned without them: it starts from weights that have seen them), so that the transcription comes out best is expected and says nothing about the conjecture.  The numbers are given only so that nobody repeats the run in the belief that it is a test.

### p. 9, line 16

Raw reading without lexicon: `entscheidung über die übereinstmung zweier`  
(model `models/b6_all/last.pt`; SEEN by the model this one was initialised from (the likelihoods favour the training label))

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | Entscheidung über die Übereinstimmung zweier | transcription |
| -276.6 | Ausgezeichnete konjunktive Normalform. Entscheidung über die Übereinstimmung zweier | conjecture (three more outlines at the start) |
| -293.2 | Ausgezeichnete disjunktive Normalform. Entscheidung über die Übereinstimmung zweier | control (wrong adjective) |

### p. 29, line 5

Raw reading without lexicon: `wertung ¤`  
(model `models/b6_all/last.pt`; SEEN by the model this one was initialised from (the likelihoods favour the training label))

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | Wertung ¤ | transcription |
| -105.5 | für eine Wertung ¤ | control |
| -121.4 | durch eine Wertung ¤ | conjecture |

### p. 60, line 22

Raw reading without lexicon: `allzeichens eines eins`  
(model `models/b6_all/last.pt`; SEEN by the model this one was initialised from (the likelihoods favour the training label))

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | Allzeichens eines eins | transcription |
| -21.4 | Allzeichens eines Seins- | conjecture |
| -119.1 | Allzeichens eines Allzeichens | control |

### p. 101, line 8

Raw reading without lexicon: `bei wenige ales 4 individuen simwmt das nicht mehr.`  
(model `models/b6_all/last.pt`; SEEN by the model this one was initialised from (the likelihoods favour the training label))

| Δ log-likelihood | wording | |
|---|---|---|
| +0.0 | Bei weniger als 4 Individuen stimmt das nicht mehr. | transcription |
| -35.4 | Bei Bereich als 4 Individuen stimmt das nicht mehr. | conjecture (outline of Bereich) |
| -43.9 | Bei mehr als 4 Individuen stimmt das nicht mehr. | control |
