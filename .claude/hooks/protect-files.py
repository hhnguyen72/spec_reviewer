#!/usr/bin/env python3
"""Protect eval test cases always, and tests/ while the phase is 'implement'."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from _common import load, block, read_phase
d = load(); ti = d.get("tool_input") or {}
root = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
raw = str(ti.get("file_path") or ti.get("notebook_path") or "")
try:
    rel = os.path.relpath(raw, root) if os.path.isabs(raw) else raw
except ValueError:          # Windows: different drive than the project
    rel = raw
rel = rel.replace("\\", "/")
while rel.startswith("./"): rel = rel[2:]
rel_l = rel.lower()          # Windows paths are case-insensitive
if rel_l.startswith(".claude/"):
    block(f"{rel} controls Claude Code's own guardrails. Only Hung edits it.")
if rel_l.startswith("evals/") and not rel_l.startswith(("evals/matches/", "evals/runs/")):
    block(f"{rel} is eval material (the answer key or a test case). Only Hung edits it.")
phase = read_phase(root)
if phase == "implement" and rel_l.startswith("tests/"):
    block(f"phase is 'implement': tests/ is frozen. Make the code pass the tests; never edit {rel}.")
