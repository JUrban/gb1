from lib import *
def lab(p, r):
    for c in cells(p, r):
        t = re.sub(r"[ ,]", "", c)
        if re.fullmatch("[aeio]{3}", t): return t
def ro(l): return "; ".join(l)
V8 = lambda x: [f"{a}{x} | {m}M" for a in ("", "~") for m in ("", "~")] + [f"+({a}{x} & {m}M)" for a in ("", "~") for m in ("", "~")]
C8 = [f"{a}A | {b}B" for a in ("", "~") for b in ("", "~")] + [f"+({a}A & {b}B)" for a in ("", "~") for b in ("", "~")]
def concl(p, q, extra=()): return [c for c in C8 if fol([p, q, *extra], c, AB)]
def pairs16(): return [(F(47,16,i), F(47,17,j)) for i in range(4) for j in range(4)]
key = lambda p: frozenset(vec(x, AB) for x in p)
swapAB = lambda p: tuple(sub(x, {"A": "B", "B": "A"}) for x in p)
negM = lambda p: tuple(sub(x, {"M": "~M"}) for x in p)
def step(ps, c, extra=()):
    ok = fol(ps, c); 
    return ok, ("follows" if ok else "does not follow") + ": " + ro(ps) + " |- " + c + "; " + sharp(ps, c)
def figure(fig, ps, c, label):
    ok = fol(ps, c); m = mood(fig, *ps, c)
    return ok and m == label, f"{'valid' if ok else 'not valid'}, forms are {m} of figure {fig}, page has {label}; " + sharp(ps, c)

L = []
def C(i, page, place, kind, says, prog, fn, repair="-", ink="-", status="holds as read", earlier="-", note="-"):
    L.append((f"L{i:02d}", page, place, kind, says, prog, fn, repair, ink, status, earlier, note))

# ---------------- page 47
C(1,47,"r03.3","arithmetic","The number of cases is 4 times 4 cubed, 256","4*4**3 == 256; also counted as 4 figures x forms",
  lambda: (4*4**3 == 256 == len(MOODS), f"4*4^3 = {4*4**3}, {len(MOODS)} figure/mood pairs listed"))
C(2,47,"r04","count","15 of the 256 cases are valid inferences","number of (figure, mood) valid in every set of occurring types, no predicate assumed non-empty",
  lambda: (len(valid_moods()) == 15, f"{len(valid_moods())} valid: " + " ".join(f"{f}{m}" for f, m in valid_moods())), earlier="allowed",
  note="first kept 15; exact decision, all 256 sets of types; allowing the empty domain changes nothing (L58)")
def f19():
    ne = ["+(S)", "+(P)", "+(M)"]; v = valid_moods(ne)
    sup = {"i": "a", "o": "e"}
    w = [(f, m) for f, m in v if m[2] in sup and (f, m[:2] + sup[m[2]]) in v]
    r = [x for x in v if x not in w]
    return len(r) == 19, f"{len(v)} valid with S, P, M non-empty; without the {len(w)} whose general conclusion also holds: {len(r)}; new: " + " ".join(f"{f}{m}" for f, m in r if (f, m) not in valid_moods())
C(3,47,"r05","count","With the Aristotelian interpretation 19 cases remain","valid moods with +(S), +(P), +(M) assumed, not counting those that merely weaken a valid general conclusion",
  f19, earlier="allowed", note="first version: all moods valid with non-empty terms, 24, FAIL; the traditional list leaves out the 5 weakened ones; the 4 new ones are darapti, felapton, bamalip, fesapo")
C(4,47,"r07.4","reading","S and P are for the moment not to be distinguished (first: the struck M replaced by P)","-",None,status="not checkable",
  earlier="-",note="first: struck letter M under the P of r06; a convention, no calculation depends on the token; the ink has the crossed-out M")
def f5():
    fs = [F(47,12)] + [F(47,11,i) for i in range(3)] + [F(47,13,i) for i in range(4)]
    want = {vec(x, AB) for x in V8("A")}; got = {vec(x, AB) for x in fs}
    return len(got) == 8 and got == want, f"{len(fs)} formulas, {len(got)} inequivalent, equal to all signed forms of A with M: {got == want}"
C(5,47,"r11–r13","count","The first premiss has one of eight forms, four disjunctive and four with +","the 1+3+4 formulas are pairwise inequivalent and are all sign combinations",f5)
C(6,47,"r08.14","equivalence","The disjunctions are better written with the arrow","each of the four X v Y is equivalent to ~X -> Y",
  lambda: (all(eqv(f"{a}A | {m}M", f"~{a}A -> {m}M", AB) for a in ("", "~") for m in ("", "~")), "4 of 4 equivalent"),earlier="allowed",note="first kept the arrow")
def f7():
    g = [F(47,12)] + [F(47,11,i) for i in range(3)]; p = [F(47,13,i) for i in range(4)]
    n = sum(eqv(x, y, AB) or fol([x], y, AB) or fol([y], x, AB) for x in p for y in g)
    return n == 0, f"of 16 pairs (particular, disjunctive) {n} equivalent or one implying the other: the particular forms are an alternative, not examples"
C(7,47,"r13.1","reading","The four formulas with + are an alternative to the disjunctive forms ('bzw'), not an example of them ('Beispiel')","is any +(A' & M') an instance of, equivalent to, or implied by a disjunctive form",f7,
  "r13.1: beispiel → bzw","shown 90","holds with a change the ink shows","required","first; 'Beispiel' would make the count 16 of r18 impossible (only 2 x 2 = 4 pairs)")
def f8():
    al = [(p, q) for p in V8("A") for q in V8("B")]; reps = [key(p) for p in pairs16()]
    seen = {}
    for p in al:
        orb = frozenset(key(tuple(sub(x, {"A": a+"A", "B": b+"B"}) for x in p)) for a in ("", "~") for b in ("", "~"))
        seen.setdefault(orb, []).append(p)
    ok = len(seen) == 16 and all(sum(r in o for r in reps) == 1 for o in seen)
    same = all(len({len(concl(*p)) for p in v}) == 1 for v in seen.values())
    return ok and same, f"{len(al)} pairs fall into {len(seen)} classes under A/~A, B/~B; the pairs of r16 x r17 are one from each; members of a class have equally many conclusions: {same}"
C(8,47,"r15–r18","count","Treating A like non-A and B like non-B, only 16 combinations are left, those of r16 with r17","classes of the 64 pairs under negation of A and of B; representatives taken from r16, r17",f8)
P1 = lambda: (F(47,19,0), F(47,19,1)); P2 = lambda: (F(47,20,1), F(47,20,2)); P3 = lambda: (F(47,20,3), F(47,20,4))
C(9,47,"r19–r20.8","step","The pair A v M, B v M is fulfilled when M is always fulfilled","from the general judgement M follow both formulas",
  lambda: (all(fol(["M"], x, AB) for x in P1()), "both formulas follow from 'everything is M'"))
def f10():
    r = [fol(["M"], x, AB) for x in P2() + P3()]; ok = [fol(["M", "+(A)", "+(B)"], x, AB) for x in P2() + P3()]
    return all(r), f"from 'everything is M' alone: {r}; with A and B non-empty as well: {ok}"
C(10,47,"r20.9–r20.22","step","The same holds of the pairs A v M, +(B & M) and +(A & M), +(B & M)","from the general judgement M follow all four formulas",f10,
  "r20.7: M erfüllt → M, A und B erfüllt (non-empty)","not shown 90","fails on the paper",note="a tacit condition, no slip of a sign: with M everything the + formulas still need A and B non-empty; the consequence he draws is right (L11)")
def f11():
    res = [len([c for c in C8 if fol([*p, "M", "+(A)", "+(B)"], c, AB)]) for p in (P1(), P2(), P3())]
    return res == [0,0,0] and all(not concl(*p) for p in (P1(), P2(), P3())), f"conclusions among the 8 forms: {res} even when M is everything and A, B are non-empty"
C(11,47,"r19–r20","provable","These three pairs therefore give no relation of the wanted form between A and B","none of A' v B', +(A' & B') follows from any of the three pairs",f11)
def f12():
    dead = {key(p) for p in (P1(), P2(), P3())}; dead |= {key(swapAB(P2()))}
    d2 = dead | {key(negM(p)) for p in (P1(), P2(), P3(), swapAB(P2()))}
    q = (F(47,22), F(47,23)); d3 = {key(q), key(swapAB(q))}
    all16 = {key(p) for p in pairs16()}
    a, b = len(all16 - dead - d3), len(all16 - d2 - d3)
    return b == 6 and a != 6, f"left of 16 without the replacement: {a}; with M replaced by ~M: {b} (page 48 says 6)"
C(12,47,"r20.23–r20.24","reading","The same with M replaced by non-M","16 minus the pairs of r19-r23 and their A/B exchanges, with and without M -> ~M",f12,
  "r20.22+: - → von; r20.23+: - → durch","shown 92","holds with a change the ink shows","required","first; the words stand small between the letters at the right margin")
C(13,47,"r20.1","reading","first: is there a word or a formula B v M before 'ist'","adding a second B v M to r19",
  lambda: (key(P1()) == key(P1() + (F(47,19,1),)), "a repeated B v M changes nothing, r19.4 is complete"),earlier="allowed",note="first; not decided by calculation; I see nothing there in the ink but the lower formula itself")
def f14():
    q = (F(47,22), F(47,23)); c = concl(*q)
    r = [fol(q, "+(A)", AB), fol(q, "+(B)", AB), fol(q, "+(M)", AB), fol(q, "+(~M)", AB)]
    bad = concl(F(47,22), "+(B & M)")
    return c == [] and all(r), f"conclusions of the wanted form: {len(c)}; A, B, M, ~M non-empty follow: {r}, so there are two different things, one A and one B; a reading without the bar on M would repeat the third pair of r20 and leave 8, not 6"
C(14,47,"r22–r23","provable","+(A & M), +(B & non-M) give results, but not of the wanted form","no A' v B', +(A' & B') follows; +(A), +(B) and two distinct things do",f14,earlier="required",note="first kept both formulas; bar over M in r23.1 required by the count 6")
# ---------------- page 48
S6 = lambda: [(F(48,2,i), F(48,3,i)) for i in range(3)]
def f15():
    live = {key(p) for p in pairs16() if concl(*p)}; got = {key(p) for p in S6()} | {key(swapAB(p)) for p in S6()}
    return len(got) == 6 and got == live, f"{len(live)} of the 16 pairs have a conclusion of the wanted form; the 3 columns and their A/B exchanges are {len(got)} pairs, the same set: {got == live}; conclusions " + ro([",".join(concl(*p)) for p in S6()])
C(15,48,"r01–r04","count","Six possibilities remain, the three columns and three more by exchanging A and B","pairs of r16 x r17 (p. 47) with a conclusion, against r02/r03 and their A/B exchanges",f15,note="corrects the lecture account: ten pairs fall away, not only the three written out")
C(16,48,"r05","equivalence","The second and third case differ only by the exchange of M with non-M","replace M by ~M in column 2, compare with column 3",
  lambda: (key(negM(S6()[1])) == key(S6()[2]) and key(S6()[0]) != key(S6()[1]), "column 2 with ~M for M is column 3"))
def f17():
    a = (F(48,7,0), F(48,9,0)); b = (F(48,7,1), F(48,9,1))
    cl = {frozenset([key(p), key(swapAB(p)), key(negM(p)), key(swapAB(negM(p)))]) for p in S6()}
    return key(a) == key(S6()[0]) and key(b) == key(S6()[2]) and len(cl) == 2, f"r07/r09 left = column 1, right = column 3; classes under A/B and M/~M: {len(cl)}"
C(17,48,"r06–r09","equivalence","Two essential combinations remain, written with the arrow","M -> B, ~A -> M against column 1; M -> A, +(B & M) against column 3",f17)
C(18,48,"r02.1+, r03.1+","reading","first: a struck second column A v non-M, B v M","exchange A and B in it and compare with column 1",
  lambda: (key(swapAB(("A | ~M", "B | M"))) == key(S6()[0]), "it is column 1 with A and B exchanged, so it had to be struck to keep three + three"),"-","-","holds as read","allowed","first; struck formulas, no claim depends on them")
C(19,48,"r07.0+, r08.1","reading","first: a struck M -> non-A above the struck B","is M -> ~A a member of the chosen columns",
  lambda: (not any(eqv("M -> ~A", x, AB) for p in S6() for x in p), "M -> ~A is in none of the three columns: a false start, rightly struck"),"-","-","holds as read","allowed","first; struck formula, no claim depends on it")
def f20():
    m = {"B": "P", "A": "~S"}; ps = [sub(F(48,7,0), m), sub(F(48,9,0), m)]
    ok = eqv(ps[0], F(48,11,0)) and eqv(ps[1], F(48,12,0)) 
    return ok, f"B:=P, ~A:=S gives {ro(ps)} = r11.1, r12.1: {ok}"
C(20,48,"r10–r12","step","P for B and S for non-A in the first combination gives M -> P, S -> M","substitution in r07.1, r09.1",f20)
C(21,48,"r11–r13","step","From M -> P and S -> M follows S -> P","entailment r11.1, r12.1 |- r13.1",lambda: step([F(48,11,0), F(48,12)], F(48,13)),
  note="first version with the overline as a negation of the whole conclusion: FAIL here and in every figure (L22); it is the drawn line of inference, see notation")
def f22():
    pr = [(48,13,0),(48,16,0),(49,13,0),(49,13,1),(49,17,0),(49,25,0),(49,29,0),(49,30,0),(49,31,2),(49,32,0),(50,7,0),(50,11,0),(50,14,0),(50,24,0)]
    ps = {(48,13,0): T1[:2], (48,16,0): T2[:2], (49,13,0): ["~M -> ~P","S -> ~M"], (49,13,1): ["~M -> ~P","+(S & ~M)"], (49,17,0): ["P -> M","+(S & ~M)"], (49,25,0): ["M -> P","~M -> ~S"], (49,29,0): ["M -> P","+(M & S)"], (49,30,0): ["M -> ~P","+(M & S)"], (49,31,2): ["+(M & P)","M -> S"], (49,32,0): ["+(M & ~P)","M -> S"], (50,7,0): ["P -> M","M -> ~S"], (50,11,0): ["P -> ~M","+(M & S)"], (50,14,0): ["+(P & M)","M -> S"], (50,24,0): ["P -> M","M -> S","+(P)"]}
    neg = 0; ln = 0
    for k in pr:
        c = F(*k); v = vec(c); a = ~0
        for p in ps[k]: a &= vec(p)
        ln += a & ~v == 0; neg += a & v == 0
    return ln == len(pr) and neg == 0, f"{len(pr)} conclusions: {ln} follow as written under a line, {neg} follow if the overline is taken as a negation"
C(22,48,"r13, r16; p049; p050","other","The long overlines of the typed conclusions are lines of inference, not negations","each conclusion and its negation against its two premisses",f22,note="for the editor: \\overline over a whole conclusion should be typed as a rule under the premisses")
def f23():
    m = {"A": "P", "B": "S"}; ps = [sub(F(48,7,1), m), sub(F(48,9,1), m)]
    ok = eqv(ps[0], F(48,14,0)) and eqv(ps[1], F(48,15,0)); return ok, f"A:=P, B:=S gives {ro(ps)} = r14.1, r15.1: {ok}"
C(23,48,"r11–r15","step","P for A and S for B in the second combination gives M -> P, +(S & M)","substitution in r07.2, r09.2",f23)
C(24,48,"r14–r16","step","From M -> P and +(S & M) follows +(S & P)","entailment r14.1, r15.1 |- r16.1",lambda: step([F(48,14,0), F(48,15,0)], F(48,16,0)))
C(25,48,"r14.3–r15.2","step","Formalisation: from M -> P follows S & M -> S & P","entailment r14.3 |- r15.2",lambda: step([F(48,14,1)], F(48,15,1)))
def f26():
    ps = [F(48,15,1), F(48,16,1)]; c = F(48,18)
    cand = ["+(S & P)", "S -> P", "S | P", "~S & P", "S & ~P", "~(S & P)", "-(S & P)", "S", "P", "+(S & ~P)", "+(~S & P)"]
    return fol(ps, c), f"{ro(ps)} |- {c}: {fol(ps, c)}; one-sign changes of the conclusion that follow: " + ro([x for x in cand if fol(ps, x)])
C(26,48,"r15.2–r18.1","step","From S & M -> S & P and +(S & M) follows S & P","entailment r15.2, r16.2 |- r18.1, a formula standing alone read as a general judgement",f26,
  "r18.1: S & P → +(S & P)","not shown 95","fails on the paper","-","slip of the pen: the plus and the bracket are left out under the line; r16.1 has the same conclusion in full; first kept S & P and called it a slip too")
def f27():
    a = set(orbit(T1)) | set(orbit(T2)); b = (set(orbit(T1, "", False)) | set(orbit(T2, "", False)))
    new = [f"{f}{m}" for f, m in sorted(a) if (f, m) not in ((1,"aaa"),(1,"aii"))]
    return len(new) == 13, f"{len(new)} further moods come out of the two principal figures: " + " ".join(new)
C(27,48,"r17–r21","reading","The question is how further figures can be derived from the two principal figures ('für'); as transcribed ('nicht') it denies it","moods obtained from the two schemata by the operations of r21-r23",f27,
  "r19.5: nicht → für","shown 80","holds with a change the ink shows","required","first; transcribed row, therefore a doubt; the sense is computed, the word itself is the ink's")
def f28():
    r = {}
    for nm, sg, sw in (("all", "SPM", True), ("no negation", "", True), ("without S", "PM", True), ("without P", "SM", True), ("without M", "SP", True)):
        r[nm] = len(set(orbit(T1, sg, sw)) | set(orbit(T2, sg, sw)))
    return r["all"] == 15 and r["no negation"] < 15, "moods reached with " + ", ".join(f"{k}: {v}" for k, v in r.items())
C(28,48,"r21.2+","reading","first: M can be replaced by non-M, P by non-P, S by non-S","orbit of the two schemata with and without each replacement",f28,
  "r21.2+: - → M durch non-M, P durch non-P, S durch non-S","shown 95","holds with a change the ink shows","required","first; the clause is in the ink of r21, the transcription has a gap there; M and P are needed for the 15 moods, S gives nothing new")
def f29():
    bad = 0; n = 0
    for T in (T1, T2):
        for sw in (0, 1):
            for ng in itertools.product(("", "~"), repeat=3):
                m = dict(zip("SPM", (ng[0]+("P" if sw else "S"), ng[1]+("S" if sw else "P"), ng[2]+"M")))
                t = [sub(x, m) for x in T]; n += 1; bad += not fol(t[:2], t[2])
    conv = all(eqv(a, b) for a, b in (("S -> M", "~M -> ~S"), ("M -> ~P", "P -> ~M"), ("+(S & M)", "+(M & S)")))
    return bad == 0 and conv, f"{n} images of the two schemata, {bad} invalid; contraposition and exchange under + are equivalences: {conv}"
C(29,48,"r21–r23","equivalence","Negating a letter, exchanging P and S, exchanging the members of a premiss are allowed","all 2 x 16 images are valid; X -> Y = ~Y -> ~X, +(X & Y) = +(Y & X)",f29)
# ---------------- page 49
C(30,49,"r03","other","non-M -> P is not admissible, it has none of the forms a, e, i, o","~M -> P compared with the 8 sentences a, e, i, o of M and P in either order",
  lambda: (form(F(49,3), "M", "P") is None and form(F(49,3), "P", "M") is None, "equivalent to none of the 8"))
def free(T, fig, letters="SPM", swap=False): return {k[1]: v for k, v in orbit(T, letters, swap).items() if k[0] == fig}
def f31():
    o = free(T1, 1); ok = {k: [x[1] for x in v] for k, v in o.items()} == {"aaa": [""], "eae": ["P"]}
    return ok and lab(49,4) == "aaa" and lab(49,6) == "eae", f"admissible images of schema 1 in figure I: { {k: v[0][1] or 'none' for k, v in o.items()} }; page has {lab(49,4)}, {lab(49,6)}"
C(31,49,"r04–r06","step","Figure I, first inference: P can be replaced by non-P, giving aaa and eae","negations of schema 1 (M -> P, S -> M |- S -> P) whose sentences are all a, e, i, o in figure I",f31)
def f32():
    o = free(T2, 1); sw = [x for v in free(T2, 1, swap=True).values() for x in v if x[0]]
    ok = {k: [x[1] for x in v] for k, v in o.items()} == {"aii": [""], "eio": ["P"]} and not sw
    return ok and lab(49,7) == "aii" and lab(49,8) == "eio", f"only P: {ok}; forms {sorted(o)}, page has {lab(49,7)}, {lab(49,8)}"
C(32,49,"r07–r08","step","Figure I, second inference: here too only P can become non-P, giving aii and eio","the same for schema 2 (M -> P, +(S & M) |- +(S & P)), exchange of S and P included",f32)
C(33,49,"r10–r11","equivalence","Contraposition of P -> M is non-M -> non-P","r10.1 equivalent to r11.1",
  lambda: (eqv(F(49,10), F(49,11)) and F(49,11,0) == F(49,11,1), f"{F(49,10)} = {F(49,11)}; right column has the same premiss"))
C(34,49,"r11–r13","step","From non-M -> non-P and S -> non-M follows S -> non-P","r11.1, r12.1 |- r13.1",lambda: step([F(49,11), F(49,12)], F(49,13)))
C(35,49,"r11–r13","step","From non-M -> non-P and +(S & non-M) follows +(S & non-P)","r11.2, r12.2 |- r13.2",lambda: step([F(49,11,1), F(49,12,1)], F(49,13,1)))
C(36,49,"r14–r16","step","P -> M, S -> non-M, therefore S -> non-P, of form aee","r14.4, r15.1 |- r16.3 and the forms in figure II",lambda: figure(2, [F(49,14), F(49,15)], F(49,16,2), lab(49,16)))
C(37,49,"r14–r18","step","P -> M, +(S & non-M), therefore +(S & non-P), of form aoo","r14.5, r16.1 |- r17.1 and the forms in figure II",lambda: figure(2, [F(49,14,1), F(49,16)], F(49,17), lab(49,18)))
def f38():
    a = [sub(x, {"M": "~M"}) for x in (F(49,14), F(49,15), F(49,16,2))]; b = [sub(x, {"M": "~M"}) for x in (F(49,14,1), F(49,16), F(49,17))]
    r = {}
    for L_ in ("M", "P", "S", "MP", "MS", "PS", "MPS"):
        r[L_] = [mood(2, *[sub(x, {c: "~"+c for c in L_}) for x in t]) for t in ((F(49,14), F(49,15), F(49,16,2)), (F(49,14,1), F(49,16), F(49,17)))]
    ok = r["M"] == [lab(49,17), lab(49,19)] and all(v == [None, None] for k, v in r.items() if k != "M")
    return ok and fol(a[:2], a[2]) and fol(b[:2], b[2]), "negating M gives " + "/".join(map(str, r["M"])) + "; negating P, S or any other combination gives no admissible sentences"
C(38,49,"r17.2, r19","reading","In figure II only M can be exchanged with non-M, giving eae and eio","negate every subset of M, P, S in r14-r17 and see which images are a, e, i, o",f38,
  "r19.4: ¤ → M; r19.6: M → non-M","shown 96","holds with a change the ink shows","required","first; the ink of r19 has M, a corrected word, M with a bar")
def f39():
    t = [(F(49,14), F(49,15), F(49,16,2)), (F(49,14,1), F(49,16), F(49,17))]
    m = {"S": "P", "P": "S"}; a = [[sub(x, m) for x in y] for y in t]
    r = [mood(2, y[1], y[0], y[2]) for y in a]
    m2 = {"S": "~P", "P": "~S"}; b = [[sub(x, m2) for x in y] for y in t]
    r2 = [mood(2, y[i], y[1-i], y[2]) for y in b for i in (0, 1)]
    return r == [None, None], f"exchanging the letters S and P: images have forms {r}, the first is P -> ~S = S -> ~P, mood {r[0]} again; exchanging S with ~P: forms {r2}"
C(39,49,"r20–r21","step","In figure II the exchange of S with P is not permitted, because no sentence of the forms considered would result","exchange the letters S and P in r14-r17; a, e, i, o in figure II?",f39,
  "r20.7: P → non-P","not shown 93","fails on the paper",note="for the general mood the exchanged conclusion is an e sentence, and one gets eae, a mood already found; for aoo the claim holds; it holds for both if S is exchanged with non-P, which is what his bracket (L40) writes; harmless: nothing new arises")
def f40():
    c = F(49,21); r = [form(c, *o) for o in (("S","P"),("P","S"))]
    al = {x: [form(x, *o) for o in (("S","P"),("P","S"))] for x in ("P -> S", "P -> ~S", "~P -> ~S")}
    return r == [None, None] and eqv(c, sub(F(49,16,2), {"S": "~P", "P": "~S"})), f"{c}: forms {r}, it is S -> ~P with S and ~P exchanged; other bars would give admissible sentences: " + ro([f"{k} {v}" for k, v in al.items()])
C(40,49,"r21.4","reading","The example of what would result, non-P -> S, is of none of the forms considered","r21.4 compared with a, e, i, o of S and P in either order; the same for the other placings of the bar",f40,earlier="required",
  note="first kept the bar over P and suspected a slip; the calculation supports the bar: each other placing is an admissible sentence")
C(41,49,"r23–r25","step","Figure III, first inference: M -> P, non-M -> non-S, therefore S -> P","r23.1, r24.1 |- r25.1",lambda: step([F(49,23), F(49,24)], F(49,25)))
def f42():
    a = [sub(x, {"M": "~M"}) for x in (F(49,23), F(49,24), F(49,25))]
    o = free(T1, 3, swap=True)
    return not o and mood(3, F(49,23), F(49,24), F(49,25)) is None and mood(3, *a) is None, f"neither this nor {ro(a)} is admissible; of all 16 images of schema 1 in figure III {len(o)} are; no valid mood of figure III has a general conclusion: {not [m for f, m in valid_moods() if f == 3 and m[2] in 'ae']}"
C(42,49,"r24","step","This gives no admissible figures, nor does it with M and non-M exchanged","forms of r23-r25 and of its image under M -> ~M in figure III; all images of schema 1",f42)
C(43,49,"r26–r29; p50 r00","step","Figure III, second inference: M -> P, +(M & S), therefore +(S & P), form aii","r26.1, r27.1 |- r29.1",lambda: figure(3, [F(49,26), F(49,27)], F(49,29), lab(50,0)))
C(44,49,"r27–r30; p50 r02","step","With non-P for P: M -> non-P, +(M & S), therefore +(S & non-P), form eio","r28.1, r29.2 |- r30.1",lambda: figure(3, [F(49,28), F(49,29,1)], F(49,30), lab(50,2)))
C(45,49,"r28–r31; p50 r03","step","With S and P exchanged: +(M & P), M -> S, therefore +(S & P), form iai","r29.3, r31.1 |- r31.7; is it the image of r26-r29",lambda: (lambda x: (x[0] and eqv(sub(F(49,26), {"P": "S"}), F(49,31)) and eqv(sub(F(49,27), {"S": "P"}), F(49,29,2)), x[1]))(figure(3, [F(49,29,2), F(49,31)], F(49,31,2), lab(50,3))))
C(46,49,"r29–r32; p50 r04","step","+(M & non-P), M -> S, therefore +(S & non-P), form oao","r29.4, r31.4 |- r32.1",lambda: figure(3, [F(49,29,3), F(49,31,1)], F(49,32), lab(50,4)),
  note="arises from r28-r30 by exchanging S with non-P (the letters S and P alone would give a negated subject term)")
# ---------------- page 50
def f47():
    g = sorted(m for f, m in orbit(T2) if f == 3); pg = sorted(lab(50, r) for r in (0, 2, 3, 4))
    return g == pg and pg == sorted(m for f, m in valid_moods() if f == 3), f"images in figure III: {g}; page: {pg}; all valid moods of figure III"
C(47,50,"r00–r04","count","So one gets four possibilities in figure III: aii, eio, iai, oao","images of schema 2 in figure III, all valid moods of figure III",f47)
C(48,50,"r05–r06","step","Figure IV, first inference: non-P -> non-M, non-M -> non-S, therefore S -> P","r05.2, r06.3 |- r06.6",lambda: step([F(50,5), F(50,6)], F(50,6,1)))
def f49():
    a = [sub(x, {"P": "~P", "M": "~M"}) for x in (F(50,5), F(50,6), F(50,6,1))]; b = [F(50,5,1), F(50,6,2), F(50,7)]
    ok, t = figure(4, b[:2], b[2], lab(50,8)); s = all(eqv(x, y) for x, y in zip(a, b))
    return ok and s, f"is r05-r06 with P, M negated: {s}; " + t
C(49,50,"r05–r08","step","This gives P -> M, M -> non-S, therefore S -> non-P, form aee","substitution ~P, ~M in r05-r06, then r05.3, r06.11 |- r07.1",f49)
def f50():
    o = orbit(T1); g = {m for f, m in o if f == 4}
    b = [F(50,5,1), F(50,6,2), F(50,7)]
    n = [c for k in (1,2,3) for c in itertools.combinations("SPM", k) if mood(4, *[sub(x, {l: "~"+l for l in c}) for x in b])]
    s = mood(4, *[sub(b[i], {"S": "P", "P": "S"}) for i in (1, 0, 2)])
    s2 = mood(2, *[sub(b[i], {"S": "P", "P": "S"}) for i in (1, 0, 2)])
    return g == {"aee"} and not n and s is None, f"negations of letters that stay admissible: {len(n)}; exchange of S and P in r05-r07: {s or "not of figure IV any more"} ({s2} of figure II, already found); moods of schema 1 in figure IV: {sorted(g)}"
C(50,50,"r08","step","Here nothing more can be exchanged; we have aee","all negations and the exchange of S, P applied to r05-r07",f50,note="the first reader says the exchange of S and P gives the same mood; computed, it leads out of figure IV to eae, which is already there; the claim of the page stands")
C(51,50,"r09–r11, r16","step","Second inference: P -> non-M, +(M & S), therefore +(S & non-P), form eio","r09.3, r10.1 |- r11.1",lambda: figure(4, [F(50,9), F(50,10)], F(50,11), lab(50,16)))
C(52,50,"r12–r14, r17","step","Or by exchange of S and P: +(P & M), M -> S, therefore +(S & P), form iai","r12.8, r13.1 |- r14.1",lambda: figure(4, [F(50,12,2), F(50,13)], F(50,14), lab(50,17)),
  note="obtained from the unnegated schema 2 (M -> P, +(S & M)), not from r09-r11 letter for letter")
def subj(s):
    m = re.match(r"\+?\(*(~?\(?[A-Z])", s); return m.group(1).replace("(", "")
def f53():
    r = []; adm = []
    for t in ([F(50,9), F(50,10), F(50,11)], [F(50,12,2), F(50,13), F(50,14)]):
        r.append("".join(subj(x) for x in t))
        adm += [c for k in (1,2,3) for c in itertools.combinations("SPM", k) if mood(4, *[sub(x, {l: "~"+l for l in c}) for x in t])]
    return all(sorted(x) == ["M","P","S"] for x in r) and not adm, f"letters in front: {r}; negations that keep the sentences admissible: {len(adm)} of 14"
C(53,50,"r15","step","P, M, S must not be replaced by their negations here, because each stands in front once","first letters of the three sentences in r09-r14; all 7 negations of each figure",f53)
def f54():
    g = sorted(m for f, m in orbit(T2) if f == 4); pg = sorted([lab(50,16), lab(50,17)])
    page = {(1,lab(49,4)),(1,lab(49,6)),(1,lab(49,7)),(1,lab(49,8)),(2,lab(49,16)),(2,lab(49,17)),(2,lab(49,18)),(2,lab(49,19)),(3,lab(50,0)),(3,lab(50,2)),(3,lab(50,3)),(3,lab(50,4)),(4,lab(50,8)),(4,lab(50,16)),(4,lab(50,17))}
    return g == pg and page == set(valid_moods()), f"schema 2 in figure IV: {g}; all labels of pp. 49-50 together: {len(page)} moods, exactly the valid ones: {page == set(valid_moods())}"
C(54,50,"r16–r17","count","In this way two more possibilities arise, eio and iai","images of schema 2 in figure IV; all labels of pp. 49-50 against the list of L02",f54,note="closes the count 15 of page 47")
def f55():
    a, b = F(50,20,0), F(50,20,1)
    return fol([a, "+(A)"], b, AB), f"{a} |- {b} with A non-empty: {fol([a, '+(A)'], b, AB)}; without: {fol([a], b, AB)} (countermodel: nothing is A)"
C(55,50,"r19–r20","step","Aristotle's further figures come from the inference from A -> B to +(A & B)","r20.1 |- r20.2 with +(A) as the Aristotelian presupposition",f55,note="first version without the presupposition: FAIL, A empty; the page gives the inference as Aristotle's, not as one of the calculus, so the presupposition belongs to it")
def f56():
    ps = ["P -> M", F(50,22)]; c = F(50,22,1)
    alt = [x for x in ("P -> M","P -> ~M","~P -> M","M -> P","M -> ~P","S -> M","+(P & M)","+(P & ~M)") if fol([x, F(50,22)], c)]
    return fol(ps, c) and not fol([F(50,22)], c), f"without the first premiss P -> S does not follow; of 8 candidate premisses these give it: {alt}; r23.7 repeats P -> M: {F(50,23,1) == 'P -> M'}"
C(56,50,"r21.1+–r22.4","reading","From P -> M (first: missing in the transcription) and M -> S one gets first P -> S","r21, r22.1 |- r22.4 with and without P -> M, and with the other sentences of P and M",f56,
  "r21.1+: - → P -> M","shown 98","holds with a change the ink shows","required","first; transcribed row, so a doubt")
C(57,50,"r22.5–r23.3","step","From P -> S results +(P & S) and with it +(S & P)","r22.4 |- r22.8 by the inference of r20; r22.8 = r23.3",
  lambda: (fol([F(50,22,1), "+(P)"], F(50,22,2)) and eqv(F(50,22,2), F(50,23)), "follows with P non-empty, not without: " + str(fol([F(50,22,1)], F(50,22,2))) + "; the two particular formulas are equivalent"))
def f58():
    ps = [F(50,23,1), F(50,23,2)]; c = F(50,24)
    e = [(f, m) for f, m in MOODS if fol(mooded(f, m)[:2], mooded(f, m)[2], empty=True)]
    return fol(ps + ["+(P)"], c) and mood(4, *ps, c) == "aai", f"valid with P non-empty, invalid without ({fol(ps, c)}); form {mood(4, *ps, c)} of figure 4, vowels of bamalip a a i; empty domain admitted: still {len(e)} moods"
C(58,50,"r23–r24","step","So one gets P -> M, M -> S, therefore +(S & P), 'bamalip'","r23.7, r23.8 |- r24.1 with +(P); form in figure IV",f58)
C(59,50,"r26","equivalence","A general sentence A -> B is the negative existential sentence -(A & non-B)","r26.9 equivalent to r26.10",
  lambda: (eqv(F(50,26,0), F(50,26,1), AB), f"{F(50,26,0)} = {F(50,26,1)}; with the bar on A instead: {eqv(F(50,26,0), '-(~A & B)', AB)}"))
C(60,50,"r27–r28","step","barbara: from -(M & non-P) follows -(M & S & non-P), from -(S & non-M) follows -(non-M & S & non-P)","r27: 1st |- 2nd formula; r28: 1st |- 2nd formula; premisses equal M -> P, S -> M",
  lambda: (fol([F(50,27)], F(50,27,1)) and fol([F(50,28)], F(50,28,1)) and eqv(F(50,27), "M -> P") and eqv(F(50,28), "S -> M"), f"both weakenings follow; premisses are M -> P and S -> M; " + sharp([F(50,28)], F(50,28,1))))
C(61,50,"r27–r28","step","The two together give -(S & non-P)","r27 2nd, r28 2nd |- r28 3rd",
  lambda: (lambda x: (x[0] and eqv(F(50,28,2), "S -> P") and not fol([F(50,27,1)], F(50,28,2)) and not fol([F(50,28,1)], F(50,28,2)), x[1] + "; neither alone suffices; conclusion = S -> P"))(step([F(50,27,1), F(50,28,1)], F(50,28,2))))
def f62():
    bad = []
    for f, m in MOODS:
        def q(s):
            if s[0] == "+": return "(ex x. " + re.sub(r"([A-Z])", r"\1(x)", s[1:]) + ")"
            return "(all x. (" + re.sub(r"([A-Z])", r"\1(x)", s) + "))"
        a, b, c = map(q, mooded(f, m))
        if (logic.valid_upto(f"{a} & {b} -> {c}", 3) is None) != ((f, m) in set(valid_moods())): bad.append((f, m))
    return not bad, f"256 moods decided again with tools/logic.py in domains of 1 to 3 elements: {len(bad)} disagreements"
C(62,47,"r04","count","The 15 valid cases, checked by a second method","each mood as a quantified formula, valid_upto(.., 3)",f62,note="a control of the engine, not a further claim of the page; for such sentences a countermodel needs at most 3 things")
