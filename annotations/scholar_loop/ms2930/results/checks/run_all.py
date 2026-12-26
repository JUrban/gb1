"""Prints  id<TAB>PASS or FAIL<TAB>what was computed  for the matters across units (X..) and the faults on the paper (S..),
then one line on the table of results.  Run from the folder:  python -I -B checks/run_all.py [id ...]"""
import os, sys, time, traceback
sys.path.insert(0, "checks"); sys.path.insert(0, "tools")
import xcomp
tables = [xcomp.X]
if os.path.exists("checks/scomp.py"):
    import scomp; tables.append(scomp.S)
import json
num = json.load(open('checks/map.json'))  # key in scomp.py (page and letter) -> number in slips.tsv
name = lambda k: num.get(k, k)
want = set(sys.argv[1:]); slow = []
for T in tables:
    for k in sorted(T, key=name):
        if want and not {k, name(k)} & want: continue
        t = time.time()
        try: ok, s = T[k]()
        except Exception as e: ok, s = False, "ERROR " + "".join(traceback.format_exception_only(type(e), e)).strip()
        if time.time() - t > 4: slow.append((k, round(time.time() - t, 1)))
        print(name(k), "PASS" if ok else "FAIL", s, sep="\t")
print('S53', 'no program: bracket count of c29 L74, read only', sep='\t') if not want else None
if slow: print("slow", slow, file=sys.stderr)
