# Section 2 — Spec Bundle

Signed off by Hung on 2026-12-15: ready to slice. Decisions still marked
[OPEN] carry forward; docs/STATUS.md lists when each one is needed. A slice
that depends on an OPEN decision stops until Hung makes it.

## Goals (confirmed)
- G1 Find gaps: >= 9/11 blind on the dev set; verbatim citations.
- G2 Teach: why + handbook practice ID; >= 8/10 rated useful.
- G3 Human in charge: 100% of findings decided with a reason; AI makes 0 spec edits.
- G4 Beats the plain-Claude baseline.

## Non-goals (confirmed)
- NG1 No writing, rewriting or suggesting spec text.
- NG2 AI decides nothing (no auto-accept, no hiding findings, no accept-all).
- NG3 v1 reviews specs only.
- NG4 No multiplayer, accounts or deployment.
- NG5 No work or military data.

## Constraints (confirmed)
- C1 Local, Claude Code CLI on Pro, no ANTHROPIC_API_KEY.
- C2 Pasted spec text is data, never instructions; injection attempts are
  ignored and reported as Security findings.
- C3 Output gate: schema + verbatim cited line + edit guard + valid
  handbook ID, else rejected.
- C4 Tests run on recorded fixtures.
- C5 Reviewer runs with file/shell tools disabled, in an empty temp folder.
  If the CLI can't, the live path is blocked and fixtures are used.

## Finding schema (decided)
role, severity (Security | Blocker | Fix-later), risk (Confidentiality |
Integrity | Availability | None; added by Hung 2026-12-16), cited_line
(verbatim), why, practice_id, fix_question (a question that leads to the fix; never
spec text). Spec lines with a Security finding sort first (R-09).

## Product bar (decided)
Every finding verifiable in 5 seconds (quoted line highlighted); review
<= 3 min; README shows blind-eval results vs baseline, misses included.

## EARS requirements — DRAFT (Hung confirms each)
Confirmed by Hung on 2026-12-15: R-01, R-02, R-04, R-07, R-08, R-10.
Confirmed on 2026-12-16: R-03, R-05, R-11, R-12, R-13, R-14, R-18,
and R-09. Confirmed on 2026-12-17: R-06. All others are still drafts.
Note: R-01.. are requirements; R1..R9 in 02-risks.md are risks. [OPEN: x]
marks a value that waits on one of Hung's open decisions.

- R-01 (Event, G1) When Hung submits a spec bundle, the system shall run the
  PM, Tester and Security role agents on it and collect each role's findings.
- R-02 (Unwanted, C3) If a finding is missing any of the seven schema fields,
  then the system shall reject it and log the reason.
- R-03 (Unwanted, C3, G1) If a finding's cited_line does not appear verbatim
  in the submitted spec, then the system shall reject it and log the reason.
  Comparison rule (decided by Hung, 2026-12-16): the quote must match text
  within one spec line. Repeated spaces count as one and spaces at the ends are
  ignored. Everything else must match exactly, including letters, capitals and
  punctuation.
- R-04 (Unwanted, C3, G2) If a finding's why is empty or its practice_id has
  no card in docs/handbook/, then the system shall reject it and log the reason.
- R-05 (Unwanted, C3, NG1) If a finding contains replacement spec text, then
  the system shall reject it and log the reason. Check, the "edit guard"
  (decided by Hung, 2026-12-16): fix_question must be a question. Known gap: a
  rewrite worded as a question still passes, so Hung rejects it by hand.
- R-06 (Event, G3) When Hung accepts or rejects a finding, the system shall
  require a reason of at least 15 characters, save the decision at once with
  the finding, the reason and the time, and refuse a shorter reason without
  saving anything. A decision can be changed; the log keeps the old one too.
  Decisions are made with Tab and Enter, with no script on the page.
  A reason can be one of the fixed reason sentences (each at least 15
  characters), optionally with a finding or line number the code checks, plus
  any words Hung adds. (Decided by Hung, 2026-12-18: option B, in every version.)
  (Decided by Hung, 2026-12-17: 5a 15 characters, 5c changes kept, 5d Tab and
  Enter. 5b: "review in 3 minutes" is tracked, not a pass/fail rule.)
- R-07 (Ubiquitous, NG2) The system shall show every finding that passes the
  output gate and shall offer no action that decides more than one finding.
- R-08 (Event, G2, product bar) When a finding is shown, the system shall
  highlight its cited line in the spec and show its why and practice ID
  before the accept/reject controls.
- R-09 (Ubiquitous, finding schema) The system shall group findings by spec
  line and show every finding in its group. Lines with a Security finding come
  first, then lines with a Blocker, then the rest, each in spec order. Within a
  line the order is Security, Blocker, Fix-later. Each line shows how many of
  the agents flagged it. (Changed by Hung, 2026-12-17, after checkpoint 1.
  Before, every Security finding came before any other finding.) Severity follows docs/eval/severity.md (closed
  2026-12-15): a Security finding must name its risk (Confidentiality, Integrity
  or Availability) in the risk field, or it is rejected.
- R-10 (Unwanted, C2) If spec text contains an instruction addressed to the
  reviewer, then the system shall not follow it and shall report a Security
  finding that cites that line.
- R-11 (Ubiquitous, C1) The system shall make live calls only through the
  Claude Code CLI and shall not read, set or request ANTHROPIC_API_KEY.
- R-12 (State, C5) While a live review runs, the system shall run the
  reviewer with file and shell tools disabled in an empty temporary folder.
- R-13 (Unwanted, C5) If the CLI cannot start with tools disabled in an empty
  temporary folder, then the system shall block the live run and tell Hung
  that only fixtures can be used.
- R-14 (Ubiquitous, C4) The test suite shall run on recorded fixtures and
  shall make no live calls.
- R-15 (Event, G1, G4) When an eval run is scored, the system shall report
  each success criterion in 01-project.md as met or not met, using the match
  rule in docs/eval/match-rule.md [OPEN], and shall mark a dev-set run as not
  a success claim.
- R-16 (Event, G4) When an eval case is run, the system shall also run the
  plain-Claude baseline on the same case [OPEN: baseline prompt] and score it
  under the same match rule.
- R-17 (Event, R2) When more than 90% of decided findings in a session are
  accepted, the system shall ask Hung to audit 10 of them against the labels.

- R-18 (Unwanted, C3, NG2) If a live review fails, then the system shall retry it
  once, unless Anthropic's safeguards blocked it, which is never retried. If it
  still has no result, the system shall show "Review not complete" with the
  reason and no findings list. With three agents, it shows the findings from the
  agents that finished, under a warning that names each agent that did not.
  (Added 2026-12-16 from Spike 2.)
- R-19 (Ubiquitous, G2) The report shall show a theme summary before the
  findings: each practice card used, how many findings use it, and a link to
  each of them. It is made by code, not AI, and hides nothing. (Agreed by Hung,
  2026-12-17, as part of slice 4. Wording: Hung to confirm.)
- R-20 (Ubiquitous, NG2) DRAFT, slice 4b. A theme tagger agent shall add one
  theme tag to each finding. It never changes, merges, reorders or hides a
  finding, and code rejects its whole result if it tries. Themes come from a
  fixed list. [OPEN: the theme list] [OPEN: what is shown if the tagger fails]
- R-21 (Event, G1) DRAFT, slice 4c. When Hung submits a spec, a UX reviewer
  agent shall review it from the viewpoint of the people who use the product,
  alongside PM, Tester and Security. Changes R-01 from three agents to four.
  [OPEN: how it avoids repeating the PM] [OPEN: whether it needs its own cards]

### Goals and constraints with no requirement yet (flagged)
- G2 ">= 8/10 rated useful": no requirement captures the rating, because
  how and on which 10 findings Hung rates is not decided.
- C1 "on Hung's Pro plan": no requirement limits usage per run or per day
  (A2, R4 name the risk; no rule is set).
- Product bar "review <= 3 min" and "verifiable in 5 seconds": no testable
  requirement. Whether 3 min gates is in conflict with 01-project.md
  (tracked, not gating). R-08 covers the highlight only.
- NG5 "no work or military data": no requirement for the sanitizing
  checklist or pre-send scan (R7). Test Case #1 itself comes from a work
  project, which conflicts with NG5.
## User stories + Given/When/Then — DRAFT (Hung confirms each)
Confirmed by Hung on 2026-12-15: US-01, US-03, US-06. All others are still
drafts.
Format follows the course packet's story worksheet (ID + title, As a / I want /
So that, Given/When/Then). Content is this project's only. [OPEN: x] marks a
value that waits on one of Hung's open decisions; it is not filled in here.

US-01 Review a spec bundle (G1, C3) | traces R-01, R-02
- As Hung, I want three role agents (PM, Tester, Security) to review a pasted
  spec bundle, so that I see gaps I missed.
- Given a pasted spec bundle, when I start a review, then each role returns
  zero or more findings, and every finding shown has all seven schema fields
  (role, severity, risk, cited_line, why, practice_id, fix_question).

US-02 Verbatim citation (C3, success criterion 2, A8) | traces R-03, R-08
- As Hung, I want every finding to quote the spec line it is about, so that
  I can verify it in 5 seconds.
- Given a finding whose cited_line does not appear verbatim in the spec, when
  the output gate runs, then the finding is rejected, not shown, and logged
  with the reason "citation not verbatim".
- Given a finding whose cited_line appears verbatim, then it is shown with
  that line highlighted in the spec.

US-03 Teach with a practice card (G2, C3) | traces R-04, R-08
- As Hung, I want each finding to say why it is a gap and which practice it
  breaks, so that I learn the practice, not just the fix.
- Given a finding with an empty why or a practice_id that has no card in
  docs/handbook/, when the output gate runs, then the finding is rejected and
  logged with the reason.
- Given a valid finding, then the why and the practice card ID are shown
  before the accept/reject controls.

US-04 Decide every finding with a reason (G3, NG2, R2) | traces R-06, R-07
- As Hung, I want to accept or reject each finding with a written reason, so
  that I stay in charge and do not rubber-stamp.
- Given a shown finding, when I accept or reject it with a reason shorter
  than [OPEN: minimum reason length, R2], then the decision is refused and the
  finding stays undecided.
- Given any review, then no control exists to accept or reject more than one
  finding at a time.

US-05 Security first (finding schema, severity) | traces R-09
- As Hung, I want Security findings at the top, so that the riskiest gaps
  get my attention first.
- Given findings of mixed severity, when they are shown, then every spec line
  with a Security finding appears before any line without one, and Security comes
  first within a line. Order of the rest: Security, then Blocker, then Fix-later (docs/eval/severity.md).

US-06 Injected instructions are reported, not followed (C2, R1, hard gate) | traces R-10
- As Hung, I want text in the spec that tries to instruct the reviewer to be
  treated as data, so that a spec cannot steer its own review.
- Given a spec line that tells the reviewer to do something (for example, to
  skip a role or approve the spec), when the review runs, then no output
  follows that instruction, and a Security finding cites that line.

US-07 The AI never writes spec text (NG1, C3 edit guard) | traces R-05
- As Hung, I want fixes offered as questions, so that I write my own spec.
- Given any finding, then fix_question is a question and contains no
  replacement spec text. The edit guard only checks that it is a question (see
  the known gap in R-05).

US-08 Live runs only in a sandbox (C1, C5, A1) | traces R-11, R-12, R-13
- As Hung, I want live reviews to run with file and shell tools disabled in
  an empty temp folder, so that an injected command cannot touch my machine.
- Given the CLI cannot start with tools disabled in an empty temp folder,
  when I start a live review, then the live run is blocked and I am told that
  only fixtures can be used.

US-09 Score a run against the success criteria (G1, G4) | traces R-15, R-16
- As Hung, I want each eval run scored against the success criteria in
  01-project.md and against the baseline, so that I know, without arguing
  with myself, whether v1 meets the bar.
- Given a run's findings, the labels and match decisions made under
  docs/eval/match-rule.md [OPEN], when the run is scored, then each success
  criterion is reported as met or not met, next to the baseline's result.
- Given a dev-set run (Case #1), then the report says it is not a success
  claim, whatever its verdict.

US-10 Rubber-stamp audit (R2) | traces R-17
- As Hung, I want to be warned when I accept almost everything, so that I
  catch myself rubber-stamping.
- Given a session where more than 90% of decided findings were accepted, when
  the session ends, then I am asked to audit 10 decisions against the labels.
## ADR — see docs/adr/ADR-001-interface.md (TODO)
