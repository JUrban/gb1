(Note: this page's images were opened in the same step as its text, so this argument was written after a first look at the ink.)
The page reduces the task of finding one formula from which A and B (German) are derivable to finding one from which F (German) and A->(B->A) are derivable.
r05: C, D and two further variables U, V are to be variables that do not occur in F; they must be new so that they can be substituted for freely.
r06 defines G := {(C->(D->C))->(F->V)}->(U->V), with exactly these four variables and F.
r08 describes the substitution leading from G to r09 {(C->(F->C))->(F->C)}->(U->C): D becomes F and V becomes C; U stays.
So r08 must say "F for D, C for V"; an instruction for U must not survive (U is still in r09).
r10-r11: then the German C := C->(D->C) is put for C; r13-r14: German C for V and F for U in G; r15 modus ponens gives U->C.
r16: put G for U, G is provable, hence C, that is C->(D->C), and A->(B->A).
U, V are propositional variables like C, D; the machine rows type them as German letters throughout (r06-r20).
