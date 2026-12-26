#!/usr/bin/python3
"""Rebuild status.json for the glasses HUD from the read-only health check. Run: python3 -I update_status.py [--push]
Never writes accounts, money, trade results or market data: labels and counts only."""
import datetime as dt, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BT = os.path.expanduser("~/Documents/trading-reviews/bt2025-work")
# Lines kept by hand until their own feeds exist.
RESEARCH = "Bias: size PASS, direction FAIL"
DAY_SIZE = None            # {"label": "BIG DAY", "note": "Right about 6 days in 10. Says nothing about direction."}
CLEAN_RUN_B = None         # {"done": 0, "of": 200}

out = subprocess.run([BT + "/.venv/bin/python", "-I", BT + "/tools/health_check.py"], capture_output=True, text=True).stdout
systems = []
for line in out.splitlines():
    p = line.split(None, 1)
    if len(p) == 2 and p[0] in ("OK", "PROBLEM") and not p[1].startswith("Memory"):
        name = " ".join(p[1].split()[:2]) if p[1].startswith("Forward") else "Vest logger"
        systems.append({"ok": p[0] == "OK", "text": name + (" running" if p[0] == "OK" else " needs attention")})
status = {"updated": dt.datetime.now().strftime("%b %d %H:%M"), "day_size": DAY_SIZE, "clean_run_b": CLEAN_RUN_B,
          "research": RESEARCH, "systems": systems[:4]}
json.dump(status, open(HERE + "/status.json", "w"), indent=1)
print(json.dumps(status, indent=1))
if "--push" in sys.argv:
    subprocess.run(["git", "-C", HERE, "commit", "-qam", "status"], check=False)
    subprocess.run(["git", "-C", HERE, "push", "-q"], check=True)
