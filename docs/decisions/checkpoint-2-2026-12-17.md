# Checkpoint 2: Slices 4 and 5 built

Date: 2026-12-17, evening. Written by Claude for Hung to check. Hours: [Hung fills]

## Since checkpoint 1 (about 17:20 today)

### Decided by Hung
| What | Decision |
|---|---|
| Report layout | GitHub review style: each flagged line with the lines around it, findings folded underneath |
| Order | Worst first (Murphy's law), with a switch to spec order |
| Top of the page | Keep the counts, "Decided X / Y", and the banner when an agent fails |
| Look | Minimalist. Light mode borrows from Another Code: Recollection, dark mode from OPUS: Echo of Starsong. Principles only, nothing copied |
| Adaptive | One page for phone, tablet and laptop |
| A/B test with people | Skipped |
| 5a Shortest reason | 15 characters |
| 5b Review in 3 minutes | Tracked, not a pass/fail rule |
| 5c Change a decision | Yes, and the log keeps both |
| 5d Keyboard | Tab and Enter, no script on the page |
| Extra agents | Theme tags by code now (R-19). AI theme tagger (R-20) and UX reviewer (R-21) agreed in principle, still drafts |

### Built and tested (branch feat/slice-4-report, not yet committed)
- Slice 4, report: GitHub style, worst first, severity filter, themes, one line
  explaining each severity, light and dark, works from 390 px to desktop. New
  header: file name, spec title, and one stats row with a progress bar.
- Slice 5, decide: `python src/decide.py spec.txt review.json`. A helper on this
  computer only. One finding per decision, a reason of 15 or more characters,
  saved at once, changes kept.
- Tests: 155 pass, with no Claude calls. 9 of 9 deliberate breaks of Slice 5's
  safety checks were caught by a test.
- Two tests were changed because Hung's design decisions changed the layout. Each
  change is commented in the test file. No test was changed to hide a bug.

### Design canvas "Spec Reviewer report design"
- Report page: light, dark, agent failed, GitHub style, phone.
- User journeys page: six scenarios on invented specs (café loyalty, bike share,
  school event sign-up, food bank roster, gym class booking), and 11 proposed
  improvements in three groups. None are decided.

### Learned
- The live Slice 3 run showed the three agents mostly repeat each other: 14 of
  23 findings were marked Security, most from PM or Tester. This likely explains
  checkpoint 1's tie with plain Claude. Layout can't fix it.
- The prompt allows practice_id "none", but the gate rejects it, so one real gap
  was thrown out. A prompt and a check disagree.
- A simulated user pilot is not evidence of preference. It only found four
  things to fix before testing, all now done.

## Overall

| Part | State |
|---|---|
| Section 1 Project | Closed |
| Section 2 Spec bundle | Closed 15 Dec |
| Section 3 Slice plan | Approved 16 Dec |
| Spikes 1 and 2 | Passed on Hung's PC |
| Slice 1 Output gate | Merged |
| Slice 2 One live agent | Merged, ceilings passed |
| Slice 3 Three agents | Merged, ceilings passed 17 Dec |
| Checkpoint 1 vs plain Claude | Tie on useful gaps (4 and 4), twice as much to read |
| Slice 4 Report | Built, not checked on Hung's PC |
| Slice 5 Decide | Built, not checked on Hung's PC |
| Slice 6 Score a run | Not started, waits on Hung (below) |
| Requirements | 15 of 18 original confirmed. R-19 agreed, wording to confirm. R-20, R-21 drafts |

## Not verified
- Slices 4 and 5 on Hung's PC, with live findings, in his browser.
- The failed-agent banner with a real failure (fake CLI only).
- Whether Spec Reviewer finds more useful gaps than plain Claude. One rough
  comparison says no, so far.

## Slice 6 needs from Hung
1. The plain-Claude baseline prompt.
2. NG5: can Test Case #1 be used, given it comes from a work project?
3. Who gives the second opinion on Security labels.
4. Held-out test specs, labeled by hand before any scoring.

## Suggested next, in order (Hung decides)
1. Check Slices 4 and 5 on his PC, then merge.
2. Keep each agent to its own viewpoint and fix the "none" mix-up. Test on a new
   invented spec, never the tool library one.
3. Compare with plain Claude again on that new spec.
4. Slice 6 decisions, then labeling.

## Idea noted, not in v1
Hung, 2026-12-17: the same machinery could work as a reverse-engineering and
idea-testing tool, reading what something claims to do and asking where it
breaks. After v1 only (scope rule: never build toward the vision).
