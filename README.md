# Spec Reviewer

Prototype, runs locally with live Claude calls via Claude Code, not deployed.

Three AI role agents (PM, Tester, Security) review a spec bundle and return
gaps with the exact line, the reason, and the practice it breaks. A human
accepts or rejects every finding.

**Status (18 Dec 2026): in progress, prototype.** 5 of 6 slices merged.
Slice 6, scoring against labeled cases, has not started.

**Tests:** 173 pass on recorded or synthetic data, with no live Claude calls.
Run `pytest --ignore=tests/test_scorer.py`; the scorer is not in this repo yet.

**Honest result so far:** a tie with plain Claude on one invented spec
(4 useful gaps each), with a longer list to read. It has not been shown to
beat a single prompt.
