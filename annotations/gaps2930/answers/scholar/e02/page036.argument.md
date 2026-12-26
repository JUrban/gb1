The page shows how derived premises ("Obersaetze") are eliminated from a chain-inference proof.
Notation: "a b -> r" means from a and b together follows r; letters a,b,c,d are the starting sentences.
Given initial implications: ab->r, bcd->s, cd->t, rs->u, st->v, uv->w.
Derived top-premises such as rst->w are to be avoided; the goal is abcd->w.
The rearranged proof derives every intermediate letter from the full premise set abcd:
abcd->a, abcd->b, ab->r gives abcd->r; abcd->b, abcd->c, abcd->d with bcd->s gives abcd->s;
abcd->c, abcd->d with cd->t gives abcd->t; then rs->u gives abcd->u; st->v gives abcd->v; uv->w gives abcd->w.
r26.1: cd->t is the given implication for t (r08, r34 the same). r26.2: abcd->d is the trivial
implication completing abcd->a,b,c,d. r32.1: again abcd->d after abcd->c (r31), needed for cd->t (r34) giving abcd->t (r36).
Expected: d on the right in both abcd-rows, t on the right in cd->t.
