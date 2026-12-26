"""Writes ledger.tsv and the changes.tsv files; the verdicts are taken from run_all.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all as r
res = r.main()
HR, HC, FP, OP, NC = 'holds as read', 'holds with a change the ink shows', 'fails on the paper', 'open', 'not checkable'
S = '-'
# id: page, place, kind, assertion, claim given to the program, repair, ink, status, earlier, note
T = {
'L01': (82,'r04.5–r05.1','axiom',"With 0 as a sign, axiom 2) of page 5 takes this form.","a' != 0 ; induction |- a = 0 | ex x. a = x'",S,S,HR,S,"first: kept r05.1; the uniqueness half of the old axiom becomes a theorem"),
'L02': (82,'r07.13–r07.15','count',"The sign of inequality was explained on the writer's page 83.","page numbered 83 contains the convention",S,S,HR,S,"page 81 of the folder; r07.10 is a definition; first: kept r07.10"),
'L03': (82,'r08–r10','equivalence',"The axiom of injectivity can be replaced by a function with the formula of r10.","d(a')=a |- a'=b' -> a=b ; ' injective => such a d exists",S,S,HR,S,"first: kept r10.1; the converse checked up to 4 elements"),
'L04': (82,'r08.7','reading',"The axiom replaced by the formula of r10 is the third of page 5.","for axioms 2), 3), 4): does it follow from d(a')=a","r08.7: ¤ → dritte","shown, 95",HC,'required',"first: change; only 3) follows, 2) and 4) have countermodels of up to 3 elements"),
'L05': (82,'r11.6–r11.11','provable',"This formula is derived from the equality axiom.","three instances of a=b -> (Aa -> Ab), a=a, d(a')=a ⊢ a'=b' -> a=b",S,S,HR,S,"first: kept r11.6; the instances are supplied by me"),
'L06': (82,'r13.1','axiom',"This formula is complete induction.","A0 & all a.(Aa -> Aa') -> Ab, for all A, iff every element is reached from 0",S,S,HR,S,"first: kept; no countermodel up to 4 elements"),
'L07': (82,'r16.6–r19.1','axiom',"With non-numbers present the axioms have to be changed to these forms.","Z0; Za -> Za'; Za -> a' != 0; Za -> d(a')=a in numbers plus a non-number",S,S,HR,S,"first: kept r18.6, r19.1; window of 30 numbers; the unrelativised forms fail there"),
'L08': (82,'r20.1','axiom',"Induction is to be restricted to numbers in its conclusion.","A0 & all a.(Aa -> Aa') -> (Zb -> Ab), Z = reached from 0",S,S,HR,S,"first: kept; no countermodel up to 4 elements; the unrestricted form fails"),
'L09': (82,'r20.1','provable',"The premise need not be relativised (not said on the page, my question).","r20 with Za & Aa for Aa |- form with premise all a.(Za & Aa -> Aa')",S,S,HR,S,"confirms the remark in the first reader's S7"),
'L10': (82,'r21.1–r21.5','provable',"With Za & Zb presupposed in the equality axiom the system still serves, so a'=b' -> a=b should hold for numbers.","r16-r20, a=a, Za & Zb -> (a=b -> (Aa -> Ab)) |- Za & Zb -> (a'=b' -> a=b)","drop the premise, or add Za → Zδ(a)","not shown, 95",FP,S,"the page does not state this consequence, it is the counterpart of r11; the ink of r21.5 is clear; page 115 has the premise struck, which mends it (L11)"),
'L11': (82,'r21.5','provable',"With the equality axiom as on page 115, or with d(a) a number, the derivation goes through.","instances written out, propositional consequence",S,S,HR,S,"supports Q15 of lecture.md by calculation"),
'L12': (82,'r22.2–r23.1','axiom',"The two equations define a function.","y0=c, y(n')=b(y(n),n) has exactly one solution on 0..m",S,S,HR,S,"first: kept r22.2, r23.1; uniqueness proved, existence on initial segments only"),
'L13': (82,'r22.5–r24.1','axiom',"The same with a parameter.","y(a,0)=c(a), y(a,n')=b(y(a,n),n,a): sum, product, power",S,S,HR,S,"first: kept; the order of the arguments agrees with r23"),
'L14': (83,'r00–r02','provable',"For a given numeral a value is found uniquely.","computation by recursion, uniqueness by induction",S,S,HR,S,"40 numerals computed"),
'L15': (83,'r01.12, r01.16','reading',"The unread signs are a letter for the numeral and the value of the function at it.","claim L14 with any letter for the numeral","r01.12: ¤ → $\\mathfrak{k}$; r01.16: ¤ → $y(\\mathfrak{k})$","shown, 82",HC,'allowed',"first: change; the calculation does not choose the letter, the ink does (two risers with a cross-stroke, no descender)"),
'L16': (83,'r04–r05','provable',"There is a function with these two properties.","ex y. y0=c & all n. y(n')=b(y(n),n), on initial segments",S,S,HR,S,"first: kept; evidence only: the domain is infinite and the formula has a function quantifier"),
'L17': (83,'r07–r09','step',"The axiom on d is part of a recursion.","schema with c = 0, b(u,n) = n",S,S,HR,S,"first: kept r07.9, r09.1"),
'L18': (83,'r10.8–r10.11','other',"With d one defines d(a,b) and the order.","d(a,0)=a, d(a,b')=dd(a,b); a<b iff d(b,a) != 0",S,S,HR,S,"first: kept; the definition is on page 116; 40x40 values"),
'L19': (83,'r15–r16.3','provable',"Different numbers are comparable.","recursion equations, a' != 0, induction |- a != b -> (a<b | b<a)",S,S,HR,S,"first: kept; full proof along page 116"),
'L20': (83,'r11–r14.1','provable',"Least-number principle.","recursion equations, a' != 0, induction |- Ab -> ex a.(Aa & all c.(c<a -> ~Ac))",S,S,HR,S,"first: kept r12.1, r14.1; induction on a bound as on page 97"),
'L21': (83,'r17.2','provable',"There is at most one least number.","r16 |- Ga & Gb -> a=b (G the formula in braces)",S,S,HR,S,"first: kept"),
'L22': (83,'r18.1','provable',"If something has A there is a least one.","r14 |- (ex b.Ab) -> ex a.Ga",S,S,HR,S,"first: kept"),
'L23': (83,'r20 (struck)','provable',"Under Ab, and under (Eb)Ab, the least number exists uniquely.","r14, r17, r18 |- Ab -> Sol G ; (ex b.Ab) -> Sol G",S,S,HR,S,"struck row, true"),
'L24': (83,'r21–r22 (struck)','step',"From this the description of the least number may be formed.","Sol G without hypothesis",S,'the row is struck, 98',FP,S,"rule 2)) needs Sol outright; it fails for an empty A; struck by the writer and repaired on page 84"),
'L25': (84,'r01–r02 (struck)','step',"The struck beginning: G b -> Ab, hence Ab -> A(kappa).","Gb -> Ab ; ((ex b.Ab) -> G k) |- Ab -> Ak",S,S,HR,S,"struck rows; true if the description may be formed"),
'L26': (84,'r04.1','provable',"The quantifier may be drawn in front.","r14 |- ex a.((ex b.Ab) -> Ga)",S,S,HR,S,"first: kept"),
'L27': (84,'r05 (struck), r06.1','other',"The struck draft and the final formula differ by one bracket.","ex a.((ex b.Ab) -> (Ga & (~(ex b.Ab) -> a=0))) against r06",S,S,HR,S,"the draft is provable but its a is not unique for empty A; the bracket of r06 is needed for r10"),
'L28': (84,'r06.1–r07.14','provable',"Provable by the two cases.","r14 |- r06 under ex b.Ab ; under its negation ; together",S,S,HR,S,"first: kept r06.1, r09.4"),
'L29': (84,'r09–r11.2','step',"Hence Sol of the abbreviated formula.","r06, 83 r17 |- existence and uniqueness for G1a = the formula of r09",S,S,HR,S,"uniqueness is not written here, it is on page 97"),
'L30': (84,'r10.1','reading',"The formula as read: Sol of the least-number formula with hat and index.","exactly one a with Ga, all A on 0..5","r10.1: $(Sol \\hat{\\mathfrak{A}}_A)$ → $(Sol \\mathfrak{K}_A)$","shown, 93",HC,'required',"first: change; the letter with the hat is taken as the letter of 83 r12; it fails for the empty A"),
'L31': (84,'r09.2, r10.1','reading',"Sol of the formula abbreviated in r09.","exactly one a with G1a, all A on 0..5","r09.2: ¤ → $\\mathfrak{K}_A a$","shown, 90",HC,'required',"first: change; a letter different from that of 83 r12 is required, because the two formulas differ for empty A"),
'L32': (84,'r11.10, r14.3','reading',"The description is that of the formula of r09, and kappa satisfies it.","G1(kappa A) for all A on 0..5; the same with G","r11.10: ¤ → $\\varepsilon_a \\mathfrak{K}_A a$; r14.3: ¤ → $\\mathfrak{K}_A(\\kappa_a A a)$","shown, 91",HC,'required',"first: change; with the plain least-number formula it fails for the empty A"),
'L33': (84,'r16.1','step',"Under (Eb)Ab kappa is the least number.","r14 |- (ex b.Ab) -> G k",S,S,HR,S,"first: kept"),
'L34': (84,'r18.1','step',"Choice axiom for kappa.","r16 |- Ab -> A k",S,S,HR,S,"first: kept"),
'L35': (84,'r15.1','reading',"The formula as read, with the least-number letter under a hat.","all a.(Aa <-> Ba) -> G(kappa B)","r15.1: $(a)(A a \\rightleftarrows B a) \\to \\hat{\\mathfrak{A}}_A(\\kappa_a B a)$ → $(a)(A a \\rightleftarrows B a) \\to \\mathfrak{K}_A(\\kappa_a B a)$","shown, 93",HC,'required',"first: change; fails for empty A and B; the repaired formula is L36"),
'L36': (84,'r15.1','step',"For predicates of equal extent kappa B satisfies the formula for A.","G1_B(k_B) |- all a.(Aa <-> Ba) -> G1_A(k_B)",S,S,HC,'required',"formula with the repair of L35; index A, not B: with B the premise would be idle"),
'L37': (84,'r17.1','step',"Then the two values are equal.","r14, r15, uniqueness |- all a.(Aa <-> Ba) -> k_A = k_B",S,S,HR,S,"first: kept"),
'L38': (84,'r19–r20','provable',"Kappa satisfies the conditions on the choice function; axioms 3)) are dispensable for numbers.","both formulas of page 81 with kappa",S,S,HR,S,"only the function for one-place predicates of numbers"),
'L39': (84,'r21–r22','equivalence',"The induction axiom can be replaced by the schema.","rule sound where everything is reached from 0; axiom derived from the rule",S,S,HR,S,"no countermodel up to 4 elements for soundness; derivation L41, L43, L45"),
'L40': (84,'r24.1','equivalence',"It is enough to prove this formula.","(A0 & P) -> Ab iff P -> (A0 -> Ab)",S,S,HR,S,"first: kept"),
'L41': (85,'r01.1','provable',"The formula for 0 follows by the propositional calculus alone.","P -> (A0 -> A0)",S,S,HR,S,S),
'L42': (85,'r02.7–r03.1','provable',"The auxiliary formula.","all a.(Aa -> Aa') -> (Ab -> Ab')",S,S,HR,S,"first: kept"),
'L43': (85,'r02.2','step',"The induction step with the help of that formula.","L42 |- (P -> (A0 -> Ab)) -> (P -> (A0 -> Ab'))",S,S,HR,S,"first: kept"),
'L44': (84,'r24.5','reading',"The unread sign is the name used in 85 r01-r02 for this formula.","schema with that formula: premises and conclusion","r24.5: ¤ → $\\mathfrak{F} b$","shown, 95",HC,'required',"first: change; the calculation requires the same name as on page 85, applied to b; the letter itself is seen in the ink"),
'L45': (85,'r00–r03','provable',"So the schema gives the axiom of induction.","all b.(P -> (A0 -> Ab)) |- 82 r13",S,S,HR,S,S),
'L46': (85,'r05–r06.5','provable',"Induction beginning at 1.","K1, Ka -> Ka' |- a != 0 -> Ka",S,S,HR,S,"first: kept r05.3, r06.5; 1 is 0' by r04"),
'L47': (85,'r07–r08','step',"With the shifted formula the schema gives K(a').","Aa := K(a'); K0', Ka -> Ka' |- A0 & (Aa -> Aa')",S,S,HR,S,"first: kept r07.4, r08.1; the equality sign in r07 is a stipulation"),
'L48': (85,'r09.4','provable',"Proved by complete induction.","0 != 0 -> 0=(d0)' ; d(a')=a |- a' != 0 -> a'=(d(a'))'",S,S,HR,S,"first: kept; the step does not use its hypothesis"),
'L49': (85,'r10.1–r11.1','step',"Two consequences of r09.","r09 |- a != 0 -> (K(da)' -> Ka) ; |- K(da)' -> (a != 0 -> Ka)",S,S,HR,S,"first: kept; r10 is read as the second consequent of r09"),
'L50': (85,'r06.5, r08, r11','step',"Hence the claim of r06.","K(a'), r11 |- a != 0 -> Ka",S,S,HR,S,S),
'L51': (85,'r12–r13.4','provable',"The least-number principle was proved with the help of induction.","see L20",S,S,HR,S,"first: kept r12.7"),
'L52': (85,'r13–r15','provable',"The least-number principle can be the axiom in place of induction, with the formula of r15 added.","least-number principle, r15, a' != 0, recursion equations, order comparable and transitive |- induction","r15: add $a < a'$","not shown, 95",OP,S,"first formalisation, order defined as on page 116: a countermodel exists; r15 alone is not enough; whether he took a<a' for granted (it is among the order facts of page 8) the page does not say; see L53"),
'L53': (85,'r13–r15','provable',"The same with the order facts of page 8.","least-number principle for not-A, r15, a<a' |- 82 r13",S,S,HR,S,"corrected formalisation of L52: a<a' belongs to the order as introduced on page 8; the countermodel without r15 checked on a window"),
'L54': (85,'r17–r18.1','equivalence',"Contraposition of the induction axiom.","82 r13 iff ~Ab -> ~A0 | ex a.(Aa & ~Aa')",S,S,HR,S,"first: kept"),
'L55': (85,'r18.4–r19.1','step',"With not-A for A.","r18[~A/A], ~~ dropped, iff r19",S,S,HR,S,"first: kept"),
'L56': (85,'r20–r22.1','provable',"r19 is provable from the two properties of the function and the predecessor formula.","Ab -> Ae ; e=b' -> ~Ab ; r15 |- r19",S,S,HR,S,"first: kept r21.1, r22.1; no order and no a<a' needed"),
'L57': (85,'r20–r22.1','other',"Each of the three conditions is used.","r19 when one condition is left out, 1-3 elements",S,S,HR,S,"countermodels in all three cases"),
'L58': (85,'r16–r19','equivalence',"The assumption replaces induction.","r19[~A/A] |- 82 r13",S,S,HR,S,"not written on the page"),
'L59': (85,'r16, r22.2–r22.5','other',"The assumption is weaker than the least-number principle and a sharpening of the choice axiom.","least => second line of r21, not conversely ; choice axiom does not give it",S,S,HR,S,"needs b<b'; contradicts the wording of lecture.md, section 7, that this function gives the least number"),
'L60': (85,'r00','count',"The page bears the number 88.","85, 86, 87 on pages 82-84, 90 on page 87","r00: number missing → 88)","shown, 95",HC,'required',"first: change r00.0+; no token to hang it on, so entered with that key"),
'L61': (85,'r14.13','reading',"One must add the formula of r15.","induction without r15","r14.13: schon → muss","shown, 90",HC,'allowed',"first: change; the formula is indispensable, so the verb of necessity fits; the calculation does not exclude another word by itself"),
}
NOT = [
('L62',82,'r14–r15','other',"No predicate for being a number is needed as long as nothing else can be substituted.","-","informal: about the range of substitution"),
('L63',83,'r06','other',"With the formula of r05 the introduction of the schema becomes superfluous.","-","depends on the system with function variables of pages 101-102"),
('L64',82,'r25','other',"The same for several parameters.","-","no formula given; the one-parameter form is L13"),
]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for k in sorted(res):
    p, pl, kd, a, c, rp, ink, stt, er, nt = T[k]
    rows.append([k, str(p), pl, kd, a, c, res[k][0], rp, ink, stt, er, nt + ('; ' if nt != S else ' ') + 'computed: ' + res[k][1]])
for k, p, pl, kd, a, c, nt in NOT: rows.append([k, str(p), pl, kd, a, c, NC, S, S, NC, S, nt])
assert all(len(x) == 12 and not any('\t' in y or '\n' in y or not y for y in x) for x in rows) and set(T) == set(res)
open(f'{R}/ledger.tsv', 'w', encoding='utf8').write(''.join('\t'.join(x) + '\n' for x in rows))
C = {82: [('r08.7','change','dritte',95,'loop above a long falling stroke with crossed foot, as the three cuttings of the inflected ordinal; ending not written','L04')],
83: [('r01.12','change','$\\mathfrak{k}$',80,'two rising strokes with a cross-stroke and a small foot, nothing below the line','L15'),
     ('r01.16','change','$y(\\mathfrak{k})$',85,'y, bracket, the sign of token 12 again, bracket','L15')],
84: [('r09.2','change','$\\mathfrak{K}_A a$',90,'overwritten capital, a beside it, Latin A below; written under a struck sign','L31'),
     ('r10.1','change','$(Sol \\mathfrak{K}_A)$',93,'the supposed hat is the hook at the upper right that ends the capital, as in the clean K of page 85 r05-r11; index A','L30'),
     ('r11.10','change','$\\varepsilon_a \\mathfrak{K}_A a$',91,'epsilon with index a, blotted capital with a hook, a, Latin A below','L32'),
     ('r14.3','change','$\\mathfrak{K}_A(\\kappa_a A a)$',91,'blotted capital, Latin A below, bracket with kappa, index a, A, a','L32'),
     ('r15.1','change','$(a)(A a \\rightleftarrows B a) \\to \\mathfrak{K}_A(\\kappa_a B a)$',93,'clean capital with the hook and index A above the row, led in by a wedge over a struck letter','L35'),
     ('r24.5','change','$\\mathfrak{F} b$',95,'stem with top hook and cross-stroke, then b; same sign as page 85 r01, r02','L44')],
85: [('r00.0+','change','88)',95,'two eights and a bow at the upper left corner','L60'),
     ('r14.13','change','muss',90,'short flag running into a closed oval, no crossing and no open descender','L61')]}
for p, l in C.items():
    open(f'{R}/page{p:03d}/changes.tsv', 'w', encoding='utf8').write(''.join('\t'.join(map(str, x)) + '\n' for x in l))
v = [x[6] for x in rows]
line = f"claims listed {len(rows)}, PASS {v.count('PASS')}, FAIL {v.count('FAIL')}, not checkable {v.count(NC)}, repairs shown in the ink {sum(map(len, C.values()))}"
open(f'{R}/done.txt', 'w').write(line + '\n'); print(line)
