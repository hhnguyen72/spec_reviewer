# Checkpoint 1: is it better than plain Claude?

Date: 2026-12-17. Judge: Hung. Script: `spikes/compare_plain.py`.

**Result: no. A tie on useful gaps, with twice as much to read.**
**Decision (Hung): continue to slice 4, show every finding, grouped by spec line.**

| | Spec Reviewer | Plain Claude |
|---|---|---|
| Marked useful | 4 | 4 |
| Listed | 25 | 12 |
| Useful share | 16% | 33% |
| Misquotes | 3, all rejected by the gate | 0 |
| Time | 27 s | 17 s |

## What each side found
| Gap | Spec Reviewer | Plain Claude |
|---|---|---|
| No limit on loan extensions (Hung's number one, chosen before the reveal) | A9, marked | B5, not marked |
| Reminder has no timing or channel | A13, marked | B7, marked |
| Volunteers see all personal data | A16, marked | B9, marked |
| When a tool is lost, and what it costs | A24, marked | B12, marked |
| "Quickly" can't be tested | not marked; not checked whether it was listed | B11, marked |

Plain Claude found all four gaps marked for Spec Reviewer. On this spec, three
agents added no useful gap that one prompt missed.

## Limits
- One invented 12-line spec, written by Claude. One judge, one run.
- Sides were unnamed, but the longer list may have hinted at which was which.
- The same gap was marked on one side and not the other (A9, B5), so the marks
  are rough.
- An earlier run the same day does not count: the marks were example numbers from
  Claude's instructions, not Hung's picks. It listed 23 against 12.
- Not tested: trick lines, severity order, practice cards, recorded decisions.
- Not the official eval. It does not settle the baseline prompt.

## Why continue
- Cutting the list could drop a real gap, and R-07 and NG2 don't allow hiding.
- Grouping gives at most one entry per spec line with every finding still there.
- Grouping makes the list easier to read. It does not make the agents find more.

## To check later
- Guess, not shown: a line flagged by two or three agents matters more.
- Compare again on a different spec. This one has been seen, so don't tune to it.
