# Match rule — CLOSED (14 Dec 2026, decided by Hung)

When does a reviewer finding count as "found" for a labeled gap?
Decided in the Eval Review Board roleplay. The session record names dev-set labels,
so it is kept outside this repo (R5). Examples below use made-up specs from other
domains (cafe, library, events) on purpose: never Test Case #1 or the held-out cases.

## Q1 Same line? — B+ (any line the label names)
A finding may cite ANY line the label names, as long as it names the same problem.
- Hit: a library-app label names the loan-period goal ("loans last 14 days") and the
  requirement that says 21 days. The finding quotes the 21-day requirement and states the
  14-vs-21 conflict.
- Miss: the finding quotes an unrelated line.
Why: many gaps span two places. A single-line rule would fail the security gate when the
reviewer catches the bug but quotes the other side of it.

## Q2 Same issue? — specific enough to fix
A finding matches when it names the same specific problem, specifically enough that a developer
could fix it from the finding alone.
- Hit: "The member-number filter also hides gift-card numbers, which the checkout story says
  must stay visible."
- Miss: "This filter may be too broad." (no data type, no requirement: not actionable)
- Different gap: "The filter misses member numbers written with spaces." -> not this label;
  if real, it becomes a NEW label next run (Q6).

## Q3 Partial credit? — none; strict
A finding counts only if it names the WHOLE problem in the label. Incomplete findings count as a
miss and are logged as "incomplete" with what was missing, to improve the reviewer's prompts.
- Miss (incomplete): names the 21-day requirement but not the 14-day goal it conflicts with.
- Hit: names both sides of a conflict in different words than the label
  (cafe spec: "tips go to staff weekly" vs "tips are paid out daily").
Never loosen this rule to fit a score. Improve the reviewer instead.

## Q4 Duplicates? — count once; show separately
- Score: a label counts once, however many agents catch it (recall = distinct labels).
- Review screen: findings are shown separately, each with a tested note such as
  "Possibly the same gap as F8 (same line, same practice)". The note never merges or hides a finding.
- Tests to write first: same line flagged; same practice + overlapping words flagged;
  different line and practice not flagged; note never hides a finding.

## Q5 Who judges? — AI judge proposes, Hung checks blind
1. Calibrate once: Hung hand-matches ~20 findings; the AI judge must agree on >= 90% and on
   EVERY security label before it is used.
2. Each run: reviewer and baseline findings are shuffled and given random codes; source hidden.
3. The AI judge proposes a match per finding with a one-line reason.
4. Hung agrees or overrules each, with a reason, still blind.
5. Only then are sources revealed and scores computed.
6. Overrule rate is tracked; if it climbs, re-calibrate the judge.
Security labels are always checked by Hung personally.

## Q6 Findings that match no label
- Real gap (events spec: "results must load within 2 seconds" with no test for it):
  becomes a NEW label, effective NEXT run only.
- Opinion / out of scope ("should use microservices"): NOISE, tracked in EV-T4, not gating.
- Invented reference ("US-12 has no acceptance criteria" when there is no US-12):
  FALSE finding; the output gate (C3) rejects it; EV-C1 = 0 fails the run.
Changing the answer key during a run is contamination (R5).

## Q7 Recording
One file per run: evals/matches/<run-id>.json with, per finding: random code, matched label
(or none / noise / false / incomplete), AI judge proposal and reason, Hung's decision and reason,
date. Match files may only be created from approved public or personal specs (NG5).

## Severity
Severity on a matched finding is scored separately: see docs/eval/severity.md (CLOSED 15 Dec).
