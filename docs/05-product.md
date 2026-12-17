# Product layer (PM 101) — DRAFT, Hung decides

Methods follow Hung's PM 101 capstone (AI task-routing tool): problem
statement, personas, journey map, hypothesis tests, RICE-scored backlog,
ROI case, adoption telemetry, and the PM 101 estimation method
(03-product-plan.md). The PM 101 packet is a confirmed source (docs/sources.md)
but was not available to the chat that drafted this file: templates are
marked "verify against PM 101" until checked against the packet.

Scope note: this is product thinking, not new features. Nothing here
changes v1 scope (01-project.md, 02-spec.md) unless Hung marks it CLOSED.

## 1. Problem statement — [OPEN: Hung confirms wording]
Spec writers on small teams find product, testing and security gaps only
after code exists, when gaps cost more to fix. Hung lived this: a ticket
system's ID filter also matched 10-digit phone numbers, a gap a tester's
eye would have caught in the spec.
- Who: a solo builder or small team writing specs without a dedicated
  tester or security reviewer.
- Pain: gaps found late; no second viewpoint before code.
- Today's workaround: ask a general chatbot "review this spec" (the G4 baseline).

## 2. Personas
### P1 Hung — primary user (CLOSED, 01-project.md)
- Solo builder and learner; writes specs before code (TDD/BDD, EARS).
- Needs: a product, test and security viewpoint before building; to learn
  why each gap matters; to keep every decision.
- Success for him: G1-G4.

### P2 Capstone spec writer — HYPOTHESIS (OPEN)
- A Supra Coder student or small-team developer writing a capstone or
  project spec, usually without a tester or security reviewer.
- Adopting P2 as a user REOPENS Section 1 ("Primary user: Hung only").
  Until Hung decides, P2 is research only: interviews inform v1, they do
  not add features.

## 3. Journey map — current state, P1 (verify against PM 101 template)
| Stage | Doing | Pain | Opportunity (v1 or later) |
|---|---|---|---|
| Write | Drafts spec, EARS, stories | Blind spots in own viewpoint | — |
| Self-review | Rereads; maybe asks a chatbot | Generic feedback, invented references | Cited, role-based findings (v1) |
| Decide | Fixes some issues | No record of why | Accept/reject with reason (v1) |
| Build | Writes tests and code | Gaps surface late (the phone-number bug) | Catch before code (v1 goal) |
| Learn | Moves on | Same mistake next time | Handbook cards + decision log (v1) |

## 4. Hypotheses to test (verify against PM 101 hypothesis format)
| ID | We believe... | We'll know we're right when... | Test | Status |
|---|---|---|---|---|
| H1 | Role-based review finds gaps a plain chatbot misses | Beats baseline on every held-out case (EV-F4) | Blind eval | Planned |
| H2 | Findings that ask instead of rewrite teach more | >= 8/10 rated useful (EV-F3) | Blind ratings | Planned |
| H3 | P2 writers have the same problem | >= 2 of 3 interviewees describe late-found spec gaps | Interviews | OPEN (needs P2 decision) |
| H4 | P2 writers would use it on a real spec | >= 1 runs it on their own spec | One trial run | OPEN (needs P2 decision) |

## 5. Interview guide (only if Hung approves P2 research)
Rules: classmates' personal or course specs only; never work or military
data (NG5). 15 minutes. Ask about the past, not "would you use".
1. Tell me about the last spec or requirements doc you wrote.
2. When did you find out something was missing? What did it cost?
3. Who reviewed it before you built? What did they catch?
4. Have you asked an AI to review a spec? What happened?
5. What would make you trust a review enough to act on it?
Record: date, role, 3 quotes, which hypothesis it supports or weakens.

## 6. RICE — where it applies
- v1 slice order is already approved (docs/04-slice-plan.md, 2026-12-16), so RICE
  is not re-run on v1 slices.
- RICE and MoSCoW from the PM 101 packet rank the AFTER-v1 backlog
  (docs/after-v1-backlog.md, per docs/sources.md). Scores are Hung's.

## 7. Adoption and value metrics (tracked, not gating)
- A1 Specs Hung runs through the tool after v1 ships (target: every new spec).
- A2 Findings accepted vs rejected, with reasons (already EV-T1/T2).
- A3 If P2 is approved: outside users who complete one review.
- A4 Gaps caught before code that would have reached code (self-reported, logged).

## 8. ROI case — [OPEN: Hung fills after the eval]
Hours to fix a gap found in the spec vs. found in code, times gaps caught.
No numbers until real runs exist.

## Decisions for Hung
- [ ] Confirm the problem statement wording.
- [ ] P2: research only, adopt as a user (reopens Section 1), or drop.
- [ ] Score the after-v1 backlog with RICE / MoSCoW.
- [ ] Check templates against the PM 101 packet (upload it to verify).
