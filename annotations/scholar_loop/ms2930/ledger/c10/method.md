# Method

Checked by program: all assertions on the two infinite systems of sentences (derivability is a closure computation, so exact for each
finite part; models give the refutations), and all assertions on the schemata. Derivations were built from typed terms
and checked line by line with the instance and detachment tests of `tools/logic.py`; underivability by the five-valued table
of p. 41. `checks/run_all.py` prints 60 lines; `checks/make_ledger.py` writes `ledger.tsv` from them (L49, L62, L63 have nothing to compute).

Not checked: the infinite statements as such. The programs reach denominator 64 and indices 20 to 200; the general arguments in
`proofs.md` are mine, by hand. The absence of an independent system of one-premise sentences is argued only.

Every repair had been proposed before (`first/`, `asked/`); I had read those proposals before I looked at the ink, so my looks are not independent of them. New is
which ones the calculation requires and which it only allows.

The checker: `logic.py` has no proof checker and no Hertz sentences; both are in `checks/`. `from_tex` returns nothing for p. 40 r25
because of the surplus bracket. L01 and L32 use arrowheads that I counted by eye.

Group I 4) on p. 22 stands in two readings. I used the one in the machine row, the usual chain formula. The transcribed one is a valid formula, but
a different one; whether p. 41 r02 could be proved with it I did not decide. A next reader should compute that, and look at that row in the ink.

Also worth computing: which of groups I to III are independent with the schemata in place of the formulas.

Folder: nothing missing. The brief asks for no repeated doubts, so p. 40 r25 (single C) is in the ledger only.
