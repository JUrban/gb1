# The English compared with the German by a second reader

A second reader (`claude-opus-5-6`, text only, 70,548 tokens) had 20 of the translated pages (3,789 English words) with the German beside them and one task: to name every place where the English does not say what the German words say (brief `config/translate_review.md`; packet and scoring `scripts/ms1927/english.py review-packet`, `review-score`).  In 10 of the pages one fault had been planted by program, to see what such a reader finds: a term exchanged for its opposite or its neighbour (5), a word put in (2), four words taken out (2), a `not` taken out (1).

| | |
|---|---|
| planted faults found | 10 of 10 |
| findings of its own | 3 on 2 pages (0.79 per 1,000 English words) |
| of them: the meaning changes, by the reviewer | 0 |
| of them: at certainty 80 or more | 0 |

The findings are listed, not applied: they are one reader's word against one reader's.  A reviewer of this kind finds a lost negation, an exchanged term, four missing words and one added word; what it does not find is not known, and a wrong choice between two senses of a word is not among the planted faults.

| page | English as it stands | German | kind | meaning changes | certainty | the reviewer's English |
|---|---|---|---|---|---|---|
| [e004](earlier_pages/en/p004.md) | problems, and also to lead them | Problemen anzuregen, und sie auch | left out | no | 30 | to stimulate problems, and also to lead them |
| [e004](earlier_pages/en/p004.md) | his relation to axiomatics | seine Beziehung zur Axiomatik | wrong sense | no | 25 | its relation to axiomatics |
| [e009](earlier_pages/en/p009.md) | which we call magnitudes, and a connective. | die wir Größen nennen, und eine Verknüpfung. | wrong term | no | 35 | which we call magnitudes, and a combination. |
