# Your item

kind: compute
from: section (c), number 10 of the results reader's list of what is still open
units in your folder: n07 (pages 43, 44, 45, 46, 47); n08 (pages 50, 51, 52, 53)
pages the item names that are in your folder: 45, 46, 47, 51, 52
pages it names that are not in your folder (held back, or in a unit that was not copied): 68

## The item, as the results reader wrote it

10. Unit n07, pages 45, 46, 47, 51, 68, 52: the results R093, R094, R095, R096, R097 stand in the table as *stated, tested only* or *stated, not checked*. For each of them: carry out the proof, every step computed or derived; or show that it fails as stated; or say that it is an axiom, a definition or a convention and that there is nothing to prove. Beside the files of the brief hand in `lines.tsv`, tab-separated, one line for each of these results: its number, then one of `proved`, `proved by hand`, `refuted`, `nothing to prove`, `not reached`, then one sentence.

## The lines it cites

### results.tsv (id, unit, pages, title, statement, statement for the checker, status, ledger lines, note)

    R093	n07	045-046	Meaning of the signs	&, or, ->, free variables, all, there is, fixed domain	-	stated, tested only	n07:L09,L10,L11,L12,L13,L14,L16,L18,L19,L20	Definitions
    R094	n07	046	Transitivity of < with free and bound variables	(x)(y)(z)(x<y & y<z -> x<z)	-	stated, tested only	n07:L15,L17	Numbers on an initial segment; proved on page 7
    R095	n07, n08, n12	046-047, 051, 068	The number axioms in signs	(x)(Ey)Seq(x,y); (Ex)(y)~Seq(y,x); induction with a free predicate variable	-	stated, tested only	n07:L21,L22,L23,L24,L26; n08:L24; n12:L26	The rest is an exercise. No finite model with the uniqueness clauses and injectivity (X13)
    R096	n07, n08	047, 052	Same extension, one-ness, two-ness	(x)(P(x)<->Q(x)); exactly one thing has P; two-ness as exercise	(ex x. P(x)) & (all x. all y. (P(x) & P(y) -> x = y)) <-> (ex x. all y. (P(y) <-> y = x))	stated, tested only	n07:L25,L27,L28,L29; n08:L26,L27	Same rows read by both units, same results (X12)
    R097	n07	047 (struck)	Descriptions	eps_x A(x) denotes a thing if exactly one thing has A	-	stated, tested only	n07:L30,L31,L32,L33,L34	Struck; taken up on pages 53 and 113

