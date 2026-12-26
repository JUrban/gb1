# Page 55: Huntington's axioms for betweenness

S1 (r01) Topic: the axiom system of Huntington for the relation "between". Follows the announcement on p. 54. *holds*

S2 (r03) Zw(a,b,c) is to be read "b [liegt?] zwischen a und c": the middle argument is the point between. *holds*; the verb is unread (r03.2, open). The struck (A) of r02 is a false start of the label.

S3 (r04) (A) Zw(a,b,c) → Zw(c,b,a). Symmetry. *holds*

S4 (r05-06) (B) If a, b, c are distinct, one of the six betweenness statements holds. The six orders occur once each. *holds*

S5 (r07-08) (C) If a, b, c are distinct, Zw(a,b,c) → ¬Zw(a,c,b). *holds*

S6 (r09) (D) Zw(a,b,c) → a, b, c distinct. *holds*

S7 (r10-11) (9) If a, b, c, d are distinct, Zw(a,b,c) → Zw(a,b,d) ∨ Zw(d,b,c). The point b separates a from c, so any fourth point d lies on the other side of b from a or from c. *holds*. A loop in the ink exchanges the neighbours "c≠d" and "a≠c" (r10.2): conditions on a, b, c first, those on d after them.

S8 (r12-15) Equality axioms: a=a; a=b → (a=c → b=c); replacement in the first and in the second place of Zw. *holds*. Reconstruction: symmetry of = from the second axiom with c:=a and the first; transitivity from symmetry and the second; replacement in the third place from the first place by (A) used twice. So nothing is missing.

S9 (r16-26) "Vereinfachungen". With (A) and the equality axioms the primed system is equivalent to the first one. The page only lists the formulas; the proof is my reconstruction. *holds*
 * (B') keeps one of each pair Zw(x,y,z), Zw(z,y,x). (B) ↔ (B') by (A).
 * (C') is (C) without the hypothesis. From (C) and (D): Zw(a,b,c) gives distinctness by (D), then (C). Conversely (C) is weaker than (C').
 * (D') ¬Zw(a,b,a). From (D) with c:=a: it would give a≠a. Conversely (D) from (A), (C'), (D'): a=c would turn Zw(a,b,c) into Zw(a,b,a), against (D'). (C') with c:=b is Zw(a,b,b) → ¬Zw(a,b,b), hence ¬Zw(a,b,b), hence b≠c; and by (A) ¬Zw(b,b,a), hence a≠b.
 * (9') keeps only a≠d, b≠d, c≠d. (9) → (9') by (D), since Zw(a,b,c) gives the other three; (9') → (9) trivially.
 * Check by machine (check_math.py): over all 2^18 relations on three points that satisfy (A), (B)↔(B') and (C)&(D) ↔ (C')&(D') hold without exception; on four points, for all relations with (A) and (D), (9)↔(9').

S10 (r20, r21, r23) no text of their own: the prime of (C'), the barred term of (C'), the bar of (D').
