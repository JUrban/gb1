# Page 67: further derived rules of the predicate calculus

S1 (r01-r03) Schema for the all-sign: in place of the antecedent A there may be several antecedents. From A1 -> (A2 -> B(a)) infer A1 -> (A2 -> (x)B(x)). holds. Reconstruction (page 58 does the same): importation, schema with A1 & A2, exportation. As typed ('statt a', the variable): conflict; the ink has the Fraktur A.
S2 (r03-r06) There need be no antecedent at all: from B(a) infer (x)B(x), if a occurs only at the argument place and x does not occur in B(a). holds. Reconstruction (page 59): let T be A v not-A with a formula variable A without argument; T -> B(a) by adding an antecedent; a is not in T; T -> (x)B(x); T is identical, so (x)B(x).
S3 (r07) The same with b, y. holds by page 66.
S4 (r08-r10) Dropping all-signs: from (x)A(x), or (y)A(y), infer A(a), without special condition. holds. Proof in the text: substitute in (x)A(x) -> A(a), then the inference schema.
S5 (r11-r12) From A(a) infer (Ex)A(x), if x does not occur in A(a); no assumption about the occurrence of a. holds. Reconstruction: substitute in A(a) -> (Ex)A(x), inference schema. The marked places need not be all places of a: from a = a one gets (Ex)(x = a).
S6 (r13-r14) From B -> A(a) infer B -> (Ex)A(x): chain inference with A(a) -> (Ex)A(x). Only condition again: x not in A(a). holds.
S7 (r15-r17) From A(a) -> B to (Ex)A(x) -> B only under the sharper condition. holds: this is the schema itself, so a must not occur in B nor elsewhere in A(a).
S8 (r18-r20) Example: from A(a) -> A(a) we can take A(a) -> (Ex)A(x) and (x)A(x) -> A(a), but not (Ex)A(x) -> A(a) or A(a) -> (x)A(x). holds. The words 'aus A(a) -> A(a) können wir entnehmen' are untranscribed; read from the ink.
   Reconstruction. First: S6 with B := A(a). Second: the dual of S6: from A(a) -> B infer (x)A(x) -> B by the chain (x)A(x) -> A(a) -> B; no condition on a. Third and fourth: the schemata would be used on a premise in which a stands on both sides. They are not derivable: in a domain {1,2} with A true for 1 only, the third fails for a = 2 and the fourth for a = 1; derivable formulas hold in every finite domain (pages 83-84).
   The slanting strokes through the last two formulas mark them as not allowed; they are not deletions.
