"""python -I -B checks/run_all.py : one line a claim, L..<TAB>PASS or FAIL<TAB>what was computed"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import *

def L01(): return p21_taut(S1)
def L02():
    ok, m = replay(s1_terms(), S1, dict(K=K, B=B, cla=cla, dn=dn, C=C, W=W, S=S, cpi=cpi))
    return ok, m + "; so S I yields the three formulas of S III (complete by the standard theorem)"
def L03(): return p21_taut(S2)
def L04():
    # the proof terms were found by prove(S2, ..., 25, 18) in 14 s and are only replayed here
    import ast; f = ast.literal_eval(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 's2_terms.txt')).read())
    if not set("KWBC") <= set(f) or "cpi" not in f: return False, "not reached: only %s" % sorted(f)
    f["S"] = Sterm(f["B"], f["W"], f["C"])
    ok, m = replay(f, S2, dict(K=K, S=S, cpi=cpi)); return ok, m + " from S II, i.e. all of S III"
def L05(): return p21_taut(S3)
def L06():
    b = dict(K="a", S="b", I=(("b", "a"), "a")); b["B"] = (("b", ("a", "b")), "a")
    b["C"] = (("b", ((b["B"], b["B"]), "b")), ("a", "a"))
    f = prove(S3, dict(L2=L2, cla=cla), 15, 18); f["Bp"] = iprove(Bp, b)
    if len(f) < 3: return False, "not reached"
    ok, m = replay(f, S3, dict(Bp=Bp, L2=L2, cla=cla)); return ok, m + " from S III, i.e. all of S II: the two systems are equivalent"
def L07(): return p21_taut(dict(K=K, Bp=Bp, P=P))
def L08():
    r = r19_pool(); return r["Peirce"] == "sufficient", "pool of 8: " + "; ".join("%s %s" % x for x in r.items())
def L09():
    env, f = from_KBpX(P); f["S"] = Sterm(f["B"], f["W"], f["C"])
    ok, m = replay(f, env, dict(W=W, C=C, B=B, S=S))
    if not ok: return ok, m
    bs = dict(K="K", B=f["B"], C=f["C"], S=f["S"], I=(f["W"], "K")); n = 0; seen = set()
    for s in range(1, 10, 2):
        for g in words("ABC", s):
            g = rename(g, "v")
            if g in seen or not taut(g): continue
            seen.add(g); at = [("var", x) for x in sorted(logic.atoms(g))]
            t = iprove(g, bs)
            if t is None:
                imp = lambda x, y: ("imp", x, y)
                pre = [imp(imp(imp(x, y), x), x) for x in at for y in at if x != y]
                t = iprove(imp_chain(pre, g), bs)
                if t is None: return False, "no derivation found: " + show(g)
                for _ in pre: t = (t, "X")
            if not match(result_m(t, env), g, {}): return False, "no replay: " + show(g)
            n += 1
    return True, m + "; all %d identical formulas in -> with at most 5 letters derived and replayed" % n
def L10():
    pool = dict(exchange=C, Pon=Pon, Bprime=Bp, Frege=S, Peirce=P, identity=I_); ok = []; no = []
    for k, x in pool.items():
        if not taut(x) or not proper(x): no.append(k + " (not a proper implication formula)"); continue
        r = inside_I(x); red = [d for d, v in r.items() if v is not True]
        (ok if not red else no).append(k if not red else "%s (%s not independent)" % (k, ",".join({"X": "itself"}.get(d, d) for d in red)))
    return "exchange" in ok, "fit: %s; excluded: %s" % (", ".join(ok), ", ".join(no))
def L11(): return p21_taut(GI)
def L12(): return p21_taut(dict(II, **III))
def L13(): return p21_taut(IV_read)
def L14():
    ok, m = p21_taut(dict(V, dni=dni)); return ok, m
def L15():
    r = inside_I(C); return all(v is True for v in r.values()), "each of the four fails in a table (3 or 4 values) where the other three hold: %s" % r
def L16():
    r = [two_valued_indep(g, s) for g, s in ((II, "K"), (III, "D"), (IV, "E"))]
    return [len(x) for x in r] == [3, 3, 3], "for each of the nine a two-valued table for its sign in which only it fails; ->, ~ as usual"
def L17(): return all(full_table_ok(*INDEP[k], [k]) for k in V), "three-valued tables: all other formulas of I-V hold, the one fails"
def L18(): return all(full_table_ok(*INDEP[k], [k]) for k in "KB"), "tables with 3 and 4 values: all other formulas of I-V hold, the first (the fourth) of I fails"
def L19():
    env, t = kbv_terms(); return derived(t["W"], dict(env, C=C), W), "proof replayed: the second formula of I from the first and fourth of I and group V"
def L20():
    env, t = kbv_terms(); red = [n for n, k, g in (("second", "W", W), ("third", "C", C)) if derived(t[k], env, g)]
    return len(red) <= 1, "derived (replayed) from the first and fourth formula of I with V: %s formula of I: %d dependences, not one" % (" and ".join(red), len(red))
def L21():
    R = range(3); I = [[0, 1, 2], [0, 0, 0], [0, 2, 0]]; N = [1, 0, 2]
    h = lambda s: holds_fn(s)(I, N, None, None, None, R, {0})
    tab = all(map(h, (K, C, B, cp, dni, dn))) and not h(W) and detach_closed(I, R, {0})
    env = dict(GI, cp=cp, dni=dni, dn=dn); b = basis()
    TT = (b["I"], b["I"]); t = lam("?a", (("cp", ("K", "?a")), ("?h", "?a")), b)
    t = lam("?h", (("cp", t), ("dni", TT)), b)
    e2, t2 = kbv_terms()
    return tab and derived(t, env, rd) and derived(t2["dni"], e2, dni), "each of the two derived from the other with the rest (replayed); with A->~~A in the place of (A->~A)->~A the second formula of I fails in Lukasiewicz's 3 values where all else in I, V holds: the dependence of r20-r21 needs the first form"
def L22():
    r = {k: proper(x) for k, x in GI.items()}; return all(r.values()), "each has a normal proof from its premises (repetition and detachment only)"
def L23():
    bad = [(t, k) for t in range(1, 5) for k in range(1, 5) if not projection(k, k, t)]
    return not bad, "read with P_t before and P_k at the end: not identical for (t,k) = %s" % bad
def L24():
    ok = all(projection(k, h) for k in range(1, 6) for h in range(1, k + 1)); return ok, "P1->(P2->...->(Pk->Ph)): derived from I and replayed for all h <= k <= 5"
def L25(): return instance_of("H->(K->H)", K) is not None, "instance of A->(B->A)"
def L26():
    ok, n = proper_from_I("ABC", 2, 2, general=True, cap=2500); ex = "((A->B)->C)->(B->C)"
    t = iprove(ex, basis()); return ok and derived(t, GI, ex) and proper(ex) is None and iprove(P, basis()) is None, "%s formulas with two arbitrary implicational premises derived from I; %s is derived and is not a proper one" % (n, ex)
def L27():
    ok, n = proper_from_I("ABC", 3, 2); ok2, n2 = proper_from_I("AB", 3, 3)
    return ok and ok2, "%s formulas (2 premises, 3 variables) and %s (3 premises, 2 variables), premises of at most 3 letters: all derived from I and replayed" % (n, n2)
def L28(): 
    ok = all(holds_fn(s)(I, None, None, None, None, range(n), {0}) for I, n in heyting() for s in GI.values())
    for I, n in heyting():
        for H, s in ((II, "and"), (III, "or"), (IV, "iff")): ok = ok and all(cells_two_place(H.values(), s, I, n, {0}).values())
    c = conservative(5); return ok and c[0], c[1]
def peirce_term():
    env, t = kbv_terms(); return dict(env, C=C, W=W), comp((("C", "B"), t["efq"]), t["cla"])
def L29():
    env, t = peirce_term(); return derived(t, env, P) and not holds3(P), "((A->B)->A)->A derived from I and V, replayed; not from I-IV by the table"
def L30():
    env, t = kbv_terms(); env = dict(env, W=W, C=C, **II, **III, **IV); b = basis(); T = (b["I"], b["I"])
    adj = lam("?a", lam("?b", ((("k3", ("K", "?a")), ("K", "?b")), T), b), b)
    ok = all((derived(t["S"], env, S), derived(t["cpi"], env, cpi), derived(adj, env, "A->(B->A&B)")))
    R = (0, 1); I2 = [[0, 1], [0, 0]]
    ok = ok and all(all(len(v) == 1 for v in cells_two_place(H.values(), s, I2, 2, {0}).values()) for H, s in ((II, "and"), (III, "or"), (IV, "iff")))
    return ok, "S III and A->(B->A&B) derived from I-V, replayed; II, III, IV fix the two-valued tables of &, or, ~ uniquely"
def L31(): return taut(P), "identical"
def L32(): return all(map(holds3, GI.values())) and not holds3(P), "I holds in the table of r20-r22, the formula of r17 does not"
def L33():
    T, c = imp_table(); return not c and len(T) == 9 and detach_closed(IMP, R3, {0}), "the five equations agree and give all nine values; detachment keeps w"
def L34():
    ok = all(AND[A][A] == OR[A][A] == A and AND[A][f] == f and OR[A][w] == w for A in R3)
    one = all(len(v) == 1 for g, s in ((II, "and"), (III, "or")) for v in fill(s, g).values()); return ok and one, "the only tables for & and or in which II and III hold satisfy the equations"
def L35():
    eq = [(s, "wf"[c], v) for s, T in (("&", AND), ("or", OR)) for c in (w, f) for v in "wfA" if all(T[A][c] == {"w": w, "f": f, "A": A}[v] for A in R3)]
    left = [e for e in eq if e not in (("&", "f", "f"), ("or", "w", "w"))]
    return left == [("&", "w", "A"), ("or", "f", "A")], "of the 12 equations A & c = v, A or c = v (c in w,f; v in w,f,A) those true and not in r25: %s" % left
def L36():
    return all(map(holds3, [*GI.values(), *II.values(), *III.values(), *IV.values()])), "all 13 formulas of I-IV always have the value w; detachment keeps w"
def L37():
    c = fill("iff", IV); return all(len(v) == 1 for v in c.values()), "IV leaves exactly one table: A~A=w, w~A=A, u~f=f (A~B = (A->B)&(B->A))"
def L38():
    i = IMP; a = i[i[i[u][f]][u]][u]; b = i[i[f][u]][u]; c = i[w][u]; return a == b == c == u, "all members have the value u"
def ex_term():
    env, t = kbv_terms(); env = dict(env, **III); return env, (t["cla"], comp(("cp", "d1"), comp(t["efq"], "d2")))
def L39():
    s = "A|(A->B)"; env, t = ex_term(); return taut(s) and not holds3(s) and derived(t, env, s), "identical, derived from I, III, V (replayed), and not always w in the table: not derivable from I-IV"
def L40():
    v = [(a, b, OR[a][IMP[a][b]]) for a in R3 for b in R3 if OR[a][IMP[a][b]] != w]
    return v == [(u, f, u)] and IMP[u][f] == f and OR[u][f] == u, "only A=u, B=f gives a value other than w: u or (u->f) = u or f = u"

if __name__ == "__main__":
    for i in range(1, 41):
        k = "L%02d" % i; t0 = time.time()
        ok, m = globals()[k](); print("%s\t%s\t%s" % (k, "PASS" if ok else "FAIL", m), flush=True)
        if "-t" in sys.argv: print("   %.1f s" % (time.time() - t0))
