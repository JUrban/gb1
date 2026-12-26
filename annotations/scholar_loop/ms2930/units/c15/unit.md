# Pages 59-62: the first rules and derivations of the predicate calculus

**In short.** After introducing the all-sign on 58, Bernays gives the derived rule of generalisation, justifies renaming of bound variables, adds the formula and schema of the existence-sign with a counterexample showing that the condition on the variable is needed, derives two syllogisms and the interchange of two all-signs, and shows that the schemata do not depend on the letters a and x. All proofs are correct; three slips of the pen are noted below.

## Defined or laid down
* Renaming of bound variables (59 r04-r05), named and motivated, not formulated. "Expression" as against "formula": 𝔄(x) alone is only an expression (59 r22-r24); free occurrence and scope are named (60 r20-r23).
* Existence-sign (60 r06-r09): formula A(a)→(Ex)A(x); schema 𝔅(a)→𝔄 / (Ex)𝔅(x)→𝔄, a only at the indicated argument place.

## Why bound variables, and why they are renamed (59, 60 r01-r05)
Double sums are the model: when Σ_n φ(n,1)+…+Σ_n φ(n,100) is contracted, the second index must be a new letter. Σ_nΣ_n (n+2n)^n and (x)(x)(𝔄(x)∨𝔅(x,x)) are ambiguous. Quantification is really a statement about 𝔄; but an operator Π(𝔄) fails twice: it could not be applied to a predicate for which there is no symbol, and "it would in general be ambiguous", because with several subjects one does not see which is meant: (x)(a<x) and (x)(x<a). The words "im allgemeinen" stand under the line and were not in the text so far; they make the passage on 59 join the first sentence of 60.

## Proofs
**A. Generalisation, 𝔄(a) / (x)𝔄(x)** (59 r02-r03). The text says: put A∨Ā in front, drop it afterwards. Steps reconstructed:
1. 𝔄(a). 2. A∨Ā→𝔄(a). 3. A∨Ā→(x)𝔄(x) by the schema of 58. 4. (x)𝔄(x), since A∨Ā is identical.

**B. The condition on a is necessary** (60 r09-r19).
1. a=b→b=a, provable from the equality axioms (r10). 2. (Ex)(x=b)→b=a, by the schema *against* its condition (r12). 3. (Ex)(x=0)→0=1, substitution (r15). 4. a=0→(Ex)(x=0) (r17). 5. 0=0→(Ex)(x=0) (r18). 6. 0=0; so (Ex)(x=0) (r19). 7. 0=1 (r18 left).

**C. Barbara as a derivation** (61 r03-r09). 1. (x)(𝔄(x)→𝔅(x)). 2. (x)(𝔅(x)→ℭ(x)). 3. 𝔄(a)→𝔅(a). 4. 𝔅(a)→ℭ(a). 5. 𝔄(a)→ℭ(a), chain. 6. (x)(𝔄(x)→ℭ(x)), by A.

**D. Darii as a derivation** (61 r10-r17). 1. (x)(𝔄(x)→𝔅(x)). 2. (Ex)(𝔄(x)&ℭ(x)). 3. 𝔄(a)→𝔅(a). 4. 𝔄(a)&ℭ(a)→𝔅(a)&ℭ(a). 5. 𝔅(a)&ℭ(a)→(Ex)(𝔅(x)&ℭ(x)). 6. chain. 7. (Ex)(𝔄(x)&ℭ(x))→(Ex)(𝔅(x)&ℭ(x)), schema. 8. (Ex)(𝔅(x)&ℭ(x)).

**E. The corresponding formulas are provable** (61 r19-r21): stated without proof. My proofs are in page061/argument.md S12: the same steps with the premises carried as antecedents, whose lack of a is what the schemata need.

**F. (x)(y)A(x,y)→(y)(x)A(x,y)** (62 r02-r12), all steps in the text. With P for the left side:
1. P→(y)A(a,y). 2. (y)A(a,y)→A(a,b). 3. P→A(a,b). 4. P→(x)A(x,b). 5. P→(x)A(x,a). 6. P→(y)A(y,a). 7. P→(x)(y)A(y,x). 8. renaming x to z, y to x, z to y: P→(y)(x)A(x,y).
Steps 5, 6 and 8 are only there because the schema is stated for a and x alone. This is the occasion for G.

**G. The schema holds for any free and bound variable** (66 middle, then 62 r13-r20). Given 𝔄→𝔅(b), b nowhere else, y not in it:
1. new c for a, then a for b: 𝔄*→𝔅*(a) (66). 2. x exchanged with y inside: 𝔅**(a) (66). 3. 𝔄*→(x)𝔅**(x) (66). 4. a for c again (62 r15). 5. x exchanged with y by renaming: 𝔄→(y)𝔅(y) (62 r15-r17). Likewise for the existence-sign (r20).
Page 62 alone cannot be understood here: c and the stars are explained only on 66, which refers back to 62. That steps 1-3 precede is my reconstruction from that reference.

## Dependence
From earlier: identical formulas and derived rules (53-54), equality (55-57), schema of 58. Later: 63 collects formulas, schemata and substitution rules; 66-67 repeat A and G and say where the condition on a is *not* needed; 69 treats three all-signs like F; 76 uses the interchange as an equivalence; 78 lists the formulas of E, and 97 calls them "barbara" and "darii".

## Source
The calculus is that of Hilbert and Ackermann 1928, ch. III, in substance; the separation of free and bound letters and the care about a and x point to Hilbert and Bernays 1934. I say this from memory, no text was at hand.

## Slips of the writer
* 60 r06 "Allzeichen" for Seinszeichen (already on record).
* 60 r13-r14: 1 for b, 0 for a; the formula in r15 needs 0 for b, 1 for a. As written one gets (Ex)(x=1)→1=0, equally absurd.
* 61 r16: opening bracket before the last x not to be seen.

## Transcription doubted
60 r05 (Ey), not (Ex); 60 r19 inference stroke, not a negation; 60 r22 "Seins-", not "eins"; 62 r18 "Unser Schema", not "usw Schema"; 62 r18 "freien" missing before "Variablen"; 62 r15 "und innerhalb", two words.

## Open
* 59 r04, first word of the remark after the heading (Achtung?): a cutting of "Achtung" would settle it.
* 60 r17, first letter a or c.
* 61 r05, r07: "daraus" is likelier than "da", not certain; more cuttings of "daraus" would help.
* 61 r17: raised sign after "nach" ("wir" by its shape).
