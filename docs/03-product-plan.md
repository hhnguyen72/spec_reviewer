# Product plan — timeline, estimate vs actual

Owner: Hung. Update the Actual column at the end of every work session.
Estimates were set on 2026-12-05, BEFORE work started. Never edit them
afterward. If a plan changes, add a new row below the table instead.

## 1. Estimate (bottom-up, set 2026-12-05)

| # | Phase | Est. low (h) | Est. high (h) | Actual (h) | Variance vs high | Status | Notes |
|---|---|---|---|---|---|---|---|
| P1 | Finish Section 2: decisions, EARS, stories, ADR, eval gate fixes | 4 | 6 | ~5 (est.) | ~-1 | Done 2026-12-15 | Excludes 5-13 Dec, not recorded |
| P2 | Handbook cards (~12) | 3 | 5 | ~0.5 (est.) | | In progress | HB-01 to HB-06 active, drafts in DRAFTS.md |
| P3 | Spike: CLI JSON output, tools disabled | 1 | 2 | ~1 (est.) | ~-1 | Done 2026-12-16 | Spikes 1 and 2 passed on Hung's PC |
| P4 | Section 3: slices | 1 | 2 | ~0.5 (est.) | ~-1.5 | Done 2026-12-16 | Slice plan approved |
| P5 | Section 4: build (3 role prompts, output gate, run all three, accept/reject screen, decision log) | 12 | 20 | ~3.5 (est.) | | In progress | Range depends on ADR-001 (terminal ~12, HTML ~20). Slices 1-3 merged; 4-5 built on feat/slice-4-report, not yet checked by Hung. Most code written by Claude |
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
| 2026-12-17 | P3-P5 done or nearly done in December, not March | Claude Code wrote most of the code | Earlier. Remaining about 20-30 h (P2 rest, P6-P9, finishing P5, 5-10 h to improve the reviewer). At 6-8 h a week from mid-February: mid to late March. [OPEN: Hung chooses the target, late March or late April] |

## 7. Session log

| Date | Phase | Hours | What now exists that didn't before |
|---|---|---|---|
| 2026-12-05 to 12-13 | P1 | not recorded | Project choice, starter repo, product plan |
| 2026-12-14 | P1 | ~2.5 (est.) | Match rule Q1-Q7, gates EV-F2/F3/F4 |
| 2026-12-15 | P1, P2 | ~2.25 (est.) | Severity closed (CIA rule), repo, guardrails PR #1, ADR-001, 4 card drafts |
| 2026-12-16 | P3, P4, P5 | ~3 (est., may be more) | Spikes 1-2 passed, slice plan approved, slices 1-2 built and live-checked |
| 2026-12-17 | P5 | ~2.75 (est.) | Slice 3 live-checked and merged, checkpoint 1, slices 4-5 built (not yet checked), report design canvas |

Hours are estimates reconstructed by Claude from chat and commit times on 2026-12-17,
logged at Hung's request ("Estimate"). Commit times show when work was saved, not when
it started, so each row may be low. Total logged: about 10.5 h, plus 5-13 Dec.
