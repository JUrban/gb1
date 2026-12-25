"""Tool log and token count of the 1934 readers named: outside paths, tokens, tool calls.  check.py KEY FOLDER [KEY FOLDER ...]"""
import json, re, sys
sys.path.insert(0, "/tmp/claude-1001/s/330651796628/scratchpad/n79"); import usage
M = "/tmp/claude-1001/s/330651796628/scratchpad/m34"; ids = dict(l.split() for l in open(M + "/agents.tsv")); tot = 0
for key, own in zip(sys.argv[1::2], sys.argv[2::2]):
    aid = ids[key]; T = f"/tmp/claude-1001/-project/b0ee967a-cf88-4d4b-b705-0dbc1d3eac30/tasks/{aid}.output"; bad = set(); n = 0
    for ln in open(T, encoding="utf-8", errors="replace"):
        try: j = json.loads(ln)
        except Exception: continue
        c = (j.get("message") or {}).get("content")
        if not isinstance(c, list): continue
        for b in c:
            if b.get("type") != "tool_use": continue
            n += 1; s = json.dumps(b.get("input"), ensure_ascii=False)
            for p in re.findall(r"(/(?:project|tmp|home|etc|usr|var|opt|root|mnt)[^\s\"'\\;|)]*)", s):
                if not p.startswith(own) and p != "/project/rocm-venv/bin/python" and not p.startswith("/usr/bin/") and not p.startswith("/usr/share/fonts"): bad.add(p[:100])
    t, calls = usage.count(aid); tot += t or 0
    print(f"{key}: {t} tokens, {calls} tool calls; outside paths: {sorted(bad) if bad else 'none'}")
print("total", tot)
