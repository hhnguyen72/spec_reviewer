# Checkpoint 3: report design revisions, before the holiday pause

Date: 2026-12-18, evening. Written by Claude for Hung to check. Hours today: about 1.75 (Hung confirms).

## Since checkpoint 2 (17 Dec, evening)

### Decided by Hung
| What | Decision |
|---|---|
| Slices 4 and 5 | Accepted: PR #10 merged 18 Dec |
| Users | P1 individual, then P2 team, then P2 by industry |
| Reason chips | Option B in every version |
| Spec highlight | Show which spec line you are on; colour plus shape for colour-blind readers |
| Revision 3 | On narrow screens the spec is a side menu, with a GitHub / SOC look. Merged: PR #11 |
| Revision 4 wording | "Worst first" becomes "Highest severity first" |
| Revision 4 sticky bar | ORDER / SHOW bar stays at the top on phones |
| Revision 4 shortcuts | Tried, then removed: access keys differ per browser and did not fire on Hung's PC |
| Demo | A public, read-only demo page with an invented spec, an about section, the severity scale, a comparison with other tools and the growth path |
| Branch protection | Not available on GitHub Free for a private repo. Rely on approval phrases and the local guard (PR #1) |

### Built and tested
- Revision 3 (main, PR #11): side menu opened by a file button or any "Line N"
  link, closed without moving the page, no script. 4 tests written first.
- Revision 4 (branch feat/revision-4, not merged): new wording and sticky bar.
  Shortcuts removed; one test makes sure they do not return.
- Tests: 173 pass with no Claude calls. Deliberate breaks: 3 of 4 caught on the
  first try for revision 3 (one test made stricter, then 4 of 4); 5 of 5 for
  revision 4.

### Accept / Reject (Slice 5, unchanged)
- Accept and Reject appear only in decide mode:
  `python src/decide.py <spec> <review.json>`. It runs a helper on this
  computer only and adds reason chips, the reason box and the buttons.
- `python src/report.py <spec> <review.json>` makes a read-only page with no
  buttons. Hung asked where Accept/Reject went because he opened this one.
- [OPEN: Hung decides whether the read-only page should say how to open decide mode.]

### Learned
- Screenshots catch what tests miss. Tests check the page's text, not its look:
  a CSS escaping slip broke the whole page and every test still passed. Two
  revision 4 bugs (shortcut list on phones, a 234 px bar) were found only by looking.
- A feature that cannot be checked in the test browser needs a check on the
  real machine before it is called done. The shortcuts failed there.
- Design work moved fast, but the core claim is unchanged since checkpoint 1:
  the three agents still repeat each other.

## Overall

| Part | State |
|---|---|
| Sections 1-3 | Closed |
| Slices 1-3 | Merged, ceilings passed |
| Slice 4 Report | Merged, plus revisions 3 (merged) and 4 (branch) |
| Slice 5 Decide | Merged |
| Slice 6 Score a run | Not started |
| Checkpoint 1 vs plain Claude | Tie (4 and 4 useful gaps) |

## Not verified
- Revisions 3 and 4 on a real phone.
- Whether Spec Reviewer finds more useful gaps than plain Claude.

## Next, after the pause
1. Pull request for feat/revision-4, after a look on Hung's PC.
2. Make the three viewpoints different: the "none" card fix, and each agent in its own lane.
3. Compare with plain Claude again on a new invented spec.
4. Run the 6 live tests on PR #1 (local guard).

## Open (Hung's)
Design freeze; baseline prompt; NG5 vs Test Case #1; second Security opinion;
target date (late March or late April); minimum quote length; whether plain
Claude's findings go through the quote gate; test-readiness fixed list.
