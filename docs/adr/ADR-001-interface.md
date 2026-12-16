# ADR-001: v1 interface — DECIDED (Hung, 2026-12-15)

Context: findings must be verifiable in 5 seconds (quoted line highlighted)
and decided with keyboard accept/reject plus a reason, in <= 3 minutes.
(Whether <= 3 minutes is a gate is still OPEN; see docs/STATUS.md.)

Options: (a) terminal UI  (b) local HTML report  (c) AI agent chat

Decision: (b) local HTML report. The review engine is separate from the
screen: the engine writes findings to a file; the report displays them
unchanged and collects Hung's decisions.

Rationale:
- Easiest way to see a cited line highlighted in its spec (R-08, US-02).
- Strongest to show in the Section 7 presentation and a portfolio.
- Keeping the engine separate allows another interface after v1 without a
  rebuild.

Why not the others:
- (a) Terminal: about 8 hours cheaper, but harder to read long specs and
  less to show. Kept as the fallback.
- (c) Agent chat: puts an AI between Hung and the findings, so it could skip
  or reword one (R-07, NG2) or log a reason he did not write (R-06).

Consequences / trade-offs accepted:
- About 20 hours to build instead of about 12 (03-product-plan.md, P5).
- A plain web page can't save decisions to a file by itself, so a small
  local helper is needed (R-06). Its design is not decided here.
- Spec text is untrusted (C2): the report must show it as plain text and
  never run it as HTML or script.

Fallback and revisit triggers:
- P5 goes 25% over its high estimate (past 25 hours): switch to (a) terminal.
- Never cut to save the HTML report: the blind eval, the security and
  injection gates (03-product-plan.md, section 5).
