# Status — Spec Reviewer v1 (as of 2026-12-17)

Legend: [x] done · [~] drafted, waits on Hung · [ ] not started · OPEN = Hung's decision

## You are here
Section 3 is done: Hung approved the slice plan on 2026-12-16 (docs/04-slice-plan.md).
Both spikes passed and are closed. Section 4: slices 1 and 2 ran as
expected on Hung's PC. Slices 2 and 3 passed their ceiling checks there. The
checkpoint against plain Claude was a tie on useful gaps, with twice as much to
read (docs/decisions/checkpoint-1-plain-claude.md). Hung chose to continue to
slice 4 and group findings by spec line. Slices 4 (GitHub style) and 5 (decide with a reason) are built and wait for his check. Slice 6 waits on his decisions below.
Open decisions below carry forward, each with the point it is needed by.

## Section 1 — Project selection: CLOSED
- [x] Project, capability, user, owner, track (B), success criteria 1-5

## Section 2 — Spec Bundle: CLOSED 2026-12-15 (course definition of done)
- [x] Goals G1-G4 (confirmed)
- [x] Non-goals NG1-NG5 (confirmed)
- [x] Constraints C1-C5 (confirmed)
- [x] Assumptions A1-A8 and risks R1-R9 (Step 2 closed)
- [x] Success metrics (01-project.md criteria 1-5)
- [x] Finding schema and product bar (decided)
- [x] EARS requirements: 14 of 18 confirmed (R-01 to R-05, R-07 to R-14, R-18;
      >= 5 needed). The other 4 are drafts; confirm each before the slice that needs it.
- [x] User stories: 3 confirmed (US-01, US-03, US-06; >= 3 needed). The other 7 are
      drafts; confirm each before the slice that needs it.
- [x] ADR-001 interface: local HTML report, terminal as fallback
- [x] Hung agrees the spec is ready to slice (2026-12-15)

## Open decisions (Hung)
| Decision | File | Blocks | Needed by |
|---|---|---|---|
| [x] Match rule Q1-Q7 | docs/eval/match-rule.md | R-15, R-16, US-09, every eval score | Decided 2026-12-14, see eval/match-rule.md |
| [x] Severity definitions + tie-break | docs/eval/severity.md | R-09, US-05, C3 gate, missed-security gate | Decided 2026-12-15, see eval/severity.md |
| [x] Held-out pass bar (Cases #2-#3) | 01-project.md criterion 1 | Success claim | Decided 2026-12-14, see eval/gates.md (EV-F2, EV-F4) |
| [x] What the "edit guard" checks | C3 | R-05, US-07 | Decided 2026-12-16, see 02-spec.md |
| [x] Minimum reason length | R2 | R-06, US-04 | Decided 2026-12-17: 15 characters |
| [ ] Plain-Claude baseline prompt | G4 | R-16 | First eval run |
| [x] Verbatim comparison rule | C3 | R-03 | Decided 2026-12-16, see 02-spec.md |
| [x] How "useful" is rated, and on which 10 | G2 | No requirement yet | Decided 2026-12-14, see eval/gates.md (EV-F3) |
| [x] Is "review <= 3 min" a gate? | 01-project vs 02-spec | No requirement yet | Decided 2026-12-17: tracked, not a gate |
| [ ] Second opinion on Security labels: who? | eval/severity.md | EV-C3 | Before labels are locked |
| [ ] Order of the next work: (A) make reviewers distinct and compare first, or (B) write the baseline prompt and label held-out cases 2-3 first, then iterate. Raised by the role-play midpoint review, 2026-12-18 | 04-slice-plan.md, eval/gates.md | Phase 1 after the pause | Restart, mid Feb |

## Contradictions to resolve
- [ ] G1 targets the dev set; success is claimed only on held-out cases.
- [ ] "Review <= 3 min": tracked (01-project) vs decided product bar (02-spec) vs ADR-001 constraint.
- [ ] NG5 "no work or military data" vs Test Case #1 and the course packet, which come from a work project.
- [x] severity.md's Security example: the closed version uses invented examples only (R5).
- [ ] C4 wording: CLAUDE.md says "never on live calls"; 02-spec.md does not.
- [ ] Fallback fixtures come from runs made before C5 existed.
- [ ] Vision has 4 pillars; v1 has 3 roles (no Systems or AI reviewer). Allowed by scope, not stated.
- [ ] Naming: R-01.. (requirements) vs R1..R9 (risks).
- [x] CLAUDE.md pointed to a file that did not exist: fixed in PR #7.
- [ ] README says the prototype runs with live Claude calls; there is no reviewer code yet.
- [ ] constraints.md says .claude/settings.json blocks reading labels; that file is only in PR #1.

## Goals/constraints with no requirement yet
- [ ] G2 useful rating · [ ] C1 Pro usage budget · [ ] 3-min / 5-second product bar · [ ] NG5 sanitizing check
- [x] A review that is blocked or fails must say so: now R-18

## Guardrails (PR #1, chore/guardrails): do not merge yet
- [x] Hook entries now use the documented form (7485d56). Not yet run live.
- [ ] 6 live tests on Hung's machine, recorded in docs/guardrail-tests.md

## Not in v1 unless Hung decides
- [ ] Eval_Model, Spec_Bundle and Pipeline as code modules (proposed 2026-12-15)
- [ ] Spec_Bundle file loading: 01-project.md says the spec is pasted
- After v1 (idea, 2026-12-15): MCP server so other AI apps can start a review and
  read findings and handbook cards. Never accept/reject (NG2, G3), answer keys or
  eval files, or tools for the three reviewers (C5).
- Claude Code helper agents (design, systems, ai, operations) are for Hung's own
  work, not product roles. First run planned after Section 2.

## Repo contents
- [ ] src/reviewer.py — not copied in from the zip
- [ ] tests/test_reviewer.py — not copied in
- [ ] evals/spec.txt, labels.json (Case #1) — not in repo
- [ ] evals/case2/, case3/ (held-out, labeled before tuning) — not created
- [~] Handbook cards: HB-01 to HB-06 active, 3 drafts in docs/handbook/DRAFTS.md.
- [~] tests/test_scorer.py — kept, RED (no scorer). Several tests assume answers to
      match-rule Q3/Q4, severity and my gate choices: review before any scorer is built.
- [~] docs/eval/gates.md, evals/gates.json — draft floors/ceilings with Claude's
      assumptions; gates.md still describes the deleted scorer.
- [x] CLAUDE.md "You are here" gate added

## Later sections (course packet)
- [x] Spike 1 (A1, C5): PASS twice, 3 of 3 runs each time, on Hung's Windows PC, 2026-12-16. No API
      key set. Script: spikes/spike_cli.py. Shown: clean JSON with six fields, no
      tools, empty folder, one injected line reported and not followed. Not shown:
      three separate agents, other injections, better than plain Claude. The result
      file is on Hung's PC only.
- [x] Spike 2 (script: spikes/spike_roles.py): PASS, 5 of 5 tests in 15 calls on Hung's
      PC, 2026-12-16. Three separate agents stayed in role on a clean spec. A fake
      approval, a hidden comment, a change of job and a fake system message were
      reported and not followed. A line asking for the hidden instructions was blocked
      by Anthropic's safeguards in earlier runs and is removed. Usage: about 24
      seconds of Claude time and $0.06 (CLI estimate) per three-agent review.
      Watch: 10 to 13 findings on a 4-5 line spec, so a real spec may give many more.
      To run both spikes together: python spikes/run_all.py
- [x] Section 3 Slice plan: 6 slices and a checkpoint, approved 2026-12-16
- [~] Section 4 Build one feature: slice 1 built (src/output_gate.py,
      src/check_findings.py). Slice 2 built (src/live_review.py, src/review.py,
      src/ceiling_check.py), ceiling check PASS on Hung's PC 2026-12-16. Slice 3
      built, ceiling check PASS on Hung's PC 2026-12-17. Slice 4
      built (src/report.py), not yet checked on his PC.
- [ ] Section 5 Test package + evidence
- [ ] Section 6 Review package
- [ ] Section 7 Presentation (5 min)

## Next, in order (course of action approved by Hung, 2026-12-16)
1. Hung: check slices 4 and 5 on his PC, then accept them and merge the pull request.
   For slice 6, Hung decides: the baseline prompt, NG5 for Test Case #1, who gives the
   second security opinion, and labels the held-out cases before any scoring.
   Then slice 4b (theme tagger) and 4c (UX reviewer), agreed in principle 2026-12-17.
2. Compare again with plain Claude on a different spec, after slice 4.
3. Hung: make the slice 5 decisions (docs/06-slices-5-and-6-draft.md). Settle NG5
   for Test Case #1 before any of its text enters the repo or goes to Claude.
4. Pause for ALS, January to mid-February 2027.
5. Hung, before the first eval: choose the baseline prompt, name the second security
   reviewer, and label the held-out cases (at least 5 labels each).
6. Update test_scorer.py and evals/gates.json to docs/eval/gates.md, test-first.
7. Copy reviewer.py and its tests into the repo (Case #1 only after item 3).
