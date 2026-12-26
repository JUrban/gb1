"""Runs the first reader's proof/checks/run_all.py unchanged, with the paths it expects (tools/, units/ one level up)."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(H)
sys.path[:0] = [os.path.join(T, "proof/checks"), os.path.join(T, "tools")]
sys.argv = ["run_all.py"]
src = open(os.path.join(T, "proof/checks/run_all.py"), encoding="utf8").read()
exec(compile(src, "first_run_all", "exec"), {"__name__": "__main__", "__file__": os.path.join(H, "x.py")})
