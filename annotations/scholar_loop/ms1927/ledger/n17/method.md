# Method

Pages 86-90 contain few single formulas and one long argument about proofs. So I wrote the calculus itself (`checks/engine.py`): terms, substitution, proof trees, the three steps, the version with Z, and the replacement of inductions. `run_all.py` (about half a minute) applies it to random proofs and to small examples made for one claim each. Plain logic goes through `tools/logic.py`.

What the calculation added: page 88 r08 cannot speak of numbers, because a formula variable would remain; the ink then showed another word (new change). It confirms "eventuell" at 88 r16 and one letter for the induction formula on 89 and 90. It allows, without forcing, "letzten" at 89 r21.

Limits. Random proofs are evidence, not proof. They use nine propositional schemas of my choice, and equality axioms taken from page 115. The inductions in the sample have inductive steps that are easy to prove; the sample tests the rebuilding of the tree, not hard inductions. Induction together with Z, and induction together with recursion, were not run. Formalisations corrected once: L01, L33, L49 (see notes). In L40 the first run failed through my own oversight: a number term whose variable had disappeared had no value yet.

Not checkable: two drawings (87 r20, 88 r04.13) and the announced removal of the quantifiers (90 r06). The first reader's changes of words with no logical weight were not looked at again.

For the next reader: compute the round of pages 91-92 with this engine, counting new terms above the obstacle; find a sample of "letzte" for 89 r21 and of "bezeichnen" for 89 r25.

Folder: no `NOTE.md`, no `asked/`. TASK.md is otherwise in order. In page 90 four words stand outside the cancelled text though they lie inside the large cross; the first reader has them.
