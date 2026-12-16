# After-action report: Section 2 (Spec Bundle)

Date: 2026-12-15. Section signed off by Hung the same day.
Status: draft. Lines marked [Hung fills] are his. The lessons are candidates:
Hung keeps, edits or cuts each one.

## 1. Summary

Section 2 closed at the course minimum plus the confirmed goals, constraints,
risks and schema. Nine decisions carry forward, each with a point it is needed
by (docs/STATUS.md). No reviewer code exists yet, and no eval has been run.

## 2. Planned vs actual

| Item | Needed | Result |
|---|---|---|
| Requirements | at least 5 | 6 confirmed, 11 still drafts |
| User stories | at least 3 | 3 confirmed, 7 still drafts |
| Interface decision | 1 | Local HTML report, terminal as fallback |
| Sign-off | 1 | Done |
| Hours (plan: 4-6) | | [Hung fills] |

Carried forward: match rule, severity, held-out pass bar, baseline prompt, how
"useful" is rated, edit guard, word-for-word rule, reason length, 3-minute limit.

## 3. Lessons learned

1. **Simulated is not live.** PR #1 passed 25 of 25 simulated checks, but its
   hook settings probably won't start in real Claude Code. Next time: run one
   live check before calling a guardrail done.
2. **Be strict where it protects the score.** Treating nine decisions as equal
   slowed the section down. Next time: fix scoring rules before the first eval,
   and settle product rules when a slice needs them.
3. **Check the answer key first.** If a gap in the key isn't real, a correct
   reviewer loses points. Next time: review every key entry before the run and
   never edit the key after seeing results.
4. **Keep answer keys out of shared docs.** An example in severity.md may be a
   real label, in a folder sessions are told to read.
5. **Use code for facts and agents for judgment.** Three proposed "agents" were
   checks with one right answer, so plain code suits them better.
6. **Status files go stale.** STATUS.md still said nothing was committed after
   the repo was on GitHub. Next time: update it at the end of each session.

## 4. AI roleplay

Both sessions used invented specs. Every call was practice, not a decision.

### Session 1: scorekeeper (study-room spec)

| Round | Question | Hung's call | What it showed |
|---|---|---|---|
| 1 | Must the cited line match the key? | No match on a different line | Strict scoring misses some real finds |
| 2 | Is naming only the harm the same issue? | No match as written | A finding must name what is missing. Hung also questioned whether the key's gap was real (lesson 3) |
| 3 | Does half of a two-part gap count? | Counts for half | The 9/11 bar needs a rule for fractions |
| 4 | Do duplicates count twice? | Once | Two copies of one half must not add up to a whole |

Leaning: a false positive (weak find scored as a hit) is worse than a false
negative (real find scored as a miss).
Fed into: the proposed answers in docs/eval/match-rule.md, all still OPEN.

Unfinished: three findings on Hung's own booking-flow lines were never accepted
or rejected.

### Session 2: the reviewer's boss (food bank spec)

Round 1, an almost-exact quote, was asked but not answered. It raised the
question of how strict Section 2 needed to be, which led to lesson 2. Rounds
2-4 (one-word reasons, a slow review, a question that sneaks in an answer) are
still available for the word-for-word, reason length, 3-minute and edit guard
decisions.

## 5. Handbook

No card is active. Source for all of them: general practice, not
course-verified.

In docs/handbook/DRAFTS.md:
- Facts to code, judgment to agents (lesson 5)
- Every gate has a floor or a ceiling
- Share only what the task needs
- Check data going in and coming out

Drafted during roleplay, not yet in DRAFTS.md:

| Card | Rule |
|---|---|
| One fact, one value | State each limit once, and check that no other line contradicts it |
| Make it measurable | Replace judgment words with a number or a condition someone can test |
| Name who can see it | For personal data, say which role can see it and why |
| Quote, don't paraphrase | Point to a problem with the author's exact words |
| Write the reason for the next reader | Give a reason someone else could understand later |
| Track or gate, pick one | Say whether missing a number fails the work or is only reported |
| Ask, don't rewrite | Lead the author to the fix with an open question |

Suggested new cards from this report:
- Test guardrails live (lesson 1)
- Check the key before the run (lesson 3)
- Every check needs an outcome (from the booking-flow review)

## 6. Tools and methods

- In use: EARS requirements, Given/When/Then stories, an architecture decision
  record, the "You are here" gate, branches with approval before commit and push
- Written, not proven: Claude Code hooks (PR #1), four helper agents, scorer
  tests that fail because no scorer exists
- Designed only: three role agents, output gate, injection defense, blind eval

## 7. Hung's view

- What went well: [Hung fills]
- What was new to me: [Hung fills]
- What I would do differently: [Hung fills]
- Lessons to keep or cut: [Hung fills]
