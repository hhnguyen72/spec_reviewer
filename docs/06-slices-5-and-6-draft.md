# Slices 5 and 6: DRAFT (2026-12-16)

Nothing here is decided. No code exists for either slice, because both wait on
decisions marked [OPEN]. Hung asked for drafts while he was away.

## Slice 5: Decide with a reason

**When it is done, Hung can:** open a review in the browser, accept or reject one
finding at a time with a written reason, close it, and come back later.

**Covers:** US-04, R-06, R-07

**How it would work**
1. `python src/decide.py spec.txt review.json` starts a small helper on Hung's own
   computer and opens the slice 4 page. Nothing outside the computer can reach it.
2. Each finding gets a reason box and two buttons, Accept and Reject, below its
   line, why and card (R-08).
3. The helper refuses a reason that is too short, and the finding stays undecided.
4. Each decision is saved at once with the finding, the reason and the time.
5. The page shows how many are left. There is no button for more than one finding.

**First tests that should fail**
- A reason that is too short is refused, and nothing is saved.
- A decision is still there after closing and reopening.
- No control or request can decide two findings at once.
- A request from another website is refused, so a page elsewhere can't decide for Hung.
- A review with a missing agent still says it is not complete.

**Decisions needed**

| # | Question | Options |
|---|---|---|
| 5a | Shortest reason allowed? [OPEN] | any text · 15 characters · 40 characters |
| 5b | Is "review in 3 minutes" a gate? [OPEN] | only tracked · a pass/fail limit |
| 5c | Can a decision be changed later? [OPEN: new] | no · yes, and the log keeps both |
| 5d | Keyboard: is Tab and Enter enough? [OPEN: new] | yes · single-key shortcuts, which need a small script on the page |

Facts for 5b: Spike 2 gave 10 to 13 findings on a 4-5 line spec. At 12 findings, 3
minutes leaves 15 seconds each, including writing a reason.

## Slice 6: Score a run

**When it is done, Hung can:** run one command on a test case and see each success
criterion as met, not met or undecided, next to plain Claude.

**Covers:** US-09, US-10, R-15, R-16, R-17

**How it would work**
1. Run v1 and the plain-Claude baseline on the same case.
2. Shuffle the findings and give them random codes, with the source hidden.
3. An AI judge proposes a match for each. Hung agrees or overrules, still blind, with
   a reason. Hung checks every Security label himself (match rule Q5).
4. The scorer reports every limit in docs/eval/gates.md. A limit with no number says
   UNDECIDED, and a missing measurement says NO DATA. Neither ever counts as a pass.
5. A run on the practice case always says it is not a success claim.

**Already decided** (14-16 Dec): match rule, severity, pass bar, "useful" rating and
verbatim rule. See docs/eval/.

**Decisions needed, in this order**

| # | Question | Where |
|---|---|---|
| 6a | May Test Case #1 be used at all? It comes from a work project (NG5) [OPEN] | STATUS.md |
| 6b | Who gives the second opinion on Security labels? [OPEN] | eval/severity.md |
| 6c | The exact plain-Claude prompt [OPEN] | new file |
| 6d | A limit for AI usage per review? [OPEN: new] | evals/gates.json |

**Work only Hung can do:** write or choose the held-out specs and mark their real
gaps before any run. No agent that has seen the answers may tune the prompts.

**Before any scorer is built:** calibrate the AI judge on about 20 findings Hung
matched by hand (at least 90% agreement, and every Security label). Then update
tests/test_scorer.py and evals/gates.json to docs/eval/gates.md, test-first.
evals/ changes come from Hung or a reviewed pull request.
