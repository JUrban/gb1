import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import results
for i, v, what, c in results():
    print(f"{i}\t{v}\t{what}")
