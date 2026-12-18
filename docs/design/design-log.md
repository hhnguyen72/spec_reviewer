# UI/UX design log

Every design decision for the report and decide pages, newest last. Decided by Hung
unless marked otherwise. Built means it is on a feature branch with tests.
Design canvas: "Spec Reviewer report design" (Claude Design, private to Hung).

**Design freeze, proposed by Claude 2026-12-18 [OPEN: Hung confirms]:** no new design work until the three agents give
different viewpoints and the tool is compared with plain Claude again. Ideas go to
the parking lot at the end.

## Principles
| # | Principle | Source |
|---|---|---|
| D1 | One accent colour, one thing in focus, everything else quiet | Design board, 2026-12-17; game references below |
| D2 | Never colour alone: every severity also has a shape and a word | Hung, 2026-12-18 (colour blindness, adjacency) |
| D3 | No script on the page; everything works with Tab and Enter | Slice 5, 5d, 2026-12-17 |
| D4 | Show less by default, hide nothing (R-07) | Design board Q1; SOC practice |
| D5 | AI explains, the human decides. No AI recommendation, ever (NG2) | Hung, 2026-12-18 |
| D6 | Adaptive: phone, tablet and desktop from one page | Hung, 2026-12-17 |

References, principles only, nothing copied: Another Code: Recollection (light),
OPUS: Echo of Starsong (dark), GitHub pull request review (layout), blue team SOC
dashboards and glassboards (triage).

## Decisions
| Date | Decision | Status |
|---|---|---|
| 2026-12-17 | Findings grouped by spec line, every finding shown (R-09) | Built, slice 4 |
| 2026-12-17 | A tag for each agent; light/dark switch; theme summary by card (R-19) | Built |
| 2026-12-17 | Design board Q1: the page opens on All; one folded row per line; every finding one click away | Built |
| 2026-12-17 | Design board Q2: keep severity counts, "Decided X / Y", and a banner when an agent fails | Built |
| 2026-12-17 | Design board Q3: GitHub review style, worst first (Murphy's law), switch to spec order | Built |
| 2026-12-17 | Severity filter, one line explaining each severity, theme hints (from a simulated pilot) | Built |
| 2026-12-17 | A/B test with real people: skipped | Decided |
| 2026-12-17 | Header: product and file name bar, spec title, one stats row with a progress bar | Built |
| 2026-12-18 | Spec panel: no tint on flagged lines; a mark by the line number; more space between lines | Built |
| 2026-12-18 | Marks use shape and colour: diamond Security, square Blocker, ring Fix-later | Built |
| 2026-12-18 | Several severities on one line: worst mark on the left, a count per severity on the right (option 2) | Built |
| 2026-12-18 | You are here: the spec line lights up when its findings are open, hovered or reached with Tab; spec panel stays in view on wide screens | Built |
| 2026-12-18 | Reason chips: a full sentence of at least 15 characters, plus your own words; option B in every version | Built, slice 5 |
| 2026-12-18 | Reason templates with a number: "Duplicate of finding #…", "Covered by line …", checked by code | Built |
| 2026-12-18 | Related lines (shared rare words, found by code) and the card's own example, folded | Built |
| 2026-12-18 | Agreement shown as "Flagged by N agents" (idea 3) | Built earlier |
| 2026-12-18 | Test readiness from a fixed list (idea 1) | OPEN: Hung approves the list; changes agent instructions, needs a live check |
| 2026-12-18 | Explain buttons, design A (fixed questions, no advice), as a v1 slice (route a) | Decided; R-22 to draft |
| 2026-12-18 | Users: P1 individual (v1), then P2 team, then P2 by industry | Decided; 05-product.md to update |

## Parking lot (after the freeze, Hung decides)
- Undecided filter on by default; group repeats into one alert (needs match rule Q4)
- Empty state that lists what was checked; warning mark on injected lines; "Run again" command
- Export decided findings by theme; design system artifact; start page with a paste box
- Same shapes on the severity stamps in the findings list
- The quoted line inside each findings block is always tinted (same overload, smaller)
