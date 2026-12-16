# Status — Spec Reviewer v1 (as of 2026-12-15)

Legend: [x] done · [~] drafted, waits on Hung · [ ] not started · OPEN = Hung's decision

## You are here
Section 3 (Slice plan), not started. Section 2 was signed off on 2026-12-15.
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
- [x] EARS requirements: 6 confirmed (R-01, R-02, R-04, R-07, R-08, R-10; >= 5 needed).
      The other 11 are drafts; confirm each before the slice that needs it.
- [x] User stories: 3 confirmed (US-01, US-03, US-06; >= 3 needed). The other 7 are
      drafts; confirm each before the slice that needs it.
- [x] ADR-001 interface: local HTML report, terminal as fallback
- [x] Hung agrees the spec is ready to slice (2026-12-15)

## Open decisions (Hung)
| Decision | File | Blocks | Needed by |
|---|---|---|---|
| [ ] Match rule Q1-Q7 | docs/eval/match-rule.md | R-15, R-16, US-09, every eval score | First eval run and any scorer code. Answers proposed, not decided |
| [ ] Severity definitions + tie-break | docs/eval/severity.md | R-09, US-05, C3 gate, missed-security gate | Slice that sorts findings; first eval run |
| [ ] Held-out pass bar (Cases #2-#3) | 01-project.md criterion 1 | Success claim | First eval run |
| [ ] What the "edit guard" checks | C3 | R-05, US-07 | Output gate slice |
| [ ] Minimum reason length | R2 | R-06, US-04 | Accept/reject slice |
| [ ] Plain-Claude baseline prompt | G4 | R-16 | First eval run |
| [ ] Verbatim comparison rule | C3 | R-03 | Output gate slice |
| [ ] How "useful" is rated, and on which 10 | G2 | No requirement yet | First eval run |
| [ ] Is "review <= 3 min" a gate? | 01-project vs 02-spec | No requirement yet | Accept/reject slice |

## Contradictions to resolve
- [ ] G1 targets the dev set; success is claimed only on held-out cases.
- [ ] "Review <= 3 min": tracked (01-project) vs decided product bar (02-spec) vs ADR-001 constraint.
- [ ] NG5 "no work or military data" vs Test Case #1 and the course packet, which come from a work project.
- [ ] severity.md's Security example looks like a Test Case #1 label; every session reads docs/eval/ (R5).
- [ ] C4 wording: CLAUDE.md says "never on live calls"; 02-spec.md does not.
- [ ] Fallback fixtures come from runs made before C5 existed.
- [ ] Vision has 4 pillars; v1 has 3 roles (no Systems or AI reviewer). Allowed by scope, not stated.
- [ ] Naming: R-01.. (requirements) vs R1..R9 (risks).
- [ ] CLAUDE.md points to docs/eval/gates-decisions.md, which does not exist.
- [ ] README says the prototype runs with live Claude calls; there is no reviewer code yet.
- [ ] constraints.md says .claude/settings.json blocks reading labels; that file is only in PR #1.

## Goals/constraints with no requirement yet
- [ ] G2 useful rating · [ ] C1 Pro usage budget · [ ] 3-min / 5-second product bar · [ ] NG5 sanitizing check

## Guardrails (PR #1, chore/guardrails): do not merge yet
- [ ] Hook entries set "args": [] with the script path inside "command", so they
      probably fail to start and tool calls go through. Found by reading, not running.
- [ ] 6 live tests on Hung's machine, recorded in docs/guardrail-tests.md

## Not in v1 unless Hung decides
- [ ] Eval_Model, Spec_Bundle and Pipeline as code modules (proposed 2026-12-15)
- [ ] Spec_Bundle file loading: 01-project.md says the spec is pasted
- Claude Code helper agents (design, systems, ai, operations) are for Hung's own
  work, not product roles. First run planned after Section 2.

## Repo contents
- [ ] src/reviewer.py — not copied in from the zip
- [ ] tests/test_reviewer.py — not copied in
- [ ] evals/spec.txt, labels.json (Case #1) — not in repo
- [ ] evals/case2/, case3/ (held-out, labeled before tuning) — not created
- [ ] Handbook cards HB-xx — 0 written (C3 rejects every finding until they exist)
- [~] tests/test_scorer.py — kept, RED (no scorer). Several tests assume answers to
      match-rule Q3/Q4, severity and my gate choices: review before any scorer is built.
- [~] docs/eval/gates.md, evals/gates.json — draft floors/ceilings with Claude's
      assumptions; gates.md still describes the deleted scorer.
- [x] CLAUDE.md "You are here" gate added

## Later sections (course packet)
- [ ] Spike: CLI returns clean JSON with tools disabled (A1, before Section 4)
- [ ] Section 3 Slice plan (4-8 slices)
- [ ] Section 4 Build one feature
- [ ] Section 5 Test package + evidence
- [ ] Section 6 Review package
- [ ] Section 7 Presentation (5 min)

## Next, in order
1. Hung: settle NG5 for Test Case #1 before any of its text enters the repo or
   goes to Claude.
2. Spike: CLI returns clean JSON with tools disabled (A1).
3. Section 3 slice plan (4-8 slices); list the OPEN decisions each slice needs.
4. Hung: approve a few handbook cards. R-04 rejects every finding until then.
5. Hung: replace the Security example in severity.md, then decide severity.
6. Review test_scorer.py against the match rule once it is decided.
7. Copy reviewer.py and its tests into the repo (Case #1 only after item 1).
