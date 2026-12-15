# Status — Spec Reviewer v1 (as of 2026-12-05)

Legend: [x] done · [~] drafted, waits on Hung · [ ] not started · OPEN = Hung's decision

## You are here
Section 2 (Spec Bundle). Blocked on Hung's open decisions below.
Not a git repository yet: nothing is committed.

## Section 1 — Project selection: CLOSED
- [x] Project, capability, user, owner, track (B), success criteria 1-5

## Section 2 — Spec Bundle (course definition of done)
- [x] Goals G1-G4 (confirmed)
- [x] Non-goals NG1-NG5 (confirmed)
- [x] Constraints C1-C5 (confirmed)
- [x] Assumptions A1-A8 and risks R1-R9 (Step 2 closed)
- [x] Success metrics (01-project.md criteria 1-5)
- [x] Finding schema and product bar (decided)
- [~] EARS requirements R-01..R-17 (draft; >= 5 needed)
- [~] User stories US-01..US-10 with Given/When/Then, each traced to R-xx (draft; >= 3 needed)
- [ ] ADR-001 interface: terminal UI vs local HTML report — OPEN
- [ ] Hung agrees the spec is ready to slice

## Open decisions (Hung)
| Decision | File | Blocks |
|---|---|---|
| [ ] Match rule Q1-Q7 | docs/eval/match-rule.md | R-15, R-16, US-09, every eval score |
| [ ] Severity definitions + tie-break | docs/eval/severity.md | R-09, US-05, C3 gate, missed-security gate |
| [ ] Interface | docs/adr/ADR-001-interface.md | Section 2 done, US-04, R-08 |
| [ ] Held-out pass bar (Cases #2-#3) | 01-project.md criterion 1 | Success claim |
| [ ] What the "edit guard" checks | C3 | R-05, US-07 |
| [ ] Minimum reason length | R2 | R-06, US-04 |
| [ ] Plain-Claude baseline prompt | G4 | R-16 |
| [ ] Verbatim comparison rule | C3 | R-03 |
| [ ] How "useful" is rated, and on which 10 | G2 | No requirement yet |
| [ ] Is "review <= 3 min" a gate? | 01-project vs 02-spec | No requirement yet |

## Contradictions to resolve
- [ ] G1 targets the dev set; success is claimed only on held-out cases.
- [ ] "Review <= 3 min": tracked (01-project) vs decided product bar (02-spec) vs ADR-001 constraint.
- [ ] NG5 "no work or military data" vs Test Case #1 and the course packet, which come from a work project.
- [ ] severity.md's Security example looks like a Test Case #1 label; every session reads docs/eval/ (R5).
- [ ] C4 wording: CLAUDE.md says "never on live calls"; 02-spec.md does not.
- [ ] Fallback fixtures come from runs made before C5 existed.
- [ ] Vision has 4 pillars; v1 has 3 roles (no Systems or AI reviewer). Allowed by scope, not stated.
- [ ] Naming: R-01.. (requirements) vs R1..R9 (risks).

## Goals/constraints with no requirement yet
- [ ] G2 useful rating · [ ] C1 Pro usage budget · [ ] 3-min / 5-second product bar · [ ] NG5 sanitizing check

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
1. Hung: severity.md and match-rule.md (they unblock the most).
2. Hung: ADR-001, then the smaller decisions in the table.
3. Review test_scorer.py against those decisions; confirm R-01..R-17 and US-01..US-10.
4. Close Section 2; copy reviewer.py, tests and Case #1 into the repo; run the spike.
