import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from claims import C,k_from_later_groups
if __name__=="__main__":
    for n,(p,r,f) in enumerate(C,1):
        try: ok,msg=f()
        except Exception as e: ok,msg=False,"ERROR "+repr(e)
        print(f"L{n:02d}\t{'PASS' if ok else 'FAIL'}\t{msg}")
