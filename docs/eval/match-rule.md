# Match rule — OPEN DECISION (Hung answers; Claude Code must not)

Every score depends on this file. Answer each question, then mark it CLOSED.

1. Same line: must the finding cite the same line as the label? Any line in
   the same section? Any line, as long as the issue is the same?
2. Same issue: what makes the issue "the same"? (e.g. names the same conflict
   or the same missing item)
3. Partial credit: does a finding that names half of a two-part gap count?
4. Duplicates: if two agents find the same gap, does it count once?
5. Who judges a match: Hung, a script, or both? Is the judging blind to which
   run produced the finding?
6. Unlabeled findings: how are they decided before scoring, and do accepted
   ones become new labels for the NEXT run only?
7. Recording: where each match decision is stored, with its reason.

## Proposed answers: DRAFT, not decided (2026-12-15)

From a practice roleplay on an invented spec. Hung is not sure yet, so
Q1-Q7 above all stay OPEN. Do not build or score against this section.
To decide one, Hung changes its Status to DECIDED with a date.

Leaning: a false positive (weak finding scored as a hit) is worse than a
false negative (real finding scored as a miss).

| Q | Proposed answer | Known cost | Status |
|---|---|---|---|
| Q1 | Must cite the exact line in the label | A real find that quotes the other half of a conflict scores zero | OPEN |
| Q2 | Must name the specific conflict or missing item; naming only the harm is not enough | Needs judgment; a script can't check it | OPEN |
| Q3 | Half of a two-part gap scores 1/2 | 9/11 needs a rule for fractions (see b) | OPEN |
| Q4 | Same gap counts once; two copies of the same half still score 1/2 | None found yet | OPEN |
| Q5 | Script checks the line, then Hung judges the issue, blind to the run | Findings must be shuffled and unmarked first | OPEN |
| Q6 | Before scoring, Hung judges each unlabeled finding real or not; real ones do not raise this run's score and may become labels for the next run only | Extra judging time per run | OPEN |
| Q7 | One file per run in evals/matches/: finding, gap, call, reason | None found yet | OPEN |

### Still to answer
- [OPEN: a] Missing items (Q1): which line counts when the gap is something
  nobody wrote? One named line, a preset list of lines, or any line?
- [OPEN: b] Does 8.5 pass the 9/11 bar (Q3)?
- [OPEN: c] Is a half-found security gap "missed" for the hard gate (Q3)?
- [OPEN: d] Are duplicates logged or ignored (Q4)?
