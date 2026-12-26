"""/project/rocm-venv/bin/python -I -B checks/run_all.py [ids]   (working directory: the folder)"""
import sys, time
sys.path.insert(0, 'checks'); sys.path.insert(0, 'tools')
import importlib, os
ALL = {}
for m in ('cross_a', 'cross_b', 'cross_c', 'slips'):
    if os.path.exists(f'checks/{m}.py'): ALL.update(importlib.import_module(m).C)
want = sys.argv[1:]
for k in sorted(ALL):
    if want and k not in want and not any(k.startswith(w[:-1]) for w in want if w.endswith('.')): continue
    t = time.time()
    try: ok, msg = ALL[k]()
    except Exception as e: ok, msg = False, 'ERROR ' + repr(e)
    print(f"{k}\t{'PASS' if ok else 'FAIL'}\t{msg}" + (f"  ({time.time()-t:.0f}s)" if time.time()-t > 3 else ''))
