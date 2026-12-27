"""Compact print of pages as read, via tools/search.py open (no search log concern)."""
import os, re, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in sys.argv[1:]:
    t = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "tools", "search.py"), "open", p], capture_output=True, text=True).stdout
    for l in t.splitlines():
        l = re.sub(r"~~[^~]*~~", "", l)
        l = re.sub(r"(?<=\s)\d{1,3}:", "", l)
        l = re.sub(r"^p\. (\d+) (\S+) \[\w\] ", r"\1.\2 ", l)
        print(l)
