Second-order logic: definitions of concepts by quantifying over predicates X, Y, Z (plain capitals).
r07-r11: "F(Y): Y is a function" is explained: every x has a y with Y(x,y), and Y(x,y) & Y(x,z) -> y = z.
r07.1 is the abbreviation F(Y), reused in r14; r11.1 is (EY)[(x)(Ey)Y(x,y) & (x)(y)(z)(Y(x,y) & Y(x,z) -> y = z)]: well formed.
r14-r16: existence of the sum function x + y in number theory: for each x there is Y with
F(Y), value at 0 equal x, and successor arguments go to successor values:
(x)(EY)[F(Y) & (z)(Y(0,z) -> z = x) & (y)(z)(u)(v)(Y(y,u) & Y(z,v) & Sq(y,z) -> Sq(u,v))].
r14.1 leaves the square bracket open rightly; r16.1 closes with "))]"? Count: Sq(u,v) closes itself, then ) for (Y.., then ].
r20-r22: the domain is countably infinite: Y one-to-one ("Umk. eind."), total, there is an x without predecessor,
such that every Z holding of x and hereditary along Y holds of all w.
r20 is the piece to be inserted after "(EY)(" in r21, which explains the "&" following that bracket.
r21.1 needs: not Y(y,x), bar over the whole atom, order (y,x); braces { closing in r22; Z(x) &.
