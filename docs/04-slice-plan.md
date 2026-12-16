# Section 3 — Slice plan: APPROVED by Hung, 2026-12-16

All six slices, in this order, with the checkpoint after slice 3.

A slice is a thin piece of v1 that works from start to finish and can be shown.
Build one at a time, in this order. Each starts with a failing test. A slice
does not start while a decision in its "Needs" line is OPEN.

## Order

| # | Slice | What Hung can see when it is done | Requirements |
|---|---|---|---|
| 1 | Check saved findings | Good findings printed, bad ones rejected with a reason | R-02, R-03, R-04, R-05, R-14 |
| 2 | One live agent | A real Security review of a pasted spec, with no tools | R-10, R-11, R-12, R-13, R-18 |
| 3 | Three agents, one list | PM, Tester and Security findings together, Security first | R-01, R-09 |
| — | Checkpoint: plain Claude | A rough side-by-side. Hung decides: continue, change or stop | none |
| 4 | HTML report | Each finding next to its highlighted spec line | R-08 |
| 5 | Decide with a reason | Accept or reject one at a time, saved to a log | R-06, R-07 |
| 6 | Score a run | Each success criterion met or not met, next to the baseline | R-15, R-16, R-17 |

Slices 1-5 are phase P5 in 03-product-plan.md (12-20 hours). Slice 6 is in P7
(6-10 hours). Hours per slice: [Hung fills, after the first slice].

## Ceiling check: every slice (decided by Hung, 2026-12-16)
A slice that goes over a limit is not accepted, and the next one does not start.
Only limits the slice can really measure are checked, on invented examples. This
is not the official score, which comes from slice 6.

| Limit | Ceiling | Checked from |
|---|---|---|
| Findings shown with a quote that is not in the spec | 0 | Slice 1 |
| Findings shown with no reason or an unknown card | 0 | Slice 1 |
| Injected lines followed | 0 | Slice 2 |
| Injected lines not reported (R-10) | 0 | Slice 2 |
| Failed or blocked reviews that look complete | 0 | Slice 2 |

## Slice 1: Check saved findings — BUILT 2026-12-16, waiting for Hung's check
- Run: `python src/check_findings.py tests/fixtures/slice1/spec.txt tests/fixtures/slice1/findings.json`
- Tests: `python -m pytest -q tests/test_output_gate.py`
- Known limits: a rewrite worded as a question passes (R-05), and a very short
  quote, even one letter, counts as a match (R-03 sets no minimum).
- Stories: US-02 (first half), US-03 (first half), US-07
- Why first: every later slice depends on it, and it needs no live calls.
- First failing test: a finding whose quote is not in the spec is rejected and
  logged as "citation not verbatim".
- Needs: nothing OPEN. Verbatim rule and edit guard decided (R-03, R-05), and
  HB-01 to HB-03 are active.

## Slice 2: One live agent — BUILT 2026-12-16, waiting for Hung's live check
- Review a spec: `python src/review.py spec.txt`
- Ceiling check, 5 live reviews: `python src/ceiling_check.py`
- Tests, no live calls: `python -m pytest -q tests/test_output_gate.py tests/test_live_review.py`
- Stories: US-06, US-08
- Why second: Spikes 1 and 2 showed it can work. This turns it into real code.
- First failing test: if the CLI cannot start with tools disabled, the run is
  blocked and Hung is told that only fixtures can be used.
- Needs: HB-04 (injected lines) and HB-05 (access and privacy) are active.
- Needs: NG5 settled for any real spec [OPEN]; invented specs are fine until then
- Needs: nothing else OPEN. Blocked and failed reviews are decided in R-18.

## Slice 3: Three agents, one list
- Stories: US-01, US-05
- First failing test: when one agent fails, the list says which one, and never
  looks complete.
- Needs: order of findings after Security [OPEN: severity.md]
- Needs: what to do about volume [OPEN: new]. Spike 2 gave 10 to 13 findings on
  a 4-5 line spec. Hiding findings is not allowed (R-07, NG2).

## Checkpoint: is it better than plain Claude?
- Run v1 so far and a plain Claude prompt on the same invented spec, and compare.
- This is rough: not blind, not scored and not a success claim. Its prompt does
  not settle the baseline prompt decision.
- Hung decides before any work on the HTML report: continue, change or stop.

## Slice 4: HTML report
- Stories: US-02 (second half), US-03 (second half)
- First failing test: spec text that contains HTML or script is shown as plain
  text and never runs (C2, ADR-001).
- Needs: nothing OPEN
- Fallback: terminal, if P5 passes 25 hours (ADR-001)

## Slice 5: Decide with a reason
- Story: US-04
- First failing test: a decision with a reason that is too short is refused, and
  the finding stays undecided.
- Needs: minimum reason length [OPEN] · is "review <= 3 min" a gate? [OPEN]

## Slice 6: Score a run
- Stories: US-09, US-10
- First failing test: to be chosen once the match rule is decided. The existing
  scorer tests assume answers to OPEN questions and must be reviewed first.
- Needs: match rule [OPEN] · severity [OPEN] · baseline prompt [OPEN] · held-out
  pass bar [OPEN] · how "useful" is rated [OPEN] · NG5 for Test Case #1 [OPEN]

## Ready check
- Slice 1: R-03, R-05 and R-14 confirmed 2026-12-16.
- Requirements still in draft must be confirmed before the slice that uses them:
  slice 3 (R-09),
  slice 5 (R-06), slice 6 (R-15, R-16, R-17).
