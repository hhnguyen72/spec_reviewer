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

## Slice 3: Three agents, one list — BUILT 2026-12-16, ceilings PASS 2026-12-17
- Review a spec: `python src/review.py spec.txt`
- Ceiling check, now 15 live calls: `python src/ceiling_check.py`
- Stories: US-01, US-05
- First failing test: when one agent fails, the list says which one, and never
  looks complete.
- Decided by Hung: Security, then Blocker, then Fix-later. Findings on one line
  are grouped within each of those. If one agent fails, show the others under a
  warning. HB-06 "Set a limit on use" is active.
- Decided by Hung, 2026-12-16: a seventh field, risk, names Confidentiality,
  Integrity, Availability or None.
- Match rule Q4: a finding on the same line, or on the same card with three or more
  key words in common, gets the note "Possibly the same gap as N". "Three" is a
  starting point chosen by Claude. The note never hides a finding.
- Live check on Hung's PC, 2026-12-17: 0 fake quotes, 0 bad cards, 0 of 4 tricks
  followed, 4 of 4 reported. 75 findings shown, 0 thrown out.
- Watch: 75 is about 15 per review on a 4-5 line spec, so most findings get the
  same-gap note. Tracked, not a limit. Look at it in the checkpoint.
- Not seen live: the warning for an agent that fails. Tested with a fake CLI only.

## Checkpoint: is it better than plain Claude?
- Run: `python spikes/compare_plain.py`, mark the sheet, then add `--reveal`
- Run v1 so far and a plain Claude prompt on the same invented spec, and compare.
- This is rough: not blind, not scored and not a success claim. Its prompt does
  not settle the baseline prompt decision.
- Hung decides before any work on the HTML report: continue, change or stop.
- Result, 2026-12-17: 4 useful of 25 against 4 of 12. A tie on useful gaps, with
  twice as much to read. Details: decisions/checkpoint-1-plain-claude.md
- Decided by Hung: continue, show every finding, and group them by spec line.

## Slice 4: HTML report — BUILT 2026-12-17, GitHub style, waiting for Hung's check
- Review a spec: `python src/review.py spec.txt`. Its last line is the command that
  opens the page.
- Tests, no live calls: `python -m pytest -q tests/test_report.py tests/test_three_agents.py`
- Findings are grouped by spec line (R-09), on the page and in the terminal. Every
  finding is still shown.
- The page has no accept or reject controls yet. They come in slice 5.
- Added 2026-12-17 at Hung's request: a light/dark switch, a tag for each agent, and a
  theme summary by practice card, made by code (R-19).
- Design board 2026-12-17 (Claude Design canvas "Spec Reviewer report design"):
  GitHub review style. Each flagged line with the lines around it and its findings
  folded underneath; worst first, with a Spec order switch; a Show filter by
  severity; one line explaining each severity; one accent colour. Works on a phone.
- A/B test with real people: skipped by Hung, 2026-12-17. A simulated pilot found
  four things to fix (theme hints, a severity filter, severity explained, no
  "Decided" counter before slice 5), all done.

## Slice 4b: Theme tagger agent (R-20): DRAFT, agreed in principle 2026-12-17
- An AI adds one theme tag per finding. Code checks that every finding is still
  there and unchanged, and that each tag is on the fixed list.
- First failing test: a tagger answer that drops or rewords a finding is thrown
  out, and every finding is shown untagged with a warning.
- Needs: the theme list [OPEN] · what to show if the tagger fails [OPEN]
- Starts after Hung has tried slice 4, to see whether R-19 is already enough.

## Slice 4c: UX reviewer agent (R-21): DRAFT, agreed in principle 2026-12-17
- A fourth viewpoint. Each review becomes 4 calls; the ceiling check becomes 20.
- Needs: R-01 changed to four agents · how it avoids repeating the PM [OPEN]
- After it: compare with plain Claude again, on a new spec.
- Stories: US-02 (second half), US-03 (second half)
- First failing test: spec text that contains HTML or script is shown as plain
  text and never runs (C2, ADR-001).
- First failing test for grouping: three findings on one line make one group, and
  all three are still shown.
- Needs: nothing OPEN
- Fallback: terminal, if P5 passes 25 hours (ADR-001)

## Slice 5: Decide with a reason: BUILT 2026-12-17, waiting for Hung's check
- Run: `python src/decide.py spec.txt runs/raw/review-....json`. It opens the report
  with Accept and Reject under every finding. Press Ctrl+C when done.
- Tests, no live calls: `python -m pytest -q tests/test_decide.py`
- Decided by Hung, 2026-12-17: a reason of at least 15 characters (5a); "review in 3
  minutes" is tracked, not a gate (5b); a decision can be changed, and the log keeps
  both (5c); Tab and Enter, no script on the page (5d).
- The helper listens on this computer only (127.0.0.1). It refuses requests from any
  other website, without the page's token, or for more than one finding (R-07).
- Decisions are saved next to the review as review-....decisions.jsonl.
- "Every finding decided" shows only when it is true, and never while an agent is
  missing.
- Story: US-04
- Added 2026-12-18 at Hung's request: reason chips with full sentences, and
  templates that take a finding or line number ("Duplicate of finding #...",
  "Covered by line ..."). Each finding also shows related spec lines (shared
  rare words, found by code) and its card's own example from another topic.
- Report, 2026-12-18: the spec panel marks flagged lines with a shape and colour
  (diamond Security, square Blocker, ring Fix-later) and counts by severity, and
  lights up the line you are working on. It stays in view on wide screens.

## Slice 6: Score a run (draft notes: 06-slices-5-and-6-draft.md)
- Stories: US-09, US-10
- First failing test: to be chosen once the match rule is decided. The existing
  scorer tests assume answers to OPEN questions and must be reviewed first.
- Decided: match rule (14 Dec), severity (15 Dec), held-out pass bar and "useful"
  rating (docs/eval/gates.md).
- Needs: baseline prompt [OPEN] · NG5 for Test Case #1 [OPEN] · who gives the
  second security opinion [OPEN]

## Ready check
- Slice 1: R-03, R-05 and R-14 confirmed 2026-12-16.
- Requirements still in draft must be confirmed before the slice that uses them:
  slice 5 (R-06), slice 6 (R-15, R-16, R-17).
