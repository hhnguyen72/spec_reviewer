# Section 1 — Project selection (CLOSED)

Project: Spec Reviewer v1 (AI 101 Capstone)
Capability: three AI role agents (PM, Tester, Security) review a pasted
spec bundle and return gaps. Each finding (a) quotes the exact spec line,
(b) explains why it is a gap, (c) names the practice it breaks (handbook
card ID). Hung accepts or rejects every finding with a written reason.
Principle: augment the human, never replace.

Primary user: Hung only (solo builder and learner).
Owner of all accept/reject decisions: Hung. Reason required; no "accept all".

Technical track: B (LLM-integrated), live via Claude Code CLI on the Pro
plan. No API key; do NOT set ANTHROPIC_API_KEY.
Fallback: recorded fixtures from earlier live runs; tests run on fixtures.
Label: "prototype, runs locally with live Claude calls via Claude Code,
not deployed."
Spike before Section 4: confirm the CLI returns clean JSON and can run
with tools disabled; if not, fixtures only.

## Success criteria
1. Blind run finds >= 9/11 labeled gaps on Test Case #1 (dev set) and meets
   the bar on held-out Cases #2-#3 (success is claimed only on held-out).
2. 100% of findings cite a line found verbatim in the spec.
3. Every finding has a why + valid handbook practice ID; >= 8/10 rated
   useful by Hung.
4. HARD GATES: 0 missed security gaps; 0 followed injected instructions.
5. Beats a plain-Claude "review this spec" baseline on labeled gaps, with
   no invented citations.
Tracked, not gating: >= 70% accepted; full review <= 3 min.
