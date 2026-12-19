# Severity definitions — CLOSED 2026-12-15 (Review Board session 2)

Decided by Hung. Examples use other domains (cafe, library, events) on purpose:
nothing here comes from evals/ (R5).

## The three levels
| Level | Means | Hit example | Not this level |
|---|---|---|---|
| Security | The worst realistic outcome harms Confidentiality, Integrity or Availability (CIA). The finding must name the letter (C, I or A). | Cafe: two boxes "Pass" and "Pass Code"; staff type passwords into the one that shows text in plain view -> C | A password box labeled "Pass" that only confuses for a moment: topic is security, risk is not |
| Blocker | The spec can't be built or tested as written: missing or contradictory requirement, or an untestable criterion on a core path | Cafe: "Orders should process quickly" (no number, can't test) | A missing detail on a side path |
| Fix-later | Real gap, but the build can go ahead: edge case, unclear wording, side-path detail | Events: display time zone not stated | Anything that exposes data or blocks testing |

## Rules
1. **Tie-break:** a finding that fits two levels takes the higher one: Security > Blocker > Fix-later.
2. **Security needs CIA:** a Security finding that names no C, I or A is not a Security finding (topic alone never counts).
3. **Wrong severity on a found gap (detection):** still a hit; the match score is unchanged.
4. **Severity false negative:** a real Security gap rated Blocker or Fix-later fails the security gate,
   only after Hung re-checks that label with the CIA test.
   - Label holds -> run fails.
   - Label was wrong -> fix it for the NEXT run only; this run's score stands as recorded.
5. **Other mismatches** (including over-rating to Security): logged, no penalty in v1.
6. **Who sets severity on the answer key (mix):**
   1. Hung labels every gap first, blind, using the CIA test, and locks the file. No AI sees it before this.
   2. A second opinion checks only the Security labels and can only flag disagreements, never edit.
      - Preferred: a human with a security background (public or made-up specs only, never work data, ~15 min per case).
      - Fallback: an AI second pass, only after the lock, marked "AI second opinion" in the log.
   3. Hung decides every flagged disagreement, with a reason, in the log.

## Priority (display only) — decided by Hung 2026-12-18
How soon to act, shown with each level in the report. A fixed rule per level, never judged per finding; the person still decides whether each finding is right.

| Level | Priority | Act |
|---|---|---|
| Security | 1 · Now | before anyone starts building |
| Blocker | 2 · Before that part | before work starts on the part it affects |
| Fix-later | 3 · Before launch | before the product goes to real users |

Does not change the levels, the tie-break or any scoring rule above.

## Open
- WHO is the human security second opinion? (Hung to name; JCAC classmate or DOE CyberForce contact are candidates.)
- Optional consistency test of rules 1-6 on new scenarios before the first eval run.

## Future note (not v1)
Severity mismatches with Hung's decisions are labeled examples that could feed v6. Held-out eval
cases must never become training data (R5).
