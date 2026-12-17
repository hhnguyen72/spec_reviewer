#!/usr/bin/env python3
"""No force push, no push to main; in the implement phase, no commit unless pytest passes."""
import os, re, subprocess, sys; sys.path.insert(0, os.path.dirname(__file__))
from _common import load, block, read_phase
d = load(); raw = str((d.get("tool_input") or {}).get("command", "")); cmd = raw.replace("\\", "/")
if ".claude/" in cmd.lower() and re.search(r"(>|\btee\b|\brm\b|\bmv\b|\bcp\b|\bsed\b|\bchmod\b|\btruncate\b|\bdel\b|\bcopy\b|\bmove\b|Set-Content|Add-Content|Out-File|Remove-Item|Copy-Item|Move-Item|New-Item|Rename-Item)", cmd, re.I):
    block("commands that change .claude/ (phase, hooks, settings) are Hung's only.")
if re.search(r"git\s+push\b.*(--force|\s-f\b|--force-with-lease)", cmd):
    block("force push is never allowed.")
if re.search(r"git\s+push\b.*\b(main|master)\b", cmd):
    block("pushing to main is not allowed. Push the branch and open a pull request.")
root = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
# Test phase: committing failing tests is the point (red first). Implement phase: must be green.
if re.search(r"git\s+commit\b", cmd) and read_phase(root) == "implement":
    r = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=root, capture_output=True, text=True)
    if r.returncode not in (0, 5):   # 5 = no tests collected yet
        block("tests are failing; fix them before committing.\n" + r.stdout[-800:])
