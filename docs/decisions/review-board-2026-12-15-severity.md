# Review Board — session 2: severity (2026-12-15, 06:28-06:45)

Board: Dana (Eval Lead), Marcus (Tester), Priya (Security); Sam (AI Engineer) and Kai (Cybersecurity Consultant) when asked.

| Question | Decision | What tipped it |
|---|---|---|
| Tie-break | Higher wins: Security > Blocker > Fix-later | Hung agreed with Priya: a weak password rule labeled only "untestable" hides the real question |
| What counts as Security | CIA triad; must name C, I or A | Hung: "can't leave to chance" an unclear label, and wanted universal common ground. The "Pass" vs "Pass Code" case showed the same word can be harmless or an exposure, so risk decides, not topic |
| Wrong severity | Detection is a hit; under-rated Security fails the gate after a CIA re-check of the label | Hung's true/false positive framing; red team: the answer key could be the one that's wrong |
| Label owner | Mix: Hung first and locked, then a second opinion flags Security labels only | Hung wants a proper security consultant for triage; the AI judge suggesting labels first would contaminate the key |

Hung's connection: TP/FP/FN logs are the raw material for a future model (v6). Kept separate from v1, which measures only.
Open: name the human security second opinion.
