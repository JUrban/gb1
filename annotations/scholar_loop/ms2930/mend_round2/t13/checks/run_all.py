"""K01-K26: the programs of the proof as first handed in (run_v1.py).  K27-K29: steps 2.4 and 2.6 as mended (mend2.py)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_v1
import mend2
mend2.run(run_v1.attempt, run_v1.nic)
