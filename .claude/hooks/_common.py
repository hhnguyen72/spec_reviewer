import json, sys
def load():
    try: return json.load(sys.stdin)
    except Exception: return {}
def block(msg):
    print(f"BLOCKED by project hook: {msg}", file=sys.stderr)
    sys.exit(2)   # exit 2 = block the tool call and show the reason to Claude
def text_of(data):
    ti = data.get("tool_input") or {}
    return " ".join(str(v) for v in ti.values())

import os
def read_phase(root):
    """'test' or 'implement'. No file = 'test'. Unreadable = 'implement' (fail closed)."""
    f = os.path.join(root, ".claude", "phase")
    if not os.path.exists(f): return "test"
    b = open(f, "rb").read()
    for enc in ("utf-8-sig", "utf-16"):          # PowerShell 'echo >' writes UTF-16
        try:
            t = b.decode(enc).replace("\x00", "").strip().lower()
            if t in ("test", "implement"): return t
        except UnicodeDecodeError: pass
    return "implement"
