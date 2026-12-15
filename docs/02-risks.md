# Section 2 — Assumptions and risk register (Step 2 closed)

## Assumptions (impact if wrong)
- A1 Claude Code CLI returns clean, parseable JSON in non-interactive mode.
  Impact: live runs fail the schema gate; fixtures only; no live G4. (Spike verifies.)
- A2 Pro usage covers one full blind eval (3 agents + baseline) in one sitting.
  Impact: eval split across days; runs not comparable if model/CLI changes.
- A3 The 11 labels on Test Case #1 are correct and complete enough to score.
  Impact: real gaps counted as false findings; decide every unlabeled finding first.
- A4 One test case is enough to judge v1. Impact: overfitting. RESOLVED: add held-out Cases #2-#3.
- A5 Each handbook card can be backed by cleared course material.
  Impact: unbacked cards labeled "general practice, not course-verified"; G2 weaker.
- A6 Hung reviews each finding with real attention. Impact: G3 becomes a formality.
- A7 Sanitized spec.txt contains nothing sensitive. Impact: NG5 violated. Check by hand first.
- A8 Verbatim citation stops invented findings. Impact: real quote + wrong claim
  still passes; human review and false-finding rate are the guard.

## Risk register (L x I, 1-3 each; owner: Hung for all)
| # | Risk | L | I | Score | Guard |
|---|---|---|---|---|---|
| R5 | Eval contamination (already happened once) | 3 | 3 | 9 | Blind runs from a clean folder, no labels.json, no chat history; hash inputs per run; discard contaminated drafts |
| R1 | Prompt injection from the pasted spec, including attempts to run commands | 2 | 3 | 6 | C2 framing; schema gate; injection cases as a hard gate; C5 tools disabled in an empty temp folder |
| R2 | Rubber-stamping findings | 3 | 2 | 6 | Reason required (min length); no accept-all; why shown before accept; >90% accepted in a session -> audit 10 vs labels; 1 in 10 decisions re-asked next day, changes logged |
| R8 | Real quote, wrong reason | 2 | 3 | 6 | Verbatim check + human review; track false-finding rate |
| R9 | Overfitting to Test Case #1 | 3 | 2 | 6 | Case #1 = dev set; Cases #2-#3 held out and labeled before any tuning |
| R3 | CLI failure or output drift after an update | 2 | 2 | 4 | Schema gate; record CLI version per run; fixtures fallback; spike first |
| R4 | Pro usage limits mid-eval | 2 | 2 | 4 | Budget runs per day; run baseline once and cache it; small eval set |
| R6 | Handbook drift from course content | 2 | 2 | 4 | Each card cites its source section; recheck when course material changes |
| R7 | Sensitive data sent to Claude | 1 | 3 | 3 | NG5; sanitizing checklist; pre-send scan |
