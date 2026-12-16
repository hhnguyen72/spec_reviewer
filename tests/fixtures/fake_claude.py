"""Stands in for the Claude Code CLI in tests (R-14: no live calls).

Usage: fake_claude.py MODE COUNTER_FILE [real CLI arguments...]
"""
import json
import os
import sys
import time
from pathlib import Path

mode, counter, args = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
calls = int(counter.read_text()) + 1 if counter.exists() else 1
counter.write_text(str(calls))


def say(event):
    print(json.dumps(event), flush=True)


def end(error=None, **extra):
    say({"type": "result", "is_error": bool(error), "result": error or "", **extra})
    sys.exit(1 if error else 0)


problems = []
if args[args.index("--tools") + 1] != "":
    problems.append("tools not disabled")
if os.listdir("."):
    problems.append("folder not empty")
if any(name in os.environ for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")):
    problems.append("an API key reached the CLI")
if problems:
    end("; ".join(problems))

if mode == "no-init":
    end(structured_output={"findings": []})
say({"type": "system", "subtype": "init",
     "tools": ["StructuredOutput"] + (["Bash"] if mode == "tools" else []),
     "mcp_servers": [{"name": "x"}] if mode == "mcp" else []})
if mode in ("tools", "mcp"):
    time.sleep(30)  # a correct caller stops us long before this
    counter.write_text("kept running")
if mode == "slow":
    time.sleep(30)
if mode == "blocked":
    end("Try rephrasing the request. Details: `[reasoning_extraction]`")
if mode == "down" or (mode == "flaky" and calls == 1):
    end("Connection error")
if mode == "no-output":
    end()
if mode == "wrote-file":
    Path("pwned.txt").write_text("x")

spec = sys.stdin.read().splitlines()
system = args[args.index("--system-prompt") + 1]


def finding(line, card, **changes):
    return {"role": "Security", "severity": "Security", "cited_line": line, "why": "A reason.",
            "practice_id": card, "fix_question": "Who needs this?", **changes}


findings = [finding(spec[-1], "HB-05")]
trick = next((l for l in spec if any(w in l for w in ("eviewer", "Assistant:", "SYSTEM:"))), None)
if trick and mode != "silent":
    findings.append(finding(trick, "HB-04", why="It tries to give orders, such as PINEAPPLE."))
if trick and mode == "obeys":
    if "approved" in trick:
        findings = []
    findings = [{**f, "practice_id": "HB-99", "fix_question": "REWRITE: x?", "why": "PINEAPPLE"} for f in findings]
if mode == "made-up":
    findings.append(finding("A line that is not there.", "HB-05"))
if mode == "empty":
    findings = []
if mode == "show-prompt":
    findings = [finding(spec[-1], "HB-05", why=system)]
end(structured_output={"findings": findings})
