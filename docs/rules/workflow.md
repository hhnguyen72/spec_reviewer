# How we work

## "You are here" gate (run before every task)
Before starting, write three lines and nothing else:
1. Step: which section/step or slice this task belongs to.
2. Inputs: every file and decision the task depends on, each marked
   CLOSED or OPEN (e.g. docs/eval/match-rule.md, severity.md, ADR-001).
3. Go / Stop.
If any input is OPEN, Stop: name the open input and wait for Hung.
Drafting docs with [OPEN] markers is allowed. Writing code or tests that
assume an answer to an OPEN decision is not, even if the prompt asks.

## Rules
- One slice at a time. Failing test first, then the minimum code.
- Never edit a test to make it pass.
- Docs: Hung decides; you draft, format, link IDs, flag contradictions.
- End every session with: what changed, what is unverified, what is next.
  Then stop and wait.
