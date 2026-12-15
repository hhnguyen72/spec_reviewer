# Product plan — timeline, estimate vs actual

Owner: Hung. Update the Actual column at the end of every work session.
Estimates were set on 2026-12-05, BEFORE work started. Never edit them
afterward. If a plan changes, add a new row below the table instead.

## 1. Estimate (bottom-up, set 2026-12-05)

| # | Phase | Est. low (h) | Est. high (h) | Actual (h) | Variance vs high | Status | Notes |
|---|---|---|---|---|---|---|---|
| P1 | Finish Section 2: decisions, EARS, stories, ADR, eval gate fixes | 4 | 6 | | | In progress | |
| P2 | Handbook cards (~12) | 3 | 5 | | | Not started | |
| P3 | Spike: CLI JSON output, tools disabled | 1 | 2 | | | Not started | Blocks P5 |
| P4 | Section 3: slices | 1 | 2 | | | Not started | |
| P5 | Section 4: build (3 role prompts, output gate, run all three, accept/reject screen, decision log) | 12 | 20 | | | Not started | Range depends on ADR-001 (terminal ~12, HTML ~20) |
| P6 | Label held-out Cases #2-#3 + injection set | 4 | 6 | | | Not started | Set EV-F2 BEFORE labeling |
| P7 | Section 5: scorer, baseline, blind eval, fixes | 6 | 10 | | | Not started | |
| P8 | Section 6: review package, README scoreboard, CI | 3 | 4 | | | Not started | |
| P9 | Section 7: demo story | 2 | 2 | | | Not started | |
| | **Total** | **36** | **57** | | | | |

Variance = Actual minus Est. high. Positive means over the high estimate.

## 2. Cross-check estimates (PM 101 estimation method)

| Method | Estimate (h) | How it was made |
|---|---|---|
| Bottom-up | 36-57 | Table above |
| Top-down | [Hung fills] | Total hours you're willing to spend for this result |
| Comparable | [Hung fills] | Hours a similar past project took (e.g. TAO v2) |
| **Reconciled** | [Hung fills] | If the three disagree by more than 30%, find out why before starting P5 |

## 3. Calendar plan (set 2026-12-05)

| Window | Phases | Hours budgeted | Milestone |
|---|---|---|---|
| Dec 2026 | P1-P4 | 15-20 | Spec frozen, spike passed |
| Jan - mid Feb 2027 | none (ALS) | 0 | Pause |
| Mar - Apr 2027 | P5-P9 | 25-35 | v1 finished with blind-eval scoreboard |
| Target finish | | | **Late April 2027** (slip date: mid May 2027) |

Assumes 6-8 free hours a week. Buffer rule: first builds often run about
1.5x the estimate, so 60+ hours total is a warning, not a failure.

## 4. Replan triggers (decide in advance)

- A phase goes 25% over its high estimate -> stop and choose: cut scope,
  or move the date. Write the choice in section 6.
- P3 spike fails -> fixtures-only path; P5 shrinks, the live demo is lost.
- Total actual passes 57 h before P7 starts -> apply the cut list.

## 5. Cut list (drop in this order if behind; never cut the gates)

1. HTML report -> terminal interface (saves ~8 h)
2. Handbook to 8 cards instead of 12
3. One held-out case instead of two (claim is weaker; say so in the README)
Never cut: blind eval, security and injection gates, verbatim citations,
human decision with reason.

## 6. Change log (plan changes, newest first)

| Date | Change | Reason | Effect on finish date |
|---|---|---|---|
| | | | |

## 7. Session log

| Date | Phase | Hours | What now exists that didn't before |
|---|---|---|---|
| | | | |
