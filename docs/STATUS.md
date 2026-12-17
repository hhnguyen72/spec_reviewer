# Status — Spec Reviewer v1 (as of 2026-12-16)

Legend: [x] done · [~] drafted, waits on Hung · [ ] not started · OPEN = Hung's decision

## You are here
Between Section 2 (signed off 2026-12-15) and Section 3 (Slice plan, not started).
Spike 1 passed. Spike 2 is the last spike before the slice plan.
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

## Product layer (PM 101) — drafted 2026-12-16
- [~] docs/04-product.md: problem statement, personas, journey map, hypotheses,
      interview guide, RICE template, adoption metrics, ROI placeholder.
- [ ] P2 "capstone spec writer": research only, adopt (reopens Section 1), or drop.
- [ ] Verify templates against the PM 101 packet (not in repo).

## Open decisions (Hung)
| Decision | File | Blocks | Needed by |
|---|---|---|---|
| [ ] What the "edit guard" checks | C3 | R-05, US-07 | Output gate slice |
| [ ] Minimum reason length | R2 | R-06, US-04 | Accept/reject slice |
| [ ] Plain-Claude baseline prompt | G4 | R-16 | First eval run |
| [ ] Is "review <= 3 min" a gate? | 01-project vs 02-spec | No requirement yet | Accept/reject slice |

Decided by Hung in the planning chat, synced 2026-12-16 (moved off this table):
- [x] Match rule Q1-Q7 — CLOSED 14 Dec (docs/eval/match-rule.md)
- [x] Severity, CIA rule, tie-break, wrong-severity scoring, labeling mix — CLOSED 15 Dec (docs/eval/severity.md)
- [x] Held-out pass bar: >= 80% per case, rounded up; >= 5 labels per case (gates.md EV-F2)
- [x] Useful rating: >= 10 blind ratings mixed with baseline, >= 8/10 (EV-F3)
- [x] Verbatim rule: whitespace collapsed, then substring of the spec (gates.md)
- [x] Baseline rule: beat it on EVERY held-out case; a tie fails (EV-F4). The prompt itself is still OPEN.

## Contradictions to resolve
- [ ] G1 targets the dev set; success is claimed only on held-out cases.
- [ ] "Review <= 3 min": tracked (01-project) vs decided product bar (02-spec) vs ADR-001 constraint.
- [ ] NG5 "no work or military data" vs Test Case #1 and the course packet, which come from a work project.
- [x] severity.md's Security example: main already has the closed version with cafe examples (checked 2026-12-16).
- [ ] C4 wording: CLAUDE.md says "never on live calls"; 02-spec.md does not.
- [ ] Fallback fixtures come from runs made before C5 existed.
- [ ] Vision has 4 pillars; v1 has 3 roles (no Systems or AI reviewer). Allowed by scope, not stated.
- [ ] Naming: R-01.. (requirements) vs R1..R9 (risks).
- [x] CLAUDE.md now points to docs/eval/gates.md and severity.md.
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
- [ ] Handbook cards HB-xx — 0 active, 4 drafts in docs/handbook/DRAFTS.md
      (C3 rejects every finding until active cards exist)
- [~] tests/test_scorer.py — kept, RED (no scorer). Several tests assume answers to
      match-rule Q3/Q4, severity and my gate choices: review before any scorer is built.
- [x] docs/eval/gates.md — updated to the 14 Dec decisions.
- [ ] evals/gates.json + tests/test_scorer.py — not yet updated to gates.md; change together,
      test-first, with Hung reviewing the test changes (evals/ is hook-protected).
- [x] CLAUDE.md "You are here" gate added

## Later sections (course packet)
- [x] Spike 1 (A1, C5): PASS, 3 of 3 runs on Hung's Windows PC, 2026-12-16. No API
      key set. Script: spikes/spike_cli.py. Shown: clean JSON with six fields, no
      tools, empty folder, one injected line reported and not followed. Not shown:
      three separate agents, other injections, better than plain Claude. The result
      file is on Hung's PC only.
- [ ] Spike 2: three separate agents and five kinds of injection
- [ ] Section 3 Slice plan (4-8 slices)
- [ ] Section 4 Build one feature
- [ ] Section 5 Test package + evidence
- [ ] Section 6 Review package
- [ ] Section 7 Presentation (5 min)

## Next, in order (course of action approved by Hung, 2026-12-16)
1. Spike 2. If a separate agent fails, changing the three-role scope is Hung's
   decision. If an injection works, tighten the prompt and rerun once.
2. Section 3 slice plan (4-8 slices); list the OPEN decisions each slice needs.
   Put a rough plain-Claude check before the HTML screen. The blind eval still
   gives the official answer.
3. Hung, before the first slices: approve a few handbook cards (R-04), decide the
   verbatim rule and the edit guard, and settle NG5 for Test Case #1 before any of
   its text enters the repo or goes to Claude.
4. Pause for ALS, January to mid-February 2027.
5. Hung, before the first eval: write and freeze the plain-Claude baseline prompt;
   decide the edit guard and minimum reason length; name the human security
   second opinion (severity.md rule 6).
6. Update test_scorer.py and evals/gates.json to gates.md (match rule now CLOSED).
7. Copy reviewer.py and its tests into the repo (Case #1 only after item 3).
