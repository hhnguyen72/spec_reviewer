# Handbook card drafts — NOT ACTIVE (2026-12-15)

Ideas behind three proposed modules: Eval_Model, Spec_Bundle and Pipeline.
A draft has no ID, so no finding can cite it. To activate one, Hung approves
it, gives it an HB-xx ID and moves it to its own HB-xx.md file.
All examples are invented.

Source for every card below: general practice, not course-verified.
[OPEN: Hung adds course + section where one exists]

| Module | Job | Draft cards |
|---|---|---|
| Eval_Model | Floors and ceilings for quality and efficiency | 1, 2 |
| Spec_Bundle | Choose which project documents are reviewed | 1, 3 |
| Pipeline | Data integrity and health checks | 1, 4 |

[OPEN: Hung has not decided whether these modules are in v1. Spec_Bundle
would change "pasted spec" in 01-project.md to include file loading.]

## Draft 1: Facts to code, judgment to agents
- Rule: use plain code when a check has one right answer. Use an AI agent
  only when the check needs judgment.
- Bad: "An AI agent confirms that every order has a customer ID."
- Good: "A script rejects any order without a customer ID. An AI agent flags
  orders whose notes suggest a complaint, and a person decides."

## Draft 2: Every gate has a floor or a ceiling
- Rule: give each measure a minimum or a maximum, and set it before the run.
  If the number is not decided, report UNDECIDED, never PASS.
- Bad: "The assistant should be accurate and efficient."
- Good: "At least 90 of 100 test questions answered correctly (floor), in at
  most 5 seconds each (ceiling)."

## Draft 3: Share only what the task needs
- Rule: name the documents a tool may read, and who chooses them. Everything
  else is off limits.
- Bad: "The assistant can access the project folder."
- Good: "The assistant reads only the files the user selects for this review."

## Draft 4: Check data going in and coming out
- Rule: say what is checked before a step runs, what is checked after, and
  what happens when a check fails.
- Bad: "The system imports the file and creates a report."
- Good: "If the file is empty or a column is missing, the import stops and
  names the problem. The report is saved only if its row count matches."
