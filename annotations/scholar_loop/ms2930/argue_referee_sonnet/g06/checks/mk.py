rows = """S1|yes|the sentences on the page; least set respecting the axioms|yes|yes
S2|yes|chain of a0->a_(k+l) and a_(k+l)->a_k|yes|yes
S3|yes|striking; a_(k+1)->a_k cannot be struck (K04)|yes|yes
S4|yes|set {0} respects all a_(k+1)->a_k|yes|yes
S5|yes|one-premise axioms, so closure of K is the union over its elements; abundance relative to closed system|yes|-
S6|yes|set {1..k-1,k+1} violates only that sentence (with S5)|yes|-
S7|yes|set {0..m0} would respect A|yes|-
S8|yes|S5, S6, S7 and the chain|yes|in part
S9|yes|induction on k; separating sets|yes|yes
S10|yes|set {0,..,4}|yes|yes
S11|yes|density: x<z<y gives a chain|yes|yes
S12|yes|derivations stay below z (and, for z->y, above z); one-premise sentences|yes|-
S13|yes|asserted on the page; reader did not check (true: J06)|yes|yes
S14|not decided|reading of r09-r14 (shorthand)|yes|yes
S15|yes|p37 r17; finiteness; striking out ends|no: also needs that the inabundant sentences generate the system and that striking starts from them (J11); closable|in part
S16|yes|S8 or S12|yes|-
S17|yes|shape of T's derivations|yes|-
S18|yes|{x_n,x_(n+1),..} respects T|yes|-
S19|yes|{z,x_N,x_(N+1),..} would respect A; soundness|yes|-
S20|yes|S17, S18, S19|yes|-
S21|yes|model {x_(n+1),..,z} and the violated sentences being crossing (K10, K08)|yes|-
"""
open('steps.tsv','w').write(''.join('\t'.join(r.split('|'))+'\n' for r in rows.strip().split('\n')))
ref = ['stands, with a gap','85','S15','in part','2','11',
 'Both main results hold (no inabundant independent system on p38; a countable system T with no independent axiom system at all), with one side step (finite case) resting on a reason that does not give inabundance, closable in two lines.','yes']
open('referee.tsv','w').write('\t'.join(ref)+'\n')
