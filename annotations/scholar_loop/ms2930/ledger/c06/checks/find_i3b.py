"""Search used once: is I3 (exchange) derivable by detachment from I1, I2, I4 and V?"""
import sys, os  # variant: A->~~A in place of V2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from find_s1 import run
AX = {"K": "A->(B->A)", "W": "(A->(A->B))->(A->B)", "B": "(B->C)->((A->B)->(A->C))", "V1": "(A->B)->(~B->~A)", "V2": "A->~~A", "V3": "~~A->A"}
GO = {"dni": "A->~~A", "efq": "~A->(A->B)", "efq2": "A->(~A->B)", "con": "(~A->~B)->(B->A)", "con2": "(A->~B)->(B->~A)", "mpp": "A->((A->B)->B)", "ex": "(A->(B->C))->(B->(A->C))",
      "syl": "(A->B)->((B->C)->(A->C))", "Sm": "(A->(B->C))->((A->B)->(A->C))", "cm": "(~A->A)->A", "pe": "((A->B)->A)->A"}
run(AX, GO, int(sys.argv[1]), int(sys.argv[2]))
